# Step 038 – Agent Runtime v0: session, job và phê duyệt

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** ADR-015; ADR-022; ADR-023; ADR-025; ADR-028; ADR-029; [agent-runtime](../../architecture/agent-runtime.md) §3–§5, §8–§10; [lifecycle-and-data-flow](../../design/lifecycle-and-data-flow.md) §1–§3; [security](../../architecture/security.md) §4.3–§4.4; ADR-034; ADR-036; ADR-038
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Có Runtime API độc lập transport: `start_session`, `submit`, `approve`/`deny`, `cancel`, `status`, `subscribe_events`. Runtime tạo job gốc cấp 0, chạy Agent Core, quản lý state machine của job, phê duyệt (một lần / mẫu cho cả phiên / từ chối / hết hạn), huỷ, chế độ không giám sát, và luôn cho biết provider và model đang dùng (ADR-023). HTTP API (Step 040) chỉ ánh xạ các thao tác này.

## 2. Description

**Theo ADR-036:** Step 030 ở giai đoạn C; phê duyệt và chế độ không giám sát dùng guard tối thiểu của Step 092; chế độ `plan`/`auto` thêm ở Step 030.

[agent-runtime](../../architecture/agent-runtime.md) §5 định nghĩa tập thao tác client → Runtime, độc lập transport (ADR-022); `resume` là [Step 039](STEP_039_resume_recovery.md). Runtime không gọi model trực tiếp ([overview](../../architecture/overview.md) §4.2): nó dựng và inject các thành phần, còn Agent Core gọi adapter. Không có trạng thái toàn cục; mọi thứ đi qua session (§10).

State machine theo [lifecycle-and-data-flow](../../design/lifecycle-and-data-flow.md) §2:

| Từ | Được chuyển sang |
|---|---|
| `pending` | `ready`, `blocked`, `cancelled` |
| `ready` | `running`, `cancelled` |
| `running` | `waiting_approval`, `succeeded`, `failed`, `escalated`, `blocked`, `cancelled`, `ready` (chỉ khi resume) |
| `waiting_approval` | `running`, `cancelled`, `ready` (chỉ khi resume) |
| `blocked` | `ready`, `cancelled` |
| `succeeded`, `failed`, `escalated`, `cancelled` | (trạng thái cuối) |

Hai cạnh `running → ready` và `waiting_approval → ready` là cạnh resume của lifecycle §2 (resume sau khi dừng hoặc crash, approval cũ hết hiệu lực — §7). Chỉ `resume` (Step 039) được dùng hai cạnh này, với lý do `resumed`.

Phê duyệt theo [security](../../architecture/security.md) §4.4: duyệt một lần, duyệt mẫu cho cả phiên (trở thành `SessionRule` của Gate ở bước 4, không áp cho `destructive`), từ chối kèm lý do gửi lại agent, hết hạn → `deny`. Không bao giờ tự đồng ý khi hết hạn (agent-runtime §9). Chạy không giám sát: mọi `ask` → `blocked` (§4.3).

**Trong phạm vi:**
- `Runtime`, `Session`, state machine job + reducer, `ApprovalManager`, `RuntimeHandle`.
- Dựng session: cấu hình, plugin đi kèm qua loader v0 (Step 095), provider đang chọn, Tool Registry + tool group của plugin đang bật, Context Manager, Evaluation Engine, Agent Core.
- Tạo job gốc từ request, phân giải gate, checkpoint trước khi chạy, điền `JobResult.changes`.

**Ngoài phạm vi:**
- Resume sau crash: Step 039. Endpoint HTTP, SSE: [Step 040](STEP_040_http_api_v0.md). AgentSpec mặc định thật: [Step 041](STEP_041_default_agent_prompt.md) (test dùng spec giả).
- Job con và `spawn_child`: Step 072. Scheduler đầy đủ: Step 074. Hook Bus: Step 051. Phản hồi người cho job `blocked`: Step 068.

## 3. Tasks

