# Step 027 – Budget manager và kế toán usage (P2-13)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-13; [agent-runtime](../../architecture/agent-runtime.md) §4.6; [agent-core](../../architecture/agent-core.md) §4.3; [ISSUES I-04](../ISSUES.md#i-04); ADR-036
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Mỗi job có một sổ kế toán theo dõi token, chi phí, thời gian chạy và số lượt so với `Budget` của nó. Chạm 80% một chiều thì phát `budget_warning` đúng một lần cho chiều đó; hết một chiều thì báo `exhausted` để Core dừng với `budget_exhausted`. Phần cấp cho job con không bao giờ vượt phần còn lại của cha. Sổ dựng lại được hoàn toàn từ event log khi resume.

## 2. Description

[agent-runtime](../../architecture/agent-runtime.md) §4.6: theo dõi token vào/ra, chi phí ước tính, thời gian thực, số lượt; job cha cấp phần ngân sách cho job con, tổng phần của các con không vượt phần còn lại của cha; cảnh báo ở 80%, hết ngân sách thì dừng job. [agent-core](../../architecture/agent-core.md) §4.3: hết ngân sách token, chi phí hoặc thời gian → `failed: budget_exhausted`; vượt `max_turns` → `failed: turn_limit`. [security](../../architecture/security.md) §4.1 coi chi phí mất kiểm soát là một mối đe doạ.

Theo ADR-015, sổ kế toán là hàm của chuỗi event: nó được cập nhật từ event `model_called` (usage) và `job_state_changed`, và đăng ký reducer vào registry replay của [Step 019](STEP_019_session_store.md). Thời gian lấy từ `Clock` được inject (Step 016) để test tất định. Chi phí = usage × giá trong hồ sơ provider ([Step 026](STEP_026_model_registry.md)); `cache_read` có giá riêng. Provider local có giá 0 nên chi phí 0, nhưng ngân sách token, thời gian và số lượt vẫn áp dụng.

