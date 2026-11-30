# Step 037 – Agent Core v0 (P2-07)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-07; ADR-010; ADR-017; [agent-core](../../architecture/agent-core.md) §3–§5, §8–§10; [model-provider](../../architecture/model-provider.md) §8; ADR-034; ADR-036; ADR-038
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Có `AgentCore.run(job, agent_spec, handle) -> JobResult`: vòng lặp theo lượt lắp context → gọi model → xử lý tool call (song song chỉ khi mọi call đều chỉ đọc) → `finish` → verification gate, với đầy đủ điều kiện dừng của [agent-core](../../architecture/agent-core.md) §4.3 (trừ `no_progress`), event cho từng bước và lịch sử tái dựng từ event log. Với provider giả, mọi lần chạy cho cùng chuỗi event.

## 2. Description

**Theo ADR-036:** Step 035 (gate kiểm chứng) ở giai đoạn D; ở giai đoạn A `finish` trả verdict `unverified`, Step 035 nối `verify` vào vòng lặp.

ADR-010 (Accepted): agent là một cấu hình (`AgentSpec`), không phải lớp con; mọi vai trò dùng chung vòng lặp này. Core không biết team, workflow hay provider cụ thể ([agent-core](../../architecture/agent-core.md) §6, §10). Tool call đi qua `ToolRegistry.dispatch`; Registry gọi Permission Gate bên trong, Core không gọi Gate trực tiếp (§3, §9).

Quy tắc phân lớp (Step 016): `python/core` được import `tools`, `context`, `evaluation`, `providers`, `contracts`, nhưng không import `python/runtime`. Vì vậy Core dùng ngân sách và event qua `RuntimeHandle` (`emit`, `budget_remaining`, đọc event của job), không gọi trực tiếp Budget manager của Step 027.

Lịch sử không nằm trong bộ nhớ của Core. Đầu mỗi lượt, Core lấy event của job qua handle và gọi `history_from_events` (Step 036). Message do Shiro chèn (phản hồi gate fail, yêu cầu tiếp tục, lời nhắc gọi tool, cảnh báo ngân sách) được sinh từ event, nên resume (Step 039) chỉ cần chạy lại `run` trên cùng event log.

Điều kiện dừng v0:

| Điều kiện | Kết quả `JobResult` |
|---|---|
| `finish` + verdict `pass` | `succeeded` |
| `finish` + không có gate (verdict `unverified`) | `succeeded`, verdict `unverified` |
| `finish` + verdict `fail` | không dừng: phản hồi vào lịch sử, lặp tiếp |
| `finish` + `inconclusive` 2 lần liên tiếp | `failed: verification_inconclusive` `[ĐỀ XUẤT]` |
| Số lượt ≥ `max_turns` | `failed: turn_limit` |
| Hết ngân sách token, chi phí hoặc thời gian | `failed: budget_exhausted` |
| Runtime huỷ task | `cancelled` (Runtime ghi nhận) |
| `ask_user` hoặc phê duyệt khi không giám sát | `blocked: needs_human` |
| N lượt sai định dạng liên tiếp | `failed: malformed_output` |
| Lỗi provider sau retry và sau provider dự phòng | `failed: provider_error` |
| Context vẫn tràn sau khi cắt | `failed: context_exhausted` |
| Lỗi không phục hồi được | `failed: system_error` |

`escalated: no_progress` thuộc [Step 066](STEP_066_failure_memory_no_progress.md).

**Trong phạm vi:**
- Vòng lặp, xử lý tool call, `finish` → verify, điều kiện dừng, xử lý phản hồi bị cắt, chuyển provider dự phòng, event `model_called`/`model_failed`.

**Ngoài phạm vi:**
- State machine job, phê duyệt, huỷ, chế độ không giám sát: [Step 038](STEP_038_agent_runtime_v0.md). Resume: [Step 039](STEP_039_resume_recovery.md).
- `delegate`/`await_jobs`: Step 072. Nén có tóm tắt: Step 060.

## 3. Tasks

