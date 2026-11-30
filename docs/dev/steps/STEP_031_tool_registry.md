# Step 031 – Tool Registry v0 và tool điều khiển cơ bản

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-10 (phần); ADR-004; ADR-005; [tool-system](../../architecture/tool-system.md) §3–§5, §8; [contracts](../../design/contracts.md) §1, §3; [security](../../architecture/security.md) §7; [ISSUES I-25](../ISSUES.md#i-25), [I-27](../ISSUES.md#i-27); ADR-034; ADR-036; ADR-037
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Có `ToolRegistry` chạy trong process: mô tả tool bằng `ToolSpec`, nhận tool group từ plugin đã nạp (Step 095), validate tham số theo JSON Schema, dispatch qua Permission Gate (điểm gọi Gate duy nhất cho tool call của model), trả `ToolResult` chuẩn, phát event `tool_called`/`tool_result`. Hai tool điều khiển `finish`, `ask_user` nằm trong plugin đi kèm `tool-group:agent`, không nằm trong lõi (ADR-037). Step 032–034 viết các tool group cơ bản dưới dạng plugin; Agent Core (Step 037) chỉ gọi `dispatch`.

## 2. Description

**Theo ADR-036:** Step 030 (Gate đầy đủ) ở giai đoạn C; dispatch gọi guard tối thiểu của Step 092 qua cùng interface, Step 030 thay phần hiện thực.

Theo [tool-system](../../architecture/tool-system.md) §3 mục 7 và [security](../../architecture/security.md) §7, Registry là nơi duy nhất gọi `PermissionGate.check` cho tool call của model, vì chỉ Registry biết effects của tool thật. Agent Core không gọi Gate. Plugin chỉ truy cập hệ thống qua `ctx` (§5), không tự gọi subprocess hay filesystem.

**Theo ADR-037:** lõi không chứa code của tool nào. Registry là cơ chế; tool group đến từ plugin mà loader v0 (Step 095) đã nạp, Runtime gọi `register_group` với object của plugin và `controls` đã cấp. Test của Step này dùng group giả. Step 047 thêm nạp lười và plugin ngoài; Step 048 thêm meta-tool khám phá (`tool_groups`, `tool_list`, `tool_describe`, `tool_search`, `tool_call`) trong plugin `discovery`. Vì vậy L0 ở P2 chỉ gồm tool trong `tools.pinned` của AgentSpec, trong đó có `agent.finish` và `agent.ask_user`. Để model gọi được mọi tool builtin, AgentSpec mặc định ở P2 pin toàn bộ tool của Step 032–034 ([I-27](../ISSUES.md#i-27), Step 041); Registry không cần cơ chế riêng cho việc này. Step 048 thu danh sách pin mặc định về nhóm tool cơ bản của ADR-005 + `pinned_extra`.

Pipeline của `dispatch` (thứ tự bắt buộc):

| # | Bước | Kết quả lỗi (`error.code`) |
|---|---|---|
| 1 | Phân giải tên chuẩn `group.tool` hoặc alias | `unknown_tool` + gợi ý tên gần nhất |
| 2 | Validate `args` theo `input_schema` | `invalid_arguments` + `field` (JSON pointer) + schema rút gọn |
| 3 | Dựng `PermissionRequest` (effects, đường dẫn đã resolve, lệnh, shell) | — |
| 4 | `PermissionGate.check` đúng một lần | `deny` → `permission_denied` |
| 5 | `ask` → `ctx.request_approval` | từ chối → `permission_denied` (kèm lý do); hết hạn → `approval_timeout` |
| 6 | Event `tool_called` (ghi bền trước khi chạy) | — |
| 7 | `invoke` có timeout | `timeout`; exception của tool → `internal_error` |
| 8 | Chuẩn hoá `ToolResult`; output vượt giới hạn → artifact | `truncated: true` |
| 9 | Event `tool_result` | — |

**Trong phạm vi:**
- `ToolSpec`, Protocol `ToolGroup`, `ToolRegistry`, `ToolContext`.
- Xuất tool definitions cho L0 theo thứ tự tất định.
- `alias` trong `ToolSpec`; trường `control` của `ToolResult` và kiểm `controls` của group.
- Plugin đi kèm `python/plugins/tool_group/agent/`: `agent.finish`, `agent.ask_user` (alias `finish`, `ask_user`).

**Ngoài phạm vi:**
- Tool group cụ thể: [Step 032](STEP_032_tools_operating_system.md), [033](STEP_033_tools_search_git_read.md), [034](STEP_034_tools_shell_run.md).
- Tìm, validate manifest và nạp plugin: [Step 095](STEP_095_plugin_loader_v0.md); nạp lười và plugin ngoài: [Step 047](STEP_047_plugin_loader.md). Meta-tool và `tool_search`: [Step 048](STEP_048_tool_discovery.md). MCP: Step 049. Conformance: Step 050. Hook `pre_tool_call`: Step 051.
- Logic của Gate: [Step 030](STEP_030_permission_gate.md). Hỏi người và chế độ không giám sát: [Step 038](STEP_038_agent_runtime_v0.md).
- Tool điều khiển khác (`update_task`, `skill_load`, `delegate`…): Step 058, 052, 072.

## 3. Tasks

1. Trong `python/tools/spec.py`, định nghĩa `ToolSpec` (interface ở mục 4). Kiểm khi tạo: `name` khớp `^[a-z0-9_]+\.[a-z0-9_]+$` cho mọi tool, không có ngoại lệ; `alias` (tuỳ chọn) khớp `^[a-z0-9_]+$`; `summary` ≤ 120 ký tự; `effects` khác rỗng và ⊆ `{read, write, exec, network, destructive}`; `timeout_s > 0`; `output_limit_chars > 0`; `input_schema` là JSON Schema 2020-12 hợp lệ với `type: object` (validator của Step 016). Vi phạm → `ToolRegistrationError` nêu tên tool và trường sai. Thuộc tính `parallel_safe` trả `effects ⊆ {read}`.
2. Thêm `PermissionHints` `[ĐỀ XUẤT]` vào `ToolSpec` để Registry dựng `PermissionRequest`: `path_args` (tên tham số → `read`/`write`), `command_arg` (tham số chứa lệnh, với tool `exec`), `shell_arg` (tham số chọn shell profile). Nếu contracts v1 (Step 010) có trường tương đương thì dùng tên của contracts.
3. Định nghĩa Protocol `ToolGroup`: `name`, `summary`, `specs()`, `async invoke(tool, args, ctx) -> ToolResult`.
4. Trong `python/tools/registry.py`, hiện thực `ToolRegistry`: `register_group`, `groups()`, `list(group)`, `describe(tool)`, `effects(tool)`, `tool_definitions(...)`, `dispatch(...)`. `register_group(group, *, controls=frozenset())` nhận `controls` mà loader đã cấp (Step 095) và từ chối: tên group trùng hoặc sai mẫu, tool không có tiền tố `<group>.`, tên trùng, alias trùng alias khác hoặc trùng tên chuẩn của tool khác. Kết quả liệt kê sắp theo tên. Mỗi session một instance; không có registry toàn cục.
5. Tên tool ([I-25](../ISSUES.md#i-25)): Registry chỉ làm việc với tên chuẩn `group.tool`. Tool có `alias` thì `tool_definitions` gửi alias cho model, và `dispatch` đổi alias về tên chuẩn ở bước 1 (tool-system §4.3, ADR-037). Một số provider không nhận `.` trong tên function; việc mã hoá khi gửi native và giải mã tên trong tool call trả về do adapter làm bằng `ToolNameCodec` của Step 020, nên tên tới `dispatch` luôn là tên chuẩn. Registry không có quy tắc mã hoá riêng; kiểm tên L0 sau khi mã hoá nằm ở Step 036.
6. `tool_definitions(pinned, extra=(), *, events=None) -> ToolDefinitions{definitions, dropped_extra}`: `definitions` là `list[ToolDefinition]` (kiểu canonical của Step 020): tool trong `pinned` + `extra` sắp theo tên đầy đủ, bỏ tên trùng; tool có alias mang tên alias. `description` là mô tả đầy đủ (tầng 3) vì tool pinned được gọi native. Schema serialize tất định (Step 016). Xử lý tên không tồn tại:
   - Tên trong `pinned` (`tools.pinned` của AgentSpec: ở P2 là toàn bộ tool builtin — I-27; từ Step 048 là nhóm tool cơ bản của ADR-005) → `ToolRegistrationError`: lỗi hệ thống, session không được tạo.
   - Tên trong `extra` (`pinned_extra` của provider, contracts §7, theo dõi của ADR-005) không khớp tool nào → bỏ tên đó, thêm vào `dropped_extra`, phát một event cảnh báo qua `events` và session vẫn chạy, cùng nguyên tắc "plugin lỗi bị bỏ qua kèm cảnh báo" ([agent-runtime](../../architecture/agent-runtime.md) §4.4). `[ĐỀ XUẤT]` event là `plugin_failed{tool, reason: "unknown_pinned_extra", provider}` để không thêm loại event; nếu contracts v1 có loại event cảnh báo riêng thì dùng loại đó.
   - Danh sách kết quả cố định trong phiên (Runtime gọi một lần khi dựng session).
7. `dispatch` bước 1: tìm theo tên chuẩn. Không thấy → `ToolResult` lỗi `unknown_tool`, `hint` liệt kê tối đa 3 tên gần nhất (`difflib.get_close_matches`, `cutoff=0.6`).
8. Bước 2: validate bằng validator của Step 016. Nhiều lỗi thì lấy lỗi đầu tiên theo thứ tự đường dẫn (tất định). `field` là JSON pointer tới trường lỗi; với lỗi `required` là con trỏ tới trường bị thiếu (ví dụ `/path`). `message` ≤ 300 ký tự. `hint` là schema rút gọn `{"required": [...], "properties": {tên: kiểu}}` ≤ 1000 ký tự.
9. Bước 3: với mỗi tham số trong `path_args`, gọi API resolve của workspace (Step 029). Kết quả trong workspace → `PathTarget(rel, access, True)`; resolve báo vi phạm chính sách → `PathTarget(<chuỗi gốc đã chuẩn hoá>, access, False)` để Gate từ chối ở bước 2. Điền `command`, `shell` từ `command_arg`/`shell_arg`, `mode` và `job_scope` từ `ctx.job`.
10. Bước 4: `decision = ctx.gate(request, ctx.policy, ctx.session_rules())`. `ctx.gate` mặc định là `shiro.security.gate.check`, inject được để test đếm số lần gọi. Bọc lời gọi: exception → coi như `deny` (`error:fail_closed`). `deny` → phát `policy_denied{call_id, tool, rule_id, reason}` và trả `permission_denied`.
11. Bước 5: `ask` → `outcome = await ctx.request_approval(ApprovalRequest(call_id, tool, args, effects, decision))`. `approved` → chạy tiếp; `denied` → `permission_denied`, `message` chứa lý do người dùng; `timeout` → `approval_timeout`; `blocked` (không giám sát) → `permission_denied` với `data={"blocked": true, "reason": "needs_human"}` `[ĐỀ XUẤT]` để Core dừng job `blocked`.
12. Bước 6–7: phát `tool_called{call_id, tool, args, effects, decision: {decision, rule_id}}` và chờ ghi xong, rồi `await asyncio.wait_for(group.invoke(...), spec.timeout_s)`. Hết giờ → `timeout`. Exception khác → `internal_error`; `message` chỉ gồm tên lớp exception và thông báo ngắn đã redact; traceback ghi vào logger (Step 017). `asyncio.CancelledError` không bị bắt: để Runtime huỷ job (Step 038).
13. Bước 8: `ok=False` mà `error.code` không thuộc danh sách chuẩn của contracts §3 → đổi thành `internal_error`. Chạy `ctx.redactor.redact_obj` (Step 017, có sẵn qua Step 019) trên `content`, `data` và `error` của mọi `ToolResult`, kể cả `shell.run`: đây là điểm redaction chung cho output của mọi tool ([security](../../architecture/security.md) §4.5, ADR-023), trước khi output vào artifact, event hay context. `content` dài hơn `output_limit_chars` → lưu toàn bộ vào artifact (`ctx.artifacts.put(..., kind="tool_output", source=tool)`), giữ phần đầu và phần cuối kèm dòng đánh dấu có id artifact, đặt `truncated=True`, thêm ref vào `artifacts`. Nếu Step 028 đã có hàm tạo excerpt thì dùng lại.
14. Bước 9: phát `tool_result{call_id, tool, ok, error, truncated, artifacts, duration_s, content}`. `content` lớn hơn giới hạn payload của Step 019 thì lưu artifact và payload chỉ giữ `content_ref`. Mỗi lần `dispatch` có đúng một `tool_result`; `tool_called` chỉ có khi tool thật sự được chạy (Step 039 dựa vào điều này để nhận biết tool call dở).
15. Tạo plugin đi kèm `python/plugins/tool_group/agent/` (`manifest.json` theo Step 095, `controls: ["finish", "ask_user"]`; chỉ import `shiro.contracts`). `agent.finish{summary}` (alias `finish`; `summary` bắt buộc, ≤ 4000 ký tự) trả `ok=True`, `control={"finish": {"summary": ...}}`; Core nhận tín hiệu qua trường `control`, không theo tên tool, rồi chạy verify (Step 037). Registry chỉ giữ `control` của group được cấp control đó; group khác trả `control` thì `ToolResult` thành `internal_error`. `agent.ask_user{question}` (alias `ask_user`; ≤ 2000 ký tự) gọi `await ctx.ask_user(question)`; trả lời → `ok=True`, `content` là câu trả lời đã đóng khung nguồn "user"; từ chối/hết hạn/không giám sát → ánh xạ như bước 11. Cả hai khai báo effects `[read]` (không tác động hệ thống) `[ĐỀ XUẤT]`, nên vẫn đi qua Gate đúng một lần và được `allow` ở mọi chế độ.
16. Trong `python/tools/context.py`, định nghĩa `ToolContext` (frozen dataclass) với các trường ở mục 4; dịch vụ cho tool điều khiển (`ask_user`) là `None` khi group không được cấp control tương ứng.
19. Kiểu mà plugin dùng (`ToolSpec`, `PermissionHints`, Protocol `ToolGroup`, `ToolContext`, `ToolResult`) đặt ở `python/contracts/tools.py` và xuất qua `shiro.contracts`; `python/tools/spec.py` và `python/tools/context.py` chỉ import lại từ đó. Lý do: plugin chỉ được import `shiro.contracts` (ADR-035, ADR-037).
17. Viết test theo mục 8.
18. Theo ADR-034, áp nguyên tắc cho pipeline dispatch: hook và bước kiểm tra trước khi chạy không sửa được tham số (chỉ cho phép, từ chối, hỏi hoặc huỷ); bước đứng sau một lần từ chối không mở lại được; `timeout_s` của tool không đưa vào tool definition gửi model; nhiều lời gọi trong cùng một lượt chỉ chạy song song khi mọi tool liên quan khai `concurrency_safe: true`, kết quả trả theo thứ tự model gọi.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class PermissionHints:                     # [ĐỀ XUẤT]
    path_args: Mapping[str, Literal["read", "write"]] = field(default_factory=dict)
    command_arg: str | None = None
    shell_arg: str | None = None

@dataclass(frozen=True)
class ToolSpec:
    name: str                              # "group.tool"
    summary: str                           # ≤120 ký tự, tầng 2
    description: str                       # tầng 3
    input_schema: Mapping[str, Any]        # JSON Schema 2020-12
    effects: frozenset[Effect]
    pinned_candidate: bool = False
    alias: str | None = None               # tên gửi model, ADR-037
    timeout_s: float = 30.0
    output_limit_chars: int = 20_000
    hints: PermissionHints = PermissionHints()
    @property
    def parallel_safe(self) -> bool: ...   # effects ⊆ {read}

class ToolGroup(Protocol):
    name: str
    summary: str
    def specs(self) -> Sequence[ToolSpec]: ...
    async def invoke(self, tool: str, args: Mapping[str, Any], ctx: ToolContext) -> ToolResult: ...

class ToolRegistry:
    def register_group(self, group: ToolGroup, *, controls: frozenset[str] = frozenset()) -> None: ...
    def groups(self) -> list[GroupInfo]: ...                 # name, summary, tool_count
    def list(self, group: str) -> list[ToolSummary]: ...
    def describe(self, tool: str) -> ToolDescription: ...    # name, description, input_schema, effects
    def effects(self, tool: str) -> frozenset[Effect]: ...
    def tool_definitions(self, pinned: Sequence[str], extra: Sequence[str] = (), *,
                         events: EventSink | None = None) -> ToolDefinitions: ...  # definitions, dropped_extra
    async def dispatch(self, tool: str, args: Mapping[str, Any], ctx: ToolContext,
                       *, call_id: str) -> ToolResult: ...

@dataclass(frozen=True)
class ToolContext:
    job: JobInfo                           # id, mode, scope
    workspace: Workspace                   # API file + resolve (Step 029)
    runner: ProcessRunner                  # Step 028
    artifacts: ArtifactStore               # Step 019
    events: EventSink                      # Step 019
    request_approval: Callable[[ApprovalRequest], Awaitable[ApprovalOutcome]]
    ask_user: Callable[[str], Awaitable[AskOutcome]] | None   # chỉ khi group có control `ask_user`
    policy: PermissionPolicy               # Step 030
    session_rules: Callable[[], Sequence[SessionRule]]
    gate: Callable[[PermissionRequest, PermissionPolicy, Sequence[SessionRule]], Decision]
    redactor: Redactor                     # Step 017
    logger: logging.Logger
```

**Hành vi:**
- Bất biến: `invoke` chỉ xảy ra sau đúng một lần gọi Gate trả `allow`, hoặc `ask` kèm `approved`. Đường `unknown_tool` và `invalid_arguments` không gọi Gate và không `invoke`.
- `dispatch` không bao giờ ném exception ra Core, trừ `asyncio.CancelledError`.
- `groups()`, `list()`, `tool_definitions()` tất định: cùng tập group cho cùng kết quả, không phụ thuộc thứ tự đăng ký.
- Mọi `ToolResult` rời `dispatch` đã qua Redactor (task 13).

**Xử lý lỗi:**
- Lỗi đăng ký (`ToolRegistrationError`) xảy ra lúc dựng session, không phải lúc model gọi tool.
- Khi xuất L0: tool thiếu trong `tools.pinned` của AgentSpec (gồm nhóm tool cơ bản) là lỗi hệ thống (`ToolRegistrationError`, session không tạo được); tên trong `pinned_extra` của provider không khớp tool nào bị bỏ kèm event cảnh báo, session vẫn chạy (task 6).
- Group khởi tạo lỗi → đánh dấu group không dùng được trong phiên; mọi tool của group trả `tool_unavailable` (tool-system §8).

**Bảo mật:**
- Event và log nhận `args` đã redact: EventStore của Step 019 luôn chạy Redactor; Registry không tự ghi `args` thô vào logger.
- `message` gửi model không chứa traceback hay đường dẫn ngoài workspace.
- Mô tả tool đi thẳng vào context. Ở giai đoạn A mọi tool là plugin đi kèm trong `python/plugins/` (ADR-037); nguồn tin cậy của plugin ngoài theo OQ-15 (Step 046, 047).
- Tín hiệu `control` chỉ có hiệu lực với group được cấp control đó; plugin không tự cấp quyền cho mình.

**Giới hạn và hiệu năng:**
- Overhead của `dispatch` (không tính `invoke`) p95 < 5 ms với 50 tool.
- `output_limit_chars` mặc định 20 000 (ví dụ của contracts §1), cấu hình theo tool.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 016 – Contracts as code và quy tắc phân lớp package](STEP_016_contracts_as_code.md): `ToolResult`, `ArtifactRef`, `PermissionRequest`, `Decision`, Protocol `EventSink`/`ArtifactStore`, validator JSON Schema, serialize tất định, test phân lớp.
- [Step 019 – Session store: event log, artifact store và replay (P2-02)](STEP_019_session_store.md): `EventStore` (phát `tool_called`, `tool_result`, `policy_denied`), `ArtifactStore` cho output lớn, giới hạn payload.
- [Step 029 – Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2)](STEP_029_workspace_path_checkpoint.md): API workspace và resolve đường dẫn để dựng `PathTarget`.
- [Step 092 – Guard tối thiểu cho giai đoạn A](STEP_092_guard_minimal.md): interface quyết định quyền mà dispatch gọi, cùng bản tối thiểu; Gate đầy đủ (Step 030) thay phần hiện thực ở giai đoạn C.
- [Step 095 – Plugin loader v0: nạp plugin đi kèm từ manifest](STEP_095_plugin_loader_v0.md): định dạng manifest, `controls`, nạp plugin `agent`.

**Phụ thuộc đã cắt (ADR-036):** Step 030: Step 030 (Gate đầy đủ) ở giai đoạn C; dispatch gọi guard tối thiểu của Step 092 qua cùng interface, Step 030 thay phần hiện thực.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-004, ADR-005 (Accepted: meta-tool cố định + nhóm tool cơ bản nạp sẵn); contracts v1 mục ToolResult, manifest, Permission request (Step 010); thư viện JSON Schema (Step 016, [ISSUES I-18](../ISSUES.md#i-18)).

**Công cụ / môi trường:** Không có yêu cầu riêng (test dùng workspace tạm và group giả).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Contract | `python/contracts/tools.py` | `ToolSpec`, `PermissionHints`, `ToolGroup`, `ToolContext`, `ApprovalRequest`, `ApprovalOutcome`, `AskOutcome` |
| Module | `python/tools/spec.py` | Kiểm `ToolSpec` khi đăng ký, `ToolRegistrationError` |
| Module | `python/tools/registry.py` | `ToolRegistry`, `tool_definitions`, pipeline `dispatch`, alias, kiểm `control` |
| Module | `python/tools/context.py` | Dựng `ToolContext` theo `controls` đã cấp |
| Plugin | `python/plugins/tool_group/agent/` | `manifest.json`, `agent.finish`, `agent.ask_user` |
| Test | `python/tests/unit/tools/`, `python/tests/unit/plugins/test_agent.py` | `test_spec.py`, `test_registry.py`, `test_dispatch.py`; plugin `agent` |

## 7. Acceptance Criteria

- [ ] AC1. `test_dispatch.py` dùng Gate giả có đếm lời gọi, chạy 10 đường: allow, ask→approved, ask→denied, ask→timeout, ask→blocked, deny, unknown, invalid, tool ném exception, tool quá giờ. `invoke` chạy khi và chỉ khi Gate được gọi đúng 1 lần và ra `allow` hoặc `approved`; unknown/invalid có 0 lần gọi Gate và 0 lần `invoke`.
- [ ] AC2. Gọi `operating_system.wrte` (group giả có `operating_system.write`) → `unknown_tool`, `hint` chứa `operating_system.write`.
- [ ] AC3. Thiếu tham số bắt buộc `path` → `invalid_arguments`, `field == "/path"`; sai kiểu ở `edits[0].old` → `field == "/edits/0/old"`; `hint` chứa danh sách `required`.
- [ ] AC4. Tool ném `ValueError` → `ToolResult` `internal_error`, `dispatch` không ném; event `tool_result` tương ứng có trong log. Tool ngủ 2 giây với `timeout_s=0.2` → `timeout` trong ≤ 1 giây.
- [ ] AC5. Output 50 000 ký tự, giới hạn 20 000 → `content` ≤ 20 000 ký tự + dòng đánh dấu, `truncated=True`; đọc lại artifact được đúng 50 000 ký tự.
- [ ] AC6. Thứ tự event: call được phép có `tool_called` rồi `tool_result` cùng `call_id`; call bị từ chối có `policy_denied` + `tool_result`, không có `tool_called`; mỗi `dispatch` có đúng một `tool_result`.
- [ ] AC7. Hai registry đăng ký cùng các group theo thứ tự khác nhau cho `tool_definitions` serialize giống hệt từng byte; mọi tên trong kết quả là tên chuẩn khớp regex của task 1 hoặc alias đã khai; với `pinned` có `agent.finish`, `agent.ask_user`, kết quả có `finish` và `ask_user`.
- [ ] AC8. Lỗi đăng ký: tên trùng, `summary` 121 ký tự, effects rỗng hoặc lạ, schema không hợp lệ, alias trùng, tool không có tiền tố group → `ToolRegistrationError` nêu tên tool.
- [ ] AC9. `tool_definitions(pinned=[...6 tool cơ bản...], extra=["operating_system.glob", "nope.tool"], events=sink)`: kết quả có `operating_system.glob`, không có `nope.tool`, `dropped_extra == ("nope.tool",)`, `sink` nhận đúng 1 event cảnh báo nêu `nope.tool`; thay một tên trong `pinned` bằng `operating_system.missing` → `ToolRegistrationError`.
- [ ] AC10. Tool giả trả `content` và `data` chứa secret đã đăng ký với Redactor → `ToolResult` trả về từ `dispatch` và event `tool_result` không chứa secret (so chuỗi).
- [ ] AC11. `python -m pytest python/tests/unit/tools -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/tools` không import `shiro.core`, `shiro.runtime`, `shiro.interfaces`); test phân lớp của Step 095 pass (plugin `agent` chỉ import `shiro.contracts`; không có file nào `python/tools/kernel.py`).
- [ ] AC13. Group giả không được cấp control `finish` trả `control.finish` → `ToolResult` thành `internal_error` và Core không kết thúc job; `finish` gọi bằng alias và bằng tên chuẩn `agent.finish` cho cùng kết quả.
- [ ] AC12. Test: hook cố sửa tham số → lỗi; một bước cho phép sau bước từ chối không làm lời gọi chạy; tool definition gửi model không chứa `timeout_s`; hai lời gọi tool `concurrency_safe` chạy chồng thời gian, có một tool không khai cờ thì chạy tuần tự; thứ tự kết quả đúng thứ tự model (ADR-034).

## 8. Testing

- **Unit:** validate `ToolSpec`; đăng ký và liệt kê; tên chuẩn và alias; `tool_definitions` tất định; từng bước của `dispatch` với Gate giả, approval giả (approved/denied/timeout/blocked) và group giả (ok, exception, ngủ quá giờ, output lớn); event qua `EventSink` giả và qua `EventStore` thật trong thư mục tạm; `finish` và `ask_user`; overhead `dispatch`.
- **Integration / e2e:** đường đi thật với tool group ở Step 032–034 và Step 042.
- **Lệnh:** `python -m pytest python/tests/unit/tools -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** in `tool_definitions` của agent giả, xác nhận thứ tự và tên.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 18 và AC12 (nguyên tắc pipeline, concurrency_safe) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2; Bỏ phụ thuộc Step 030; Thêm phụ thuộc Step 092 |
| 2026-11-30 | NOT_STARTED | Theo ADR-037: `finish`, `ask_user` chuyển vào plugin `agent`; thêm alias, `control`, task 19, AC13; thêm phụ thuộc Step 095 |