1. `python/runtime/jobs.py`: enum `JobState`, bảng chuyển ở mục 2 (gồm hai cạnh resume của lifecycle §2), `JobStateMachine.transition(job_id, to, reason)` phát `job_state_changed{from, to, reason}`; chuyển không hợp lệ → `InvalidTransitionError`, không ghi event. Đăng ký reducer cho `job_created` và `job_state_changed` vào registry của Step 019.
2. `python/runtime/session.py`: `Session` giữ `EventStore`/`ArtifactStore` (Step 019), cấu hình đã gộp (Step 018), `PermissionPolicy` (Step 030), `ToolRegistry` đã đăng ký mọi tool group của plugin đang bật (`load_bundled` của Step 095, kèm `controls` đã cấp; gồm `agent` và 4 group cơ bản của Step 032–034), L0 dựng một lần bằng `tool_definitions(agent.tools.pinned, provider.pinned_extra, events=<EventStore của session>)` (Step 031: tên `pinned_extra` không tồn tại bị bỏ kèm cảnh báo, tool pinned thiếu là lỗi), `ContextManager`, `EvaluationEngine`, `AgentCore`, hàng đợi job FIFO và tối đa một job `running` (job `blocked` hoặc kết thúc thì nhả slot).
3. `start_session(workspace, options) -> SessionInfo`: kiểm workspace, tạo session với state trong `~/.shiro/sessions/<id>/` (Step 019, ADR-025: không ghi state vào repo đích), nạp cấu hình chỉ từ phía agent (Step 018, không đọc `<repo>/.shiro/`), nạp `AGENTS.md` như dữ liệu (Step 036), chọn provider theo cấu hình (adapter lấy từ plugin `provider` đã nạp; Model Registry, Step 026; người dùng chọn — ADR-023), phát `session_started{workspace, provider: {id, model}, mode, unattended, schema}`. Repo không phải git → cảnh báo trong payload (execution-engine §8).
4. `submit(session_id, request, options) -> job_id`: phát `request_received{text, options}`; dựng `JobSpec` gốc: `agent` = AgentSpec mặc định (Step 041, inject được), `goal` = nội dung request, `acceptance`/`scope` từ `options` (mặc định `scope.write = ["**"]`), `gates = resolve_gates(options.gates, user_project_gates, instructions.test_commands)` (Step 035; `user_project_gates` lấy từ thiết lập theo dự án của người dùng trong `~/.shiro/`, không đọc từ repo đích — ADR-025), `budget` từ cấu hình (OQ-12) và `options`, `mode` (mặc định `ask` — ADR-028) và `unattended` theo luật ghi đè của Step 018. Phát `job_created{spec, gates, mode, unattended}` rồi chuyển `pending → ready`.
5. Chạy job khi có slot: `ready → running`; tạo checkpoint (Step 029, có sẵn qua Step 037) trước khi Core chạy và ghi ref vào payload `job_state_changed`; chạy `AgentCore.run(job, spec, handle)` trong `asyncio.Task`. Khi có `JobResult`: điền `changes.files` từ diff so với checkpoint, chuyển sang `status` của kết quả kèm `reason`, đặt `JobResult` trong payload của `job_state_changed` cuối.
6. `python/runtime/approvals.py`: `ApprovalManager`:
   - `request(job, ApprovalRequest)` → sinh `request_id`, phát `approval_requested{request_id, job, kind: "permission" | "question", tool, args, effects, reason, rule_id, impact, expires_at}`, chuyển `running → waiting_approval`, chờ `asyncio.Future` tối đa `approvals.timeout_s`.
   - `approve(request_id, reason=None, scope="once", pattern=None)` / `deny(request_id, reason)` → phát `approval_resolved{request_id, outcome, scope, reason, session_rule?}`, chuyển về `running`.
   - Hết hạn → `approval_resolved{outcome: "timeout"}` → kết quả `timeout` (Registry trả `approval_timeout`). Không đường nào biến hết hạn thành `approved`.
   - `scope="session_pattern"`: dựng `SessionRule` từ request (mặc định khớp đúng `tool` và giá trị `command`/đường dẫn của request; `pattern` do client gửi phải khớp chính request đang chờ). Request có `rule_id` bắt đầu bằng `hard:` (destructive, file bí mật) → `InvalidApprovalScopeError`, request vẫn chờ.
   - Không giám sát: không chờ; phát `approval_requested` và `approval_resolved{outcome: "blocked"}` ngay, trả `blocked`.
   - Câu hỏi `ask_user` dùng cùng cơ chế với `kind: "question"`; câu trả lời là `reason` của `approve` `[ĐỀ XUẤT — không thêm thao tác mới; chốt ở contracts v1, ISSUES I-23]`.