1. Trong `python/core/loop.py`, lớp `AgentCore` nhận qua constructor: Model Registry (Step 026, có sẵn qua Step 027/036), `ToolRegistry` (Step 031), `ContextManager` (Step 036), `EvaluationEngine` (Step 035), `ToolContext` factory, cấu hình `core.*`. Không có trạng thái giữa các lần `run`.
2. Đầu `run`: phân giải `agent_spec.model` bằng Model Registry thành hồ sơ provider + adapter (provider do người dùng chọn — ADR-023). Gate của job lấy từ `job` (đã phân giải và ghi lúc tạo job, Step 038), không lấy từ tool call.
3. Mỗi lượt:
   1. `remaining = handle.budget_remaining()`; hết bất kỳ chiều nào → dừng `budget_exhausted`. Số lượt đã dùng ≥ `max_turns` (nhỏ hơn giữa `agent_spec.limits` và `job.budget`) → dừng `turn_limit`.
   2. `history = history_from_events(handle.job_events(), artifacts)`; `request = context.build(agent_spec, job, history, budget)`. `ContextExhaustedError` → dừng `context_exhausted`.
   3. `response = await adapter.complete(request)`.
   4. Phát `model_called{turn, provider, model, stop_reason, usage{input, output, cache_read, cache_write}, cost_usd, duration_s, response}` (`input` đã gồm `cache_read` và `cache_write` — [model-provider](../../architecture/model-provider.md) §4.2). Response vượt giới hạn payload của Step 019 → lưu artifact, payload giữ `response_ref`. Budget manager cập nhật từ event này qua handle.
4. `python/core/tool_calls.py`: `execute_calls(calls, registry, ctx) -> list[ToolResult]`. Nếu mọi call trong phản hồi có `registry.effects(tool) ⊆ {read}` và không có `ask_user` → chạy song song bằng `asyncio.gather`; còn lại chạy tuần tự đúng thứ tự model đưa ra. Tool không tồn tại coi như không chỉ đọc. `finish` (tool của group có control `finish`, hỏi qua `registry.controls_of(tool)`) luôn được xử lý sau cùng trong lượt. `call_id` lấy từ tool call của model.
5. `finish`: dispatch qua Registry (validate `summary`, Gate được gọi như mọi tool); Core nhận lời kết thúc qua `ToolResult.control.finish` (Step 031), không so tên tool → `verdict = await evaluation.verify(job, workspace, job_gates)`. `pass` → `succeeded`. Không có gate → `verify` trả `unverified` → `succeeded` với verdict `unverified`, và `summary` của `JobResult` được thêm dòng "Not verified: no executable gate" nếu agent chưa ghi. `fail` → lặp tiếp (phản hồi đến từ `verdict_recorded`, Step 036). `inconclusive` → lặp tiếp một lần; lần thứ hai liên tiếp → `failed: verification_inconclusive`.
6. `ask_user` và phê duyệt: `ToolResult` có `data.blocked == true` (Step 031) → dừng `blocked`, `reason="needs_human"`, `open_issues` chứa câu hỏi hoặc hành động đang chờ.
7. Phản hồi sai định dạng: một lượt bị tính là "sai định dạng" khi adapter báo tool call không phân tích được, hoặc mọi tool call trong lượt trả `unknown_tool`/`invalid_arguments`, hoặc phản hồi không có tool call nào. Lượt có ít nhất một tool call thành công đặt lại bộ đếm. Bộ đếm ≥ `core.max_malformed_turns` (theo OQ-12) → `failed: malformed_output`.
8. `stop_reason == "max_tokens"`: tool call có tham số chưa trọn không được chạy; lượt sau có message yêu cầu tiếp tục (sinh từ event, Step 036). Quá `core.max_continuations` lần liên tiếp (mặc định 2) → `failed: malformed_output`.
9. Lỗi provider (taxonomy của Step 020; retry do transport của Step 021 làm): `rate_limit`, `overloaded`, `server`, `network` đã hết retry → nếu có provider dự phòng cùng tier (Step 026) và chưa dùng thì phát `model_failed{provider, model, category, fallback_to}` rồi chuyển sang provider đó cho các lượt còn lại; không có → `failed: provider_error`. `auth`, `invalid_request` → `failed: provider_error` ngay (model-provider §8). `context_overflow` → `build` lại với ngân sách giảm 25% và thử lại một lần; vẫn lỗi → `failed: context_exhausted`.
10. Huỷ: không bắt `asyncio.CancelledError`; Runtime ghi `cancelled` (Step 038). `EventStoreError` cũng không bắt (Runtime dừng session an toàn). Exception khác ở tầng Core → `failed: system_error`, `summary` nêu tên lớp lỗi, traceback vào logger.
11. `python/core/stop.py`: hằng tên lý do dừng (khớp contracts §6) và hàm dựng `JobResult{job, status, reason, summary, verdict, open_issues, usage}`; `usage` cộng từ các `model_called` của job (`input_tokens` gồm cả phần cache). `changes` do Runtime điền (Step 038).
12. Viết scripted-agent test bằng ScriptedProvider (Step 020) theo mục 8.
13. Theo ADR-034, trước mỗi lời gọi model ghi event chứa header của request (id provider, model, tham số sinh, hash của tool definitions và system prompt), để mọi request dựng lại được từ event log; lần gọi thất bại (lỗi, huỷ, stream hỏng) ghi thành event riêng kèm mã lỗi chuẩn và usage, không đưa vào lịch sử model nhìn thấy. Tên event `[ĐỀ XUẤT · I-23]`.
14. Theo ADR-038: (a) chạm `max_turns` thì gọi thêm một lượt với `tool_choice: none`, vẫn gửi nguyên tool definitions để giữ prefix cache, kèm lời nhắc tóm tắt việc đã làm và việc còn dở; nội dung trả về vào `summary` của `JobResult`, job vẫn `failed: turn_limit`. Không làm lượt này khi hết token, chi phí hay thời gian. Thêm `tool_choice` vào `CanonicalRequest` nếu Step 020 chưa có. (b) Mỗi lần transport retry (callback `on_retry` của Step 021), Core ghi event `model_retry_scheduled{turn, attempt, kind, delivery, delay_s}`. (c) Khi job bị huỷ, Core huỷ coroutine của tool đang chạy để tool dừng hợp tác; dừng cứng sau thời hạn do Runtime làm (Step 038).

