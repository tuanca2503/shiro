# Step 074 – Scheduler song song theo DAG và tập file sở hữu (P6a)

> **Giai đoạn:** E — Nâng cao · **Khối:** P6 — Multi-Agent & Advanced Capabilities · **Phân loại:** Advanced · **Ánh xạ:** Phase 6a; OQ-14; [agent-runtime](../../architecture/agent-runtime.md) §4.5; [multi-agent](../../architecture/multi-agent.md) §4.6; ADR-036
> **Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Runtime chạy song song các job không phụ thuộc nhau. Với job ghi, chỉ chạy song song khi mỗi job có worktree riêng và tập file sở hữu không giao nhau. Số job chạy đồng thời bị giới hạn ở ba mức (toàn cục, theo provider, theo team) theo ADR đóng OQ-14. Job có phụ thuộc fail chuyển `blocked` và yêu cầu re-plan. Scheduler thay bộ chạy tuần tự của Step 072; Step 075 merge kết quả của các job này.

## 2. Description

[agent-runtime](../../architecture/agent-runtime.md) §4.5: job `ready` khi mọi phụ thuộc đã `succeeded`; giới hạn đồng thời ba mức (OQ-14); job ghi chỉ chạy song song khi có worktree riêng và tập file sở hữu không giao nhau. Đây là lớp bảo vệ thứ hai của ADR-013 (xung đột ngữ nghĩa), cùng với integration gate ở Step 075 ([multi-agent](../../architecture/multi-agent.md) §4.6). TaskGraph (Step 058) cung cấp phụ thuộc và tập file sở hữu; tập file sở hữu của task trở thành `scope.write` của job ([planning-engine](../../architecture/planning-engine.md) §9).

Scheduler tất định: cùng trạng thái và cùng `Clock` thì cùng quyết định. Scheduler không gọi model, không chạy process; nó chỉ cấp và thu hồi slot, còn Agent Core chạy job.

Kiểm giao nhau giữa hai tập glob theo hướng an toàn `[ĐỀ XUẤT]`: chỉ coi là không giao khi chứng minh được; không chứng minh được thì coi là giao và chạy tuần tự.

**Trong phạm vi:**
- `Scheduler`: hàng đợi theo DAG, cấp slot theo ba mức giới hạn, kiểm tập file sở hữu, cooldown khi provider báo `rate_limit`.
- Chuyển trạng thái `pending → ready`, `pending → blocked` (phụ thuộc fail), `blocked → ready` sau re-plan ([lifecycle](../../design/lifecycle-and-data-flow.md) §2).
- Liên kết job với task của TaskGraph; nhả slot khi job đang chờ trong `await_jobs` để tránh deadlock.
- ADR đóng OQ-14 và giá trị mặc định trong cấu hình.

**Ngoài phạm vi:**
- Merge và integration gate: [Step 075](STEP_075_merge_integration_gate.md).
- Khoá team chính thức lấy từ TeamRegistry: Step 076 cung cấp, Step 078 nối vào scheduler. Ở Step này khoá team do một hàm được inject cung cấp.
- Retry lời gọi model khi `rate_limit`: transport của Step 021. Scheduler chỉ ngừng khởi động job mới trên provider đó.

## 3. Tasks

1. Chốt OQ-14 trước khi code:
   - Phương án: giới hạn toàn cục mặc định 2 hoặc 3 (khuyến nghị trong [open-questions](../../open-questions.md)); giới hạn theo provider (mỗi mục trong danh sách provider người dùng cấu hình — ADR-023); giới hạn theo team; cách xử lý `rate_limit` (cooldown theo `retry-after`, hay tạm giảm giới hạn của provider). Rà lại giá trị tạm của `max_active_jobs` do Step 072 đặt ([multi-agent](../../architecture/multi-agent.md) §4.8: giá trị mặc định chốt theo OQ-12 và OQ-14), giữ `global_max ≤ max_active_jobs`.
   - Dữ liệu cần: rate limit thực tế của các provider đang cấu hình (Step 008, Model Registry); số task song song hoá được trong eval (nhãn của Step 011); chi phí ước tính theo số worker; nghiên cứu T10 ([landscape](../../research/landscape.md) §3: khi nào đa tác nhân có lợi hơn chi phí; Claude Code, Cline, Cursor) — T10 được gộp vào quyết định này và quyết định OQ-23 ở Step 083, không có Step riêng ([DEPENDENCIES.md](../DEPENDENCIES.md) §6).
   - Người quyết định: chủ dự án. Kết quả: ADR mới (số kế tiếp trong [decisions.md](../../design/decisions.md)), đóng OQ-14 trong open-questions, giá trị mặc định (`global_max`, `per_provider`, `per_team`, `max_active_jobs`) ghi vào `python/runtime/defaults/config.json`.