7. Reducer luật phiên: gom `session_rule` từ các `approval_resolved` thành danh sách `SessionRule` của session; `ToolContext.session_rules()` và Evaluation đọc từ đây.
8. `python/runtime/handle.py`: `RuntimeHandle` cho từng job: `emit` (gắn `job`, cập nhật Budget manager của Step 027 khi là `model_called`), `budget_remaining()`, `job_events()`, `request_approval`, `ask_user`, `spawn_child` → luôn ném `NotSupportedError("delegate chưa hỗ trợ ở P2 — Step 072")`.
9. `cancel(job_id)`: `pending`/`ready`/`blocked` → `cancelled` ngay; `waiting_approval` → giải quyết approval với `outcome: "cancelled"` rồi huỷ task; `running` → huỷ task của Core (runner kill cây process qua Job Object, Step 028) và chuyển `cancelled` khi task dừng; trạng thái cuối → `InvalidTransitionError`.
10. `status(session_id=None) -> StatusSnapshot`: mỗi session gồm workspace, provider và model đang dùng (tính từ `session_started`, `model_called` gần nhất và `model_failed.fallback_to`), mode, unattended; mỗi job gồm state, reason, số lượt, usage, ngân sách còn lại, approval đang chờ.
11. `subscribe_events(session_id, from_seq=1) -> AsyncIterator[Event]` dùng `EventStore.subscribe` (Step 019).
12. `close()`: ngừng nhận request, huỷ task Core với cờ `shutting_down` (không ghi `cancelled`, để job còn `running` cho resume), đợi runner dọn process, phát `session_ended{reason: "shutdown"}`, đóng store.
13. Viết test theo mục 8; test AST: không module nào trong `python/runtime` gọi `.complete(` hoặc `.stream(` của adapter; không có biến cấp module có thể thay đổi giữ trạng thái session.
14. Theo ADR-034, thêm hàng đợi tin cho session: `followup` xếp cho lượt sau; `steer` được nhận ở ranh giới bước kế tiếp của job đang chạy (trước lời gọi model tiếp theo), không huỷ job; `inject` thêm context cho lượt kế tiếp, không đánh thức session đang rỗi. Mỗi tin được ghi event trước khi model thấy.
15. Theo ADR-038: (a) `ApprovalRequest` của tool có effect `write` kèm diff unified đã redact; diff vượt giới hạn thì phần dư lưu artifact. (b) Người dùng từ chối một yêu cầu thì các lời gọi chưa chạy trong cùng lượt không chạy; mỗi lời gọi đó trả `permission_denied` với `data.reason = "sibling_denied"`. (c) Tin `followup` / `steer` / `inject` có `message_id` do client đặt: gửi lại cùng id và cùng nội dung là idempotent, khác nội dung thì lỗi; tin chưa giao huỷ được bằng `cancel_message(job_id, message_id)`; mục điều khiển giữ thứ tự, `steer` gửi sau không được giao trước nó. (d) `cancel(job_id)` huỷ hợp tác trước, chờ `runtime.cancel_grace_s` (mặc định 5) rồi mới dừng cứng cây process qua Job Object.

## 4. Technical Requirements

**Interface:**

```python
class Runtime:
    async def start_session(self, workspace: str, options: Mapping[str, Any] | None = None) -> SessionInfo: ...
    async def submit(self, session_id: str, request: str, options: Mapping[str, Any] | None = None) -> str: ...
    async def approve(self, request_id: str, reason: str | None = None,
                      scope: Literal["once", "session_pattern"] = "once",
                      pattern: Mapping[str, str] | None = None) -> None: ...
    async def deny(self, request_id: str, reason: str) -> None: ...
    async def cancel(self, job_id: str) -> None: ...
    def status(self, session_id: str | None = None) -> StatusSnapshot: ...
    def subscribe_events(self, session_id: str, from_seq: int = 1) -> AsyncIterator[Event]: ...
    async def close(self) -> None: ...

class ApprovalManager:
    async def request(self, job_id: str, req: ApprovalRequest) -> ApprovalOutcome: ...   # approved|denied|timeout|blocked|cancelled
```