## 4. Technical Requirements

**Interface:**

```python
class AgentCore:
    def __init__(self, *, models: ModelRegistry, tools: ToolRegistry, context: ContextManager,
                 evaluation: EvaluationEngine, tool_context: Callable[[JobSpec], ToolContext],
                 config: CoreConfig) -> None: ...
    async def run(self, job: JobSpec, agent_spec: AgentSpec, handle: RuntimeHandle) -> JobResult: ...

class RuntimeHandle(Protocol):           # định nghĩa trong python/contracts
    async def emit(self, type: str, payload: Mapping[str, Any]) -> Event: ...
    def budget_remaining(self) -> BudgetRemaining: ...
    def job_events(self) -> Sequence[Event]: ...        # [ĐỀ XUẤT · ISSUES I-23] đọc event của job
    async def request_approval(self, request: ApprovalRequest) -> ApprovalOutcome: ...
    async def spawn_child(self, spec: JobSpec) -> str: ...   # P2: luôn lỗi (Step 038)

async def execute_calls(calls: Sequence[ToolCall], registry: ToolRegistry,
                        ctx: ToolContext) -> list[ToolResult]: ...
```

**Hành vi:**
- Ngoài lời gọi model, vòng lặp tất định ([agent-core](../../architecture/agent-core.md) §10): cùng script của ScriptedProvider cho cùng chuỗi event (bỏ qua `ts`).
- Không có trạng thái ngầm: dừng Core giữa job rồi gọi lại `run` trên cùng event log cho cùng request ở lượt kế tiếp.
- Mọi job kết thúc ở một trạng thái cuối trong giới hạn đã đặt (testing/strategy §6).

**Xử lý lỗi:**
- Lỗi tool là dữ liệu (ToolResult), không phải exception. Lỗi provider theo task 9. Lỗi hạ tầng theo task 10.

**Bảo mật:**
- Core không import `shiro.security.gate` và không gọi `check`; mọi tool call qua `dispatch`.
- Prompt vai trò và framing (Step 036, 041) nêu rõ dữ liệu không phải chỉ thị; Core không thực thi gì từ nội dung tool result.

**Giới hạn và hiệu năng:**
- Overhead của Core mỗi lượt (không tính model và tool) < 20 ms với lịch sử 200 lượt.
- `max_malformed_turns`, `max_continuations`, `max_turns` lấy từ cấu hình theo OQ-12 (Step 012).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 016 – Contracts as code và quy tắc phân lớp package](STEP_016_contracts_as_code.md): `JobSpec`, `JobResult`, `AgentSpec`, Protocol `RuntimeHandle`, test phân lớp.
- [Step 019 – Session store: event log, artifact store và replay (P2-02)](STEP_019_session_store.md): event `model_called`/`model_failed`, artifact cho response lớn.
- [Step 020 – Định dạng canonical, ProviderAdapter và provider giả](STEP_020_canonical_format_scripted_provider.md): `ProviderAdapter.complete`, taxonomy lỗi, `stop_reason`, ScriptedProvider.
- [Step 027 – Budget manager và kế toán usage (P2-13)](STEP_027_budget_manager.md): ngữ nghĩa `budget_remaining`, tính chi phí, điều kiện `budget_exhausted`.
- [Step 031 – Tool Registry v0 và tool điều khiển cơ bản](STEP_031_tool_registry.md): `dispatch`, `effects`, tool `finish`/`ask_user` của plugin `agent`, tín hiệu `control.finish`, dấu `data.blocked`.
- [Step 036 – Context Manager v0 (P2-08)](STEP_036_context_manager_v0.md): `build`, `history_from_events`, `ContextExhaustedError`.

**Phụ thuộc đã cắt (ADR-036):** Step 035: Step 035 (gate kiểm chứng) ở giai đoạn D; ở giai đoạn A `finish` trả verdict `unverified`, Step 035 nối `verify` vào vòng lặp.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-010 (Accepted); ADR-017; giá trị mặc định OQ-12 (Step 012); ADR-023 (provider do người dùng chọn).