2. Trong `python/runtime/scheduler.py`, hiện thực `Scheduler` theo interface ở mục 4. Bộ chạy tuần tự của Step 072 trở thành một cấu hình của scheduler (`global_max = 1`); test của Step 072 giữ nguyên.
3. Sẵn sàng và chặn: job `ready` khi mọi `depends_on` đã `succeeded`. Phụ thuộc `failed`, `cancelled`, `escalated` hoặc `blocked` → job chuyển `pending → blocked` với lý do `dependency_failed` và id phụ thuộc. Kết quả của job qua `await_jobs` có `status: blocked` để cha (manager hoặc PM) re-plan bằng cơ chế của Step 058. Sau event `plan_revised`: phụ thuộc đã thoả → `blocked → ready`; task bị bỏ → `cancelled`.
4. Liên kết TaskGraph `[ĐỀ XUẤT]`: `delegate` nhận thêm trường tuỳ chọn `task` (id task trong TaskGraph đã validate của Step 058). Khi có `task`: `scope.write` của job phải ⊆ tập file sở hữu của task; `depends_on` của job được suy ra từ phụ thuộc của task (job của task phụ thuộc). Vi phạm → `delegate` trả `invalid_arguments`. Cập nhật schema `delegate.json` của Step 072.
5. Tập file sở hữu: hàm thuần `may_overlap(a, b, files) -> bool` trong `python/runtime/ownership.py`:
   - Chuẩn hoá giống Step 072 (dấu `/`, không phân biệt hoa thường).
   - Giao nhau nếu có file trong `files` (danh sách file ở commit đỉnh của nhánh tích hợp) khớp cả hai glob.
   - Với file chưa tồn tại: lấy tiền tố literal của từng glob (phần trước ký tự đại diện đầu tiên, cắt theo ranh giới thư mục); giao nhau nếu tiền tố này là tiền tố thư mục của tiền tố kia (`src/a` không phải tiền tố của `src/ab`). Hai glob literal khác nhau thì không giao.
   - Không phân tích được → coi là giao.
6. Cấp slot: mỗi lần `tick()`, duyệt job `ready` theo `seq` của `job_created`; cấp slot khi cả ba giới hạn còn chỗ, provider không trong cooldown, và — với job ghi — job đã có worktree (Step 073) và `may_overlap` sai với mọi job ghi đang giữ slot. Job không được cấp giữ `ready`; lý do (chờ phụ thuộc, trùng file với job X, chạm giới hạn mức nào, cooldown) có trong `snapshot()` và log debug.
7. Khoá giới hạn: provider = id của mục provider (trong danh sách người dùng cấu hình, ADR-023) mà model của job phân giải ra (Step 026); team = giá trị của hàm `team_of(agent_id)` được inject, mặc định là tiền tố id của AgentSpec trước dấu chấm (`code.worker` → `code`) `[ĐỀ XUẤT]`. Giới hạn đồng thời (slot) khác với `max_active_jobs` của Step 072: `max_active_jobs` chặn việc tạo job, còn slot quyết định job nào đã tạo được chạy.
8. `rate_limit`: khi provider báo lỗi chuẩn hoá `rate_limit` kèm `retry-after` (event `model_failed` hoặc tín hiệu tương ứng của Step 021), đặt cooldown cho provider tới `now + retry_after` theo `Clock`. Trong thời gian đó không cấp slot mới cho job dùng provider này; job đang chạy không bị dừng.
9. Chống deadlock: job gọi `await_jobs` nhả slot (`release_while_waiting`); khi có kết quả, `reacquire` được ưu tiên trước job `ready` mới `[ĐỀ XUẤT]` để cha xử lý kết quả sớm.
10. Tích hợp Runtime: `spawn_child` đưa job vào scheduler; Runtime gọi `tick()` khi có job đổi trạng thái hoặc hết cooldown; `status()` của Runtime trả thêm `snapshot()`. Trạng thái scheduler tái dựng được từ event khi resume, không lưu file riêng.
11. Event: dùng `job_state_changed` kèm `reason` cho mọi chuyển trạng thái do scheduler gây ra. Không thêm loại event nếu contracts v1 không có; nếu thật sự cần, đề xuất bổ sung contracts trước.
12. Cập nhật agent-runtime §4.5 với giá trị đã chốt và quy tắc nhả slot, trong cùng thay đổi.
13. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class Limits:
    global_max: int
    per_provider: Mapping[str, int]      # khoá: id provider trong danh sách đã cấu hình
    per_team: Mapping[str, int]