**Hành vi:**
- Trạng thái session và job là hàm của event: dựng lại bằng `replay` + reducer ra đúng `status()` hiện tại.
- Một session chỉ có một job `running`; job khác chờ FIFO ở `ready`.
- `submit` trả về ngay; job chạy nền.

**Xử lý lỗi:**
- Id không tồn tại → `NotFoundError`; chuyển trạng thái sai → `InvalidTransitionError`; phạm vi phê duyệt sai → `InvalidApprovalScopeError`. Step 040 ánh xạ thành mã lỗi HTTP.
- `EventStoreError` → dừng session an toàn: huỷ job, không ghi thêm, `status` báo session lỗi (agent-runtime §8).

**Bảo mật:**
- Hết hạn = `deny`; không tự đồng ý. Luật phiên không mở được `destructive` hay lệnh nhắc tới file bí mật.
- `options` của request không ghi đè được khoá nhạy cảm (Step 018), ví dụ nâng `mode` lên `auto` khi cấu hình cấm.
- Provider và model đang dùng luôn có trong `session_started`, `model_called` và `status()` (ADR-023).

**Giới hạn và hiệu năng:**
- `cancel` đưa job tới `cancelled` trong ≤ 5 giây kể cả khi đang chạy lệnh shell.
- `approvals.timeout_s` cấu hình được (giá trị mặc định trong cấu hình mặc định của Step 018; UX phê duyệt theo ADR-028 và security §4.4).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 018 – Cấu hình nhiều lớp (P2-03)](STEP_018_layered_config.md): cấu hình 5 lớp, `options` của `submit` là lớp 5, chặn ghi đè khoá nhạy cảm.
- [Step 019 – Session store: event log, artifact store và replay (P2-02)](STEP_019_session_store.md): `SessionStore`, `EventStore.subscribe`, registry reducer, `replay`.
- [Step 027 – Budget manager và kế toán usage (P2-13)](STEP_027_budget_manager.md): ngân sách theo job, cập nhật từ `model_called`, `budget_remaining`, `budget_warning`.
- [Step 037 – Agent Core v0 (P2-07)](STEP_037_agent_core_v0.md): `AgentCore.run`, Protocol `RuntimeHandle`, `JobResult`.
- [Step 092 – Guard tối thiểu cho giai đoạn A](STEP_092_guard_minimal.md): phê duyệt và chế độ không giám sát qua guard tối thiểu.
- [Step 095 – Plugin loader v0: nạp plugin đi kèm từ manifest](STEP_095_plugin_loader_v0.md): `load_bundled` khi dựng session, `controls` đã cấp.

**Phụ thuộc đã cắt (ADR-036):** Step 030: Step 030 ở giai đoạn C; phê duyệt và chế độ không giám sát dùng guard tối thiểu của Step 092; chế độ `plan`/`auto` thêm ở Step 030.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-028 (chế độ `plan`/`ask`/`auto`, mặc định `ask`, UX phê duyệt); ADR-025 và ADR-029 (cấu hình và state chỉ ở `~/.shiro/`, tên `shiro`); ADR-023 (hiển thị provider).

