# Step 051 – Hook Bus (P3-07)

> **Giai đoạn:** B — Plugin hoá và nhóm công việc · **Khối:** P3 — Tool System & Skills · **Phân loại:** Important · **Ánh xạ:** P3-07; ADR-015; [agent-runtime](../../architecture/agent-runtime.md) §4.7; [security](../../architecture/security.md) §4.2; [ISSUES I-15](../ISSUES.md#i-15); ADR-036
> **Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Người dùng và tổ chức tự động hoá được quanh vòng lặp agent bằng hook ở 5 điểm: `pre_tool_call` (chặn được), `post_tool_call`, `job_started`, `job_finished`, `session_end`. Hook là lệnh ngoài (nhận JSON qua stdin, trả JSON qua stdout) hoặc plugin Python, có timeout và được cô lập lỗi. Hook chạy sau Permission Gate và chỉ có thể thêm chặn: không hook nào biến `deny` thành `allow`. Mỗi lần chạy hook có một event.

## 2. Description

[agent-runtime](../../architecture/agent-runtime.md) §4.7 đã định nghĩa điểm hook, hai loại hook, timeout, và quy tắc "lỗi của hook không làm sập job, trừ hook được cấu hình là bắt buộc". Step này bổ sung thứ tự với Gate, giao thức của hook lệnh ngoài và ngữ nghĩa lỗi.

Thứ tự trong `ToolRegistry.dispatch` `[ĐỀ XUẤT]`: resolve → validate → `PermissionGate.check` → nếu `deny` thì dừng, hook không chạy → nếu `allow` hoặc `ask` thì chạy các hook `pre_tool_call` → có hook `block` thì trả `permission_denied`, không hỏi người → nếu `ask` thì xin phê duyệt → invoke → `post_tool_call`. Hook chạy trước bước xin phê duyệt để người dùng không phải duyệt một lời gọi sẽ bị chặn; thứ tự này chờ Step 010 chốt theo [ISSUES I-23](../ISSUES.md#i-23). Registry vẫn là nơi duy nhất gọi Gate.

Tên điểm `session_end` khác tên event `session_ended` ([ISSUES I-15](../ISSUES.md#i-15)): dùng cách đặt tên đã thống nhất ở contracts v1 (Step 010).

Phân lớp (Step 016): Hook Bus nằm ở `python/runtime/hooks.py`. Registry (lớp tools) chỉ biết Protocol `ToolCallInterceptor` khai báo trong `python/contracts` `[ĐỀ XUẤT · ISSUES I-05]`; Runtime inject hiện thực dùng Hook Bus. Ba điểm của job và session do Runtime phát từ state machine của Step 038.

**Trong phạm vi:**
- Manifest `kind: hook`, handler cho loader của Step 047.
- `HookBus`, hook lệnh ngoài (qua runner, Job Object, timeout), hook Python (import lười).
- Tích hợp vào dispatch và state machine của job/session.
- Ngữ nghĩa lỗi, `required`, redaction payload, event.

**Ngoài phạm vi:**
- Hook sửa tham số hoặc kết quả tool: không hỗ trợ (hook chỉ `allow`/`block`) `[ĐỀ XUẤT]`.
- Hook theo sự kiện file (kiểu Kiro): cần ADR mới.
- Dùng hook để chặn tool trong bench chọn tool: [Step 057](STEP_057_phase3_exit_m3.md).

## 3. Tasks

1. Đọc agent-runtime §4.7, contracts v1 §9 (tên event, I-15), ADR OQ-15 của Step 046 (nguồn được phép cho hook). Ghi quy tắc vào docstring đầu `python/runtime/hooks.py`.
2. Schema manifest `kind: hook` (đề xuất bổ sung contracts nếu chưa có) `[ĐỀ XUẤT]`: `name`, `version`, `shiro_api`, `points[]`, `match.tools[]` (glob trên tên `group.tool`, chỉ dùng cho hai điểm tool), `runtime{type: command, command, args[], env_allowlist[]}` hoặc `runtime{type: python, entry: "module:callable"}`, `timeout_s` (mặc định 10, trần cấu hình), `required` (mặc định `false`). Đăng ký `KindHandler` cho `hook` vào loader của Step 047. Hook chỉ đến từ cấu hình người dùng (`~/.shiro/`) hoặc từ plugin trong thư mục được phép; Shiro không đọc cấu hình từ repo đích nên repo không khai báo được hook (ADR-025).
3. Trong `python/runtime/hooks.py`, hiện thực `HookBus` (một instance mỗi session, đóng băng cùng registry), `CommandHookRunner`, `PythonHookRunner` theo interface ở mục 4. Hook của một điểm chạy tuần tự theo tên tăng dần; `pre_tool_call` dừng ở hook `block` đầu tiên.
4. Hook lệnh ngoài chạy bằng `ProcessRunner.run_argv(argv, cwd, timeout=..., input=<JSON bytes>)` của Step 028 (ghi stdin rồi đóng); không thêm đường chạy process mới.
5. Hook lệnh ngoài: chạy `command` + `args` không qua shell, placeholder `${plugin_dir}`, `cwd` = `workspace_root` của session, env = `child_env(...)` với `env_allowlist` của manifest (Step 017; key provider và token của HTTP API luôn bị loại, kể cả khi `env_allowlist` liệt kê tên biến đó), Job Object và timeout của runner. stdin là một object JSON:
   - Chung: `{schema: 1, point, session, job, ts}`.
   - `pre_tool_call`: thêm `tool`, `effects`, `args` (đã redact, cắt ở 16 KiB), `gate{decision, reason}`, `mode`.
   - `post_tool_call`: thêm `tool`, `result{ok, error_code, content_excerpt (≤4 KiB, đã redact), truncated}`.
   - `job_started`: `agent`, `goal`; `job_finished`: `status`, `reason`, `verdict`; `session_end`: danh sách job và trạng thái cuối.
   - stdout (≤64 KiB) là JSON `{decision: "allow" | "block", reason}`; chỉ `pre_tool_call` dùng `decision`, các điểm khác bỏ qua stdout. Exit code ≠ 0, stdout không phải JSON hoặc `decision` lạ → lỗi hook. stderr được redact và ghi log.
6. Hook Python: import `entry` ở lần chạy đầu (lỗi import = lỗi hook); callable nhận `HookEvent`, trả `HookDecision` hoặc `None` (= allow). Hàm async chạy với `asyncio.wait_for`; hàm đồng bộ chạy trong thread pool, quá giờ thì bỏ kết quả (thread không bị kill — ghi rõ giới hạn trong docstring và yêu cầu hook Python không chặn lâu).
7. Thêm Protocol `ToolCallInterceptor` vào `python/contracts` và gọi trong `ToolRegistry.dispatch` (Step 031) đúng thứ tự ở mục 2. Hook `block` → `ToolResult(ok=False, error.code="permission_denied", message="hook:<name>: <reason>")`, reason cắt 500 ký tự; không phát `approval_requested`, không invoke.
8. `post_tool_call` chạy sau mỗi lần invoke (kể cả khi tool trả lỗi); không chạy khi tool không được invoke (Gate deny, hook block, tham số sai).
9. Trong Runtime (Step 038): phát `job_started` khi job chuyển sang `running` lần đầu, `job_finished` khi job vào trạng thái cuối, `session_end` khi session đóng. Khi resume (Step 039), không phát lại điểm đã có event trong log `[ĐỀ XUẤT]`.
10. Ngữ nghĩa lỗi (lỗi gồm exception, exit code ≠ 0, output sai, timeout):
    - Hook không `required`: ghi event, coi như `allow`, job chạy tiếp.
    - Hook `required` ở `pre_tool_call`: `block` (fail-closed). Ở `job_started` hoặc `post_tool_call`: job chuyển `failed` với reason `hook_failed` `[ĐỀ XUẤT]`. Ở `job_finished`, `session_end`: chỉ ghi event mức lỗi (job/session đã kết thúc).
    - Hook Bus không bao giờ ném exception ra Registry hay Core.
11. Event cho mỗi lần chạy: `hook_executed{hook, point, tool?, decision, duration_ms, required, error?}`. Nếu contracts v1 chưa có loại event này, đề xuất bổ sung contracts §9 (tăng `schema`) trước khi code; đề xuất đã ghi ở [ISSUES I-23](../ISSUES.md#i-23).
12. Cập nhật agent-runtime §4.7 (thứ tự với Gate, giao thức stdin/stdout, ngữ nghĩa `required`) và security §4.2 (hook chạy sau Gate, chỉ thêm chặn).
13. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
class HookPoint(StrEnum):
    PRE_TOOL_CALL = "pre_tool_call"
    POST_TOOL_CALL = "post_tool_call"
    JOB_STARTED = "job_started"
    JOB_FINISHED = "job_finished"
    SESSION_END = "session_end"          # theo tên chốt ở contracts v1 (I-15)

@dataclass(frozen=True, slots=True)
class HookDecision:
    decision: Literal["allow", "block"]
    reason: str = ""

class HookBus:
    def register(self, spec: HookSpec) -> None: ...      # chỉ trước khi session chạy job đầu tiên
    async def fire(self, point: HookPoint, payload: Mapping[str, Any]) -> HookOutcome: ...

class ToolCallInterceptor(Protocol):                     # python/contracts
    async def before_invoke(self, call: ToolCallInfo, gate: Decision) -> HookDecision: ...
    async def after_invoke(self, call: ToolCallInfo, result: ToolResult) -> None: ...
```

**Hành vi:**
- Kết quả cuối của một tool call = Gate trước, rồi hook: `deny` → `deny`; `allow`/`ask` + có `block` → `deny`; `allow` + không `block` → `allow`; `ask` + không `block` → hỏi người như cũ.
- Hook không đổi được `args`, `result`, quyết định của Gate hay danh sách tool.
- Chạy không giám sát (Step 038): hook hoạt động như bình thường; `ask` vẫn thành `blocked` theo security §4.3.

**Xử lý lỗi:**
- Như Task 10. Tổng thời gian hook cho một điểm tối đa 30 s `[ĐỀ XUẤT]`; vượt thì các hook còn lại bị coi là lỗi timeout.

**Bảo mật:**
- Hook là code chạy ở mỗi tool call nên cần mức tin cậy cao: chỉ nạp từ nguồn được phép theo ADR OQ-15.
- Payload qua `Redactor.redact_obj` trước khi serialize; env của hook lệnh ngoài không chứa secret của Shiro, gồm key provider và token của HTTP API.
- `reason` của hook vào context qua `ToolResult` nên được đóng khung là dữ liệu (Step 036).
- Hook lệnh ngoài là process cục bộ nên gọi được HTTP API của Shiro, nhưng mọi endpoint bắt buộc token và token không có trong env của hook, nên hook không tự duyệt được hành động đang chờ ([ISSUES I-21](../ISSUES.md#i-21)); rủi ro còn lại (process cùng user đọc file hoặc bộ nhớ của Shiro) theo security §4.1.

**Giới hạn và hiệu năng:**
- Không có hook nào đăng ký: overhead của `dispatch` < 1 ms mỗi call (đo trong test).
- `args` trong payload ≤16 KiB, `content_excerpt` ≤4 KiB, stdout ≤64 KiB (cấu hình được).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 038 – Agent Runtime v0: session, job và phê duyệt](STEP_038_agent_runtime_v0.md): state machine job/session để phát `job_started`, `job_finished`, `session_end`; luồng phê duyệt; event sink.
- [Step 047 – Plugin loader và validate manifest (P3-01)](STEP_047_plugin_loader.md): quét và kiểm tin cậy plugin `kind: hook`, `KindHandler`.

**Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md).

**Quyết định cần có:** tên điểm `session_end` / event `session_ended` theo contracts v1 (I-15); ADR OQ-15 về nguồn hook (Step 046); loại event `hook_executed` trong contracts §9.

**Công cụ / môi trường:** Windows; PowerShell hoặc Python để viết hook lệnh ngoài trong test; không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/runtime/hooks.py` | `HookBus`, `CommandHookRunner`, `PythonHookRunner`, handler `kind: hook` |
| Module | `python/contracts/` | Protocol `ToolCallInterceptor`, kiểu `HookDecision`, schema manifest hook |
| Module | `python/tools/registry.py` | Gọi interceptor trong dispatch (giữa bước Gate và bước xin phê duyệt của Step 031) |
| Test | `python/tests/unit/runtime/test_hooks.py`, `python/tests/integration/runtime/test_hooks_command.py` | Bảng tình huống, hook lệnh ngoài thật |
| Fixture | `python/tests/fixtures/hooks/` | Hook lệnh ngoài và hook Python mẫu (allow, block, treo, crash, output sai) |
| Tài liệu | `docs/architecture/agent-runtime.md` §4.7, `security.md` §4.2 | Thứ tự với Gate, giao thức |

## 7. Acceptance Criteria

- [ ] AC1. Bảng tình huống Gate {`allow`, `ask`, `deny`} × hook {`allow`, `block`, lỗi, timeout} × `required` {`true`, `false`} (24 ca) cho đúng kết quả cuối ở mục 4; không ca nào có Gate `deny` mà kết quả là `allow`; với Gate `deny`, bộ đếm chạy hook = 0.
- [ ] AC2. Hook lệnh ngoài `block` cho `shell.run`: model nhận `permission_denied` có message bắt đầu bằng `hook:<tên hook>`; không có event `approval_requested`; bộ đếm invoke của tool = 0; stdin mà hook nhận (hook ghi ra file) có `args` đã redact, không chứa canary đặt trong tham số; env mà hook ghi thô ra file không có tên lẫn giá trị của token HTTP API giả đặt trong env của Shiro (đăng ký là secret như Step 017), kể cả khi `env_allowlist` của hook liệt kê tên biến đó.
- [ ] AC3. Hook ngủ 30 s với `timeout_s: 2`: bị kill trong 2–4 s, PID không còn chạy; không `required` → tool vẫn chạy; `required` → tool bị chặn.
- [ ] AC4. Hook trả exit code 1, hook in stdout không phải JSON, hook Python ném exception: không `required` → `allow` + event có `error`; `required` → `block`. Không exception nào lọt ra Core (job vẫn chạy tới `finish` trong kịch bản ScriptedProvider).
- [ ] AC5. Kịch bản ScriptedProvider 1 job với 3 tool call: `job_started` 1 lần, `post_tool_call` 3 lần (payload có `result.ok`), `job_finished` 1 lần, `session_end` 1 lần khi đóng session. Hook `required` ở `job_started` bị lỗi → job `failed` reason `hook_failed`, ScriptedProvider nhận 0 request.
- [ ] AC6. Số event `hook_executed` bằng đúng số lần chạy hook trong AC5, mỗi event có `hook`, `point`, `decision`, `duration_ms`.
- [ ] AC7. Hook đặt trong thư mục không thuộc allowlist, hoặc khai trong repo đích (ví dụ `<workspace>/.shiro/hooks/`), không được nạp: bộ đếm chạy hook = 0 sau một kịch bản có tool call; hook qua junction trỏ ra ngoài thư mục được phép bị bỏ với `plugin_failed`, lý do `untrusted_source`.
- [ ] AC8. `python -m pytest python/tests/unit/runtime/test_hooks.py python/tests/integration/runtime/test_hooks_command.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/tools` không import `shiro.runtime`).

## 8. Testing

- **Unit:** bảng 24 ca; thứ tự nhiều hook và dừng ở `block` đầu tiên; `match.tools` glob; redaction và cắt payload; ngữ nghĩa `required` ở từng điểm; không phát lại điểm khi resume.
- **Integration:** hook lệnh ngoài thật (script PowerShell hoặc Python) qua runner: allow, block, treo, crash, output sai, hook tạo process con (bị kill cùng cây khi timeout).
- **Lệnh:** `python -m pytest python/tests/unit/runtime/test_hooks.py python/tests/integration/runtime/test_hooks_command.py -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** cấu hình một hook chặn `git push` qua `shell.run`, chạy một job qua HTTP API, xác nhận model nhận lý do chặn và event log có `hook_executed`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn B, khối P3 |