@dataclass(frozen=True)
class JobMeta:
    provider: str
    team: str | None
    writes: tuple[str, ...]              # scope.write; rỗng = job chỉ đọc
    has_worktree: bool

class Scheduler:
    def __init__(self, limits: Limits, clock: Clock,
                 files_of: Callable[[], Sequence[str]]) -> None: ...
    def submit(self, job: JobSpec, meta: JobMeta) -> None: ...
    def tick(self) -> list[str]: ...                          # id job được cấp slot ở lần này
    def on_finished(self, job_id: str, status: JobStatus) -> None: ...
    def on_rate_limited(self, provider: str, retry_after_s: float) -> None: ...
    def release_while_waiting(self, job_id: str) -> None: ...
    def reacquire(self, job_id: str) -> bool: ...
    def on_plan_revised(self, revision: PlanRevision) -> None: ...
    def snapshot(self) -> SchedulerState: ...

def may_overlap(a: Sequence[str], b: Sequence[str], files: Iterable[str]) -> bool: ...
```

**Hành vi:**
- Tất định: cùng chuỗi lời gọi với cùng `Clock` giả → cùng chuỗi kết quả của `tick()`.
- Bất biến kiểm tại mọi bước: số job giữ slot không vượt từng giới hạn; hai job ghi đang giữ slot luôn có `may_overlap` sai; job chỉ chạy khi mọi phụ thuộc `succeeded`.
- Job chỉ đọc không bị giới hạn bởi tập file sở hữu, chỉ bởi giới hạn đồng thời.

**Xử lý lỗi:**
- `submit` với phụ thuộc không tồn tại hoặc tạo chu trình (đã bị chặn ở `spawn_child`) → `ValueError`: đây là lỗi lập trình, không phải lỗi của model.
- `files_of` lỗi (không đọc được cây git) → coi mọi cặp job ghi là giao nhau và ghi cảnh báo.

**Bảo mật:**
- Tập file sở hữu là ràng buộc quyền: `scope.write` của job = tập file sở hữu của task; gate `scope` (Step 035) vẫn kiểm diff cuối cùng.
- Giới hạn đồng thời cũng là biện pháp chống chi phí mất kiểm soát ([security](../../architecture/security.md) §4.1).

**Giới hạn và hiệu năng:**
- `tick()` có độ phức tạp O(số job ready × số job ghi đang chạy × số glob). Đo với 200 job `ready` và ghi số đo vào docstring; test đánh dấu `@pytest.mark.slow` nếu chạy quá 5 giây.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 058 – Planning Engine v0: artifact kế hoạch và validate](STEP_058_planning_artifacts.md): TaskGraph có phụ thuộc và tập file sở hữu, event `plan_revised`, re-plan có kiểm soát.
- [Step 072 – delegate, await_jobs và job con (P6a)](STEP_072_delegate_subjobs.md): `spawn_child`, `await_jobs`, bộ chạy tuần tự được thay bằng scheduler, cách chuẩn hoá glob.
- [Step 073 – Worktree cho job ghi (P6a)](STEP_073_worktree_lifecycle.md): job ghi chỉ chạy song song khi có worktree riêng; danh sách file của nhánh tích hợp.

**Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md).

**Quyết định cần có:** OQ-14 (chốt trong Step này bằng ADR); giá trị mặc định ngân sách và giới hạn (OQ-12, Step 012).

**Công cụ / môi trường:** Không có yêu cầu riêng. Unit test dùng `Clock` giả và runner job giả; integration test dùng git và ScriptedProvider; không gọi model thật.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/runtime/scheduler.py` | `Scheduler`, `Limits`, `JobMeta`, trạng thái hàng đợi |
| Module | `python/runtime/ownership.py` | `may_overlap` |
| Cấu hình | `python/runtime/defaults/config.json` | Giá trị mặc định theo ADR đóng OQ-14 |
| Test | `python/tests/unit/runtime/test_scheduler.py`, `test_ownership.py` | Bảng tình huống và property test |
| Test | `python/tests/integration/runtime/test_parallel_jobs.py` | 2–3 job ghi chạy song song thật, có worktree |
| ADR | `docs/design/decisions.md`, `docs/open-questions.md` | ADR đóng OQ-14 |
| Tài liệu | `docs/architecture/agent-runtime.md` | §4.5 cập nhật |