**Công cụ / môi trường:** Windows, git (checkpoint trong integration test).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/runtime/runtime.py` | `Runtime` và các thao tác |
| Module | `python/runtime/session.py` | `Session`, dựng thành phần, hàng đợi job |
| Module | `python/runtime/jobs.py` | `JobState`, bảng chuyển, reducer |
| Module | `python/runtime/approvals.py` | `ApprovalManager`, reducer luật phiên |
| Module | `python/runtime/handle.py` | `RuntimeHandle` |
| Test | `python/tests/unit/runtime/`, `python/tests/integration/runtime/` | State machine, phê duyệt, status, huỷ, luồng đầy đủ |

## 7. Acceptance Criteria

- [ ] AC1. Test bảng: mọi cặp (từ, sang) trong 10 × 10 trạng thái: cặp có trong bảng mục 2 (khớp lifecycle §2) được chấp nhận, mọi cặp khác ném `InvalidTransitionError` và không ghi event; hai cạnh resume chỉ dùng được với lý do `resumed`.
- [ ] AC2. Phê duyệt một lần: request `ask` → `approval_requested`, job `waiting_approval`; `approve` → `approval_resolved{outcome: "approved"}`, job `running`, tool chạy. Lần gọi giống hệt sau đó vẫn hỏi lại.
- [ ] AC3. Duyệt mẫu cho phiên: sau `approve(scope="session_pattern")`, lần gọi khớp mẫu được Gate cho `allow` (`rule_id` bắt đầu `session:`) mà không có `approval_requested` mới; với request `rule_id="hard:destructive"` → `InvalidApprovalScopeError`, request vẫn chờ.
- [ ] AC4. `deny(reason="dùng thư mục khác")` → ToolResult `permission_denied` chứa lý do; hết hạn (timeout 0,2 giây) → `approval_resolved{outcome: "timeout"}` và `approval_timeout`; test lặp 100 lần với thời điểm `approve` ngẫu nhiên quanh mốc hết hạn: không lần nào ghi `approved` sau khi đã ghi `timeout`.
- [ ] AC5. Không giám sát: lời gọi cần `ask` → `approval_resolved{outcome: "blocked"}` ngay, job kết thúc `blocked` với `reason == "needs_human"`, có `job_state_changed` tương ứng.
- [ ] AC6. Integration (repo tạm + ScriptedProvider): `cancel` khi tool đang chạy lệnh PowerShell 60 giây → job `cancelled` trong ≤ 5 giây, process con không còn.
- [ ] AC7. `status()` có `provider.id` và `provider.model` khớp cấu hình; sau khi Core phát `model_failed{fallback_to}`, `status()` hiện provider dự phòng; `session_started` có trường `provider`.
- [ ] AC8. Hai `submit` liên tiếp trong một session: job thứ hai ở `ready` cho tới khi job đầu kết thúc, rồi mới `running`; `spawn_child` ném `NotSupportedError`.
- [ ] AC9. `replay` event log của một session mẫu bằng reducer ra trạng thái job và luật phiên bằng trạng thái trong bộ nhớ trước đó; test AST của task 13 pass.
- [ ] AC10. `python -m pytest python/tests/unit/runtime python/tests/integration/runtime -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC11. Job đang chạy nhận `steer` → lời gọi model kế tiếp có tin đó và job không bị huỷ; `followup` gửi khi job đang chạy chỉ chạy sau khi job xong; `inject` vào session rỗi không mở lượt mới, lượt kế tiếp thấy nội dung đó (ADR-034).
- [ ] AC12. Ghi đè file cần phê duyệt → `approval_requested` có diff; từ chối lời gọi đầu trong một lượt có 3 lời gọi → hai lời gọi sau có `sibling_denied` và không chạy; gửi `steer` hai lần cùng `message_id` → chỉ giao một lần; huỷ tin chưa giao → tin không xuất hiện trong request; `cancel` khi `shell.run` chạy lệnh bỏ qua tín hiệu dừng → cây process bị dừng trong vòng `cancel_grace_s` + 1 giây (ADR-038).

## 8. Testing

- **Unit:** bảng chuyển trạng thái; `ApprovalManager` (once, session_pattern, deny, timeout, blocked, cancelled, câu hỏi); reducer luật phiên; `RuntimeHandle` (budget, `spawn_child`); `status`; hàng đợi FIFO; `close` không ghi `cancelled`. Core giả trả `JobResult` định sẵn.
- **Integration:** Runtime thật + ScriptedProvider + tool group thật trong repo git tạm: luồng "tạo file abc.py" có phê duyệt (đúng thứ tự event của lifecycle §3), huỷ khi lệnh đang chạy, không giám sát → `blocked`.
- **Lệnh:** `python -m pytest python/tests/unit/runtime python/tests/integration/runtime -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** chạy một session mẫu bằng script dev, đọc event log và `status()` để đối chiếu.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 14 và AC11 (hàng đợi tin followup/steer/inject) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2; Bỏ phụ thuộc Step 030; Thêm phụ thuộc Step 092 |
| 2026-11-30 | NOT_STARTED | Theo ADR-037: plugin đi kèm ở `python/plugins/`, thêm phụ thuộc Step 095 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 15 và AC12 (diff khi phê duyệt, `sibling_denied`, `message_id`, huỷ có thời hạn) |