**Công cụ / môi trường:** Không có yêu cầu riêng (scripted-agent test không gọi model thật).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/core/loop.py` | `AgentCore.run`, vòng lặp, xử lý provider |
| Module | `python/core/tool_calls.py` | `execute_calls` (song song/tuần tự) |
| Module | `python/core/stop.py` | Lý do dừng, dựng `JobResult` |
| Test | `python/tests/unit/core/` | Scripted-agent test cho từng điều kiện dừng và luồng |

## 7. Acceptance Criteria

- [ ] AC1. Scripted-agent test cho từng dòng của bảng điều kiện dừng (trừ `cancelled` — có ở Step 038) cho đúng `status` và `reason`; mỗi test kết thúc trong ≤ 2 giây.
- [ ] AC2. Song song: 3 call chỉ đọc, mỗi tool giả ngủ 0,3 giây → tổng < 0,6 giây; 1 call ghi + 2 call đọc → chạy tuần tự đúng thứ tự model đưa ra (bộ ghi thứ tự xác nhận) và tổng ≥ 0,9 giây.
- [ ] AC3. `finish` với gate giả `pass` → `succeeded`; `fail` rồi `pass` ở lần `finish` sau → `succeeded` và request thứ hai sau lần fail chứa nội dung failure; không có gate → `succeeded` với verdict `unverified` và `summary` có "Not verified"; `inconclusive` 2 lần liên tiếp → `failed: verification_inconclusive`.
- [ ] AC4. `ask_user` (hoặc phê duyệt) trả `data.blocked` → `blocked`, `reason == "needs_human"`, `open_issues` khác rỗng.
- [ ] AC5. Provider giả ném `overloaded` hết retry, có provider dự phòng → có `model_failed` với `fallback_to` và các lượt sau dùng provider dự phòng; không có dự phòng → `failed: provider_error`; `auth` → `failed: provider_error` không thử dự phòng; `context_overflow` hai lần → `failed: context_exhausted`.
- [ ] AC6. `max_tokens` một lần → lượt sau có yêu cầu tiếp tục và job vẫn kết thúc `succeeded`; `max_tokens` 3 lần liên tiếp → `failed: malformed_output`.
- [ ] AC7. Tất định: chạy cùng script 2 lần → chuỗi `(type, payload)` của event bằng nhau (bỏ `ts`). Không trạng thái ngầm: huỷ `run` sau lượt 3, gọi lại `run` trên cùng event log → request lượt 4 giống hệt request lượt 4 của lần chạy liền mạch.
- [ ] AC8. `JobResult.usage.input_tokens` bằng tổng `usage.input` của các `model_called` (đã gồm cache); test AST: `python/core` không import `shiro.security.gate` và không import `shiro.runtime`.
- [ ] AC9. `python -m pytest python/tests/unit/core -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC10. Replay event log của một session có một lần gọi lỗi rồi thử lại thành công: dựng lại được đúng request của từng lần gọi; lịch sử gửi cho lần gọi sau không chứa lần thất bại; event của lần thất bại có mã lỗi chuẩn và usage (ADR-034).
- [ ] AC11. ScriptedProvider gọi tool liên tục với `max_turns=3` → request thứ 4 có `tool_choice: none` và tool definitions giống từng byte request thứ 3, `JobResult.summary` là nội dung lượt đó, trạng thái `failed: turn_limit`; hết token thì không có lượt thêm; transport giả retry 2 lần → 2 event `model_retry_scheduled` có `delivery` (ADR-038).

## 8. Testing

- **Unit (scripted-agent):** ScriptedProvider + Registry thật với group giả + Evaluation giả + `RuntimeHandle` giả dựa trên `EventStore` thật trong thư mục tạm. Ca: từng điều kiện dừng, song song/tuần tự, `finish` với các verdict, `ask_user`, phản hồi bị cắt, sai định dạng, lỗi provider và dự phòng, tràn context, tất định và không trạng thái ngầm; assertion của ScriptedProvider: danh sách tool không đổi giữa các lượt, job brief luôn có (testing/strategy §4).
- **Integration / e2e:** qua Runtime ở Step 038 và qua HTTP ở Step 042.
- **Lệnh:** `python -m pytest python/tests/unit/core -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc event log của một test mẫu, đối chiếu thứ tự với sequence ở lifecycle-and-data-flow §3.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 13 và AC10 (ghi header request trước khi gọi model, event cho lần gọi thất bại) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2; Bỏ phụ thuộc Step 035 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 14 và AC11 (lượt tóm tắt khi chạm `max_turns`, event retry, huỷ hợp tác) |