## 7. Acceptance Criteria

- [ ] AC1. ADR đóng OQ-14 có trong decisions.md (phương án, dữ liệu dùng để quyết, quyết định); OQ-14 trong open-questions.md trỏ tới ADR; cấu hình mặc định có `global_max`, `per_provider`, `per_team`, `max_active_jobs` đúng giá trị của ADR, và `global_max ≤ max_active_jobs`.
- [ ] AC2. Bảng tình huống DAG (≥10 trường hợp): job chỉ `ready` khi mọi phụ thuộc `succeeded`; phụ thuộc `failed`/`cancelled`/`escalated` → job `blocked` với `reason = dependency_failed` và id phụ thuộc; sau `plan_revised` thoả phụ thuộc → `ready`.
- [ ] AC3. `may_overlap`: bảng ≥20 cặp glob (tiền tố thư mục, khác hoa thường, `**`, glob literal, file chưa tồn tại) cho đúng kết quả mong đợi. Property test: không bao giờ trả "không giao" cho hai glob cùng khớp một file trong tập file sinh ngẫu nhiên.
- [ ] AC4. Property test (seed cố định, 500 kịch bản ngẫu nhiên, `Clock` giả): tại mọi bước, số job giữ slot không vượt giới hạn toàn cục, theo provider, theo team; không có hai job ghi đang giữ slot mà `may_overlap` đúng.
- [ ] AC5. Hai job ghi có tập file rời nhau và đủ slot → cùng ở `running` (thấy qua `snapshot()` và thứ tự event). Hai job có tập file giao nhau → job sau chỉ `running` khi job trước đã ở trạng thái cuối.
- [ ] AC6. `delegate` có `task` với `scope.write` rộng hơn tập file sở hữu của task → `invalid_arguments`; `depends_on` suy ra từ TaskGraph khớp đồ thị.
- [ ] AC7. `on_rate_limited("p1", 30)`: không job nào của `p1` được cấp slot trước khi `Clock` giả tiến 30 giây; job của provider khác vẫn được cấp.
- [ ] AC8. Cây sâu 3 tầng với `global_max = 1` chạy tới khi job gốc ở trạng thái cuối (không deadlock).
- [ ] AC9. Cùng kịch bản chạy 100 lần với `Clock` giả cho cùng chuỗi id trả về từ `tick()`.
- [ ] AC10. Test của Step 072 vẫn pass với `global_max = 1`.
- [ ] AC11. `python -m pytest python/tests/unit/runtime python/tests/integration/runtime -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** bảng tình huống DAG; `may_overlap` bằng bảng và property test; ba mức giới hạn; cooldown; nhả và xin lại slot; tính tất định; liên kết TaskGraph.
- **Integration:** `test_parallel_jobs.py` — repo git tạm, ScriptedProvider cho 3 worker (2 rời nhau, 1 giao với job đầu), kiểm thứ tự chạy qua event log.
- **Lệnh:** `python -m pytest python/tests/unit/runtime python/tests/integration/runtime -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** gọi `status()` qua HTTP API trong lúc chạy kịch bản integration, xác nhận lý do chưa chạy của từng job đọc được.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P6 |