Ghi chú thứ tự: task-breakdown đặt P2-13 sau Agent Core; kế hoạch này đặt trước, vì Core cần điều kiện dừng ngân sách ([ISSUES I-04](../ISSUES.md#i-04)). Giá trị mặc định của ngân sách theo OQ-12 (giá trị tạm ở Step 012, nằm trong mục `budget` của cấu hình).

Theo quy tắc phân lớp, `python/runtime/budget.py` ở L6; Core (L4) đọc ngân sách qua `RuntimeHandle.budget_remaining` (Protocol của Step 016), không import module này.

**Trong phạm vi:**
- `BudgetManager` cho một session: sổ theo job, cập nhật từ event, cảnh báo 80%, cạn ngân sách, `remaining()`, `status()`.
- `allocate_child` / `release_child`; reducer cho replay và `rebuild`.

**Ngoài phạm vi:**
- Dừng vòng lặp khi cạn: [Step 037](STEP_037_agent_core_v0.md). Nối `RuntimeHandle.budget_remaining`: [Step 038](STEP_038_agent_runtime_v0.md). Tool `delegate`: [Step 072](STEP_072_delegate_subjobs.md). Báo cáo chi phí: [Step 044](STEP_044_metrics_eval_runner.md).

## 3. Tasks

1. Đọc contracts v1: trường của `Budget` (Step 016) và payload của `model_called`, `job_created`, `job_state_changed`, `budget_warning`. Payload của `model_called` cần có id provider, `usage` và `cost_usd`; `cost_usd` đã nằm trong danh sách bổ sung chờ chốt ở contracts v1 ([ISSUES I-23](../ISSUES.md#i-23)). Nếu contracts v1 vẫn thiếu, đề xuất bổ sung (tăng `schema`) trước khi code, không tự thêm trường.
2. `python/runtime/budget.py`: kiểu `BudgetUsage`, `BudgetStatus`, `BudgetError` và lớp `BudgetManager` theo mục 4.
3. Bốn chiều và cách đo:
   - `tokens` = tổng `usage.input + usage.output` của mọi `model_called` của job (`input` đã gồm phần cache, theo quy ước model-provider §4.2) `[ĐỀ XUẤT]`.
   - `cost` = tổng `cost_usd` trong payload; payload thiếu thì tính bằng `cost_of(provider_id, usage)` (Step 026). Lưu chi phí vào event lúc ghi để replay không phụ thuộc bảng giá hiện tại.
   - `time` = tổng thời gian job ở trạng thái `running`, tính từ `ts` của `job_state_changed`; khoảng đang mở tính tới `clock.now()`. Không tính `waiting_approval` (người duyệt chậm không làm job hết giờ) và khoảng từ crash tới resume `[ĐỀ XUẤT]`.
   - `turns` = số event `model_called` của job.
   - Chiều có giới hạn `None` không bị áp.
4. `apply(event)`: cập nhật sổ theo loại event (`job_created` mở sổ với `budget` và `parent` trong payload; `model_called`; `job_state_changed`; `budget_warning` đánh dấu chiều đã cảnh báo); loại khác bỏ qua. Dùng chung cho lúc chạy và lúc replay.
5. Cảnh báo: sau mỗi lần cập nhật, chiều nào có `used / limit ≥ warn_ratio` (mặc định 0,8) mà chưa có `budget_warning` thì phát qua `EventSink` đúng một event `budget_warning{dimension, used, limit, ratio}`. Ở chế độ replay (`emit=False`) không phát gì.
6. Cạn: `used ≥ limit` ở chiều nào thì chiều đó nằm trong `status(job).exhausted`. `remaining(job)` trả `Budget` với mỗi chiều `max(0, limit − used − reserved)`. `turns` cạn ứng với `turn_limit`, ba chiều còn lại ứng với `budget_exhausted`; Core chọn lý do dừng.
7. `would_exceed(job, estimated_tokens) -> str | None` `[ĐỀ XUẤT]`: Core gọi trước mỗi lần gọi model với số token ước lượng (Step 020); trả tên chiều sẽ vượt để Core dừng trước khi tiêu thêm.
8. `allocate_child(parent, request) -> Budget`: với mỗi chiều, cấp `min(request, remaining(parent))`; chiều nào `remaining(parent)` bằng 0 → `BudgetError(insufficient_budget, dimension)`. Phần đã cấp được giữ chỗ (`reserved`) ở cha. Request vắng một chiều thì cấp toàn bộ phần còn lại của chiều đó. Trả `Budget` đã cấp và ghi rõ chiều bị cắt (`clamped`).
9. `release_child(parent, child)` khi job con kết thúc: bỏ giữ chỗ của con khỏi cha và cộng usage thật của con vào usage của cha. Gọi hai lần cho cùng con → không có tác dụng lần hai.
10. Replay: đăng ký reducer vào `ReducerRegistry` (Step 019); `BudgetManager.rebuild(events, clock=..., cost_of=...)` dựng lại toàn bộ sổ, giữ chỗ (từ `job_created` của con có `parent`) và trạng thái đã cảnh báo, không phát event nào.
11. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True, slots=True)
class BudgetUsage:
    tokens: int
    cost_usd: float
    active_s: float
    turns: int

@dataclass(frozen=True, slots=True)
class BudgetStatus:
    limit: Budget                        # shiro.contracts.Budget
    used: BudgetUsage
    reserved: BudgetUsage                # đã cấp cho job con đang chạy
    remaining: Budget
    exhausted: tuple[str, ...]           # "tokens" | "cost" | "time" | "turns"
    warned: tuple[str, ...]

class BudgetManager:
    def __init__(self, *, clock: Clock, events: EventSink,
                 cost_of: Callable[[str, Usage], float], warn_ratio: float = 0.8) -> None: ...
    def apply(self, event: Event, *, emit: bool = True) -> None: ...
    def status(self, job: str) -> BudgetStatus: ...
    def remaining(self, job: str) -> Budget: ...
    def would_exceed(self, job: str, estimated_tokens: int) -> str | None: ...
    def allocate_child(self, parent: str, request: Budget) -> Budget: ...
    def release_child(self, parent: str, child: str) -> None: ...
    @classmethod
    def rebuild(cls, events: Iterable[Event], *, clock: Clock,
                cost_of: Callable[[str, Usage], float]) -> BudgetManager: ...
```

**Hành vi:**
- Bất biến: với mọi job cha, tại mọi thời điểm, `used + reserved ≤ limit` ở từng chiều có giới hạn, trừ khi chính usage của cha vượt (khi đó cha đã ở trạng thái cạn).
- `remaining` không bao giờ âm. Mọi giá trị chi phí là `float` làm tròn 6 chữ số khi ghi vào event.
- `rebuild(events)` cho cùng `status` với manager đã chạy trực tiếp trên cùng chuỗi event.

**Xử lý lỗi:**
- `BudgetError(code, job, dimension)` với `code` ∈ {`unknown_job`, `insufficient_budget`, `already_released`}. Event thiếu trường cần thiết → `ValueError` nêu `seq`, không cập nhật sổ.

**Bảo mật:**
- Ngân sách là giới hạn cứng chống chi phí mất kiểm soát ([security](../../architecture/security.md) §4.1); options của request chỉ hạ được ngân sách (Step 018).

**Giới hạn và hiệu năng:**
- `apply` O(1); `rebuild` 10 000 event dưới 200 ms trên máy dev.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 019 – Session store: event log, artifact store và replay (P2-02)](STEP_019_session_store.md): event `model_called`, `job_state_changed`; `ReducerRegistry` và `replay`; qua Step 019 có `Clock`, `EventSink`, `Budget` của Step 016.
- [Step 026 – Model Registry v0 (P2-06)](STEP_026_model_registry.md): `cost_usd` theo giá trong hồ sơ provider (có giá `cache_read` riêng).

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** OQ-12 (giá trị mặc định của ngân sách, chốt tạm ở Step 012); trường `cost_usd` trong payload `model_called` của contracts v1 (I-23). Cách đo `tokens` và `time` là `[ĐỀ XUẤT]`, cần chủ dự án chấp nhận.

**Công cụ / môi trường:** Không có yêu cầu riêng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/runtime/budget.py` | `BudgetManager`, `BudgetUsage`, `BudgetStatus`, `BudgetError`, reducer |
| Test | `python/tests/unit/runtime/test_budget.py` | Bốn chiều, cảnh báo, cạn, cấp cho con, rebuild |
| Fixture | `python/tests/fixtures/events/budget/` | Chuỗi event mẫu và trạng thái sổ mong đợi |

## 7. Acceptance Criteria

- [ ] AC1. Ba event `model_called` với usage `input=1000, output=200` → `used.tokens = 3600`, `used.turns = 3`; `remaining.max_tokens = limit − 3600`.
- [ ] AC2. Chi phí lấy từ `cost_usd` của payload; payload không có `cost_usd` thì bằng `cost_of` của một registry giả có giá `cache_read` khác giá input, khớp giá trị tính tay.
- [ ] AC3. Với từng chiều trong 4 chiều: tăng dần tới 79,9% không có cảnh báo; vượt 80% có đúng một `budget_warning` cho chiều đó; cập nhật thêm tới 99% không phát thêm event (đếm event trong `RecordingEventSink`).
- [ ] AC4. Chạm 100% một chiều → chiều đó nằm trong `exhausted`; mọi chiều của `remaining` ≥ 0 sau khi vượt.
- [ ] AC5. Với `ManualClock`: `running` 10 giây, `waiting_approval` 100 giây, `running` 5 giây → `active_s = 15`; một khoảng không có event (giả lập crash) rồi resume không làm tăng `active_s`.
- [ ] AC6. `allocate_child` với request lớn hơn phần còn lại → `Budget` bị cắt đúng bằng phần còn lại, có `clamped`; phần còn lại bằng 0 → `insufficient_budget`. 200 thao tác cấp/giải phóng ngẫu nhiên (seed cố định) giữ bất biến ở mục 4 sau mỗi thao tác.
- [ ] AC7. `rebuild` trên chuỗi event của fixture cho `status` bằng manager chạy trực tiếp với mọi job, kể cả `warned` và `reserved`; `rebuild` phát 0 event.
- [ ] AC8. `python -m pytest python/tests/unit/runtime/test_budget.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** bảng tình huống cho 4 chiều; giới hạn `None`; ngưỡng cảnh báo tuỳ chỉnh; `would_exceed`; cấp và giải phóng cho con (cắt, thiếu, giải phóng hai lần); event thiếu trường; property test có seed cho bất biến.
- **Replay:** fixture `python/tests/fixtures/events/budget/` dùng `replay` của Step 019.
- **Lệnh:** `python -m pytest python/tests/unit/runtime/test_budget.py -q`; `ruff check .`; `ruff format --check .`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2 |
