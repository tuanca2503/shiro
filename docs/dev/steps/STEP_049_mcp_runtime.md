# Step 049 – Runtime MCP qua stdio (P3-03)

> **Giai đoạn:** E — Nâng cao · **Khối:** P3 — Tool System & Skills · **Phân loại:** Core · **Ánh xạ:** P3-03; ADR-006; OQ-13; [tool-system](../../architecture/tool-system.md) §4.4, §8, §9; [contracts](../../design/contracts.md) §1; [ISSUES I-08](../ISSUES.md#i-08); ADR-036
> **Cổng giai đoạn:** [Step 045 – Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2)](STEP_045_phase2_exit_m2.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Một tool group viết bằng ngôn ngữ bất kỳ được dùng qua MCP: mỗi MCP server là một tool group, khai báo bằng manifest `runtime: mcp`, khởi động lười qua process runner Windows (Job Object), chỉ nhận env trong allowlist của manifest. Server crash hoặc treo không làm hỏng session: group bị đánh dấu `unavailable`, model nhận `ToolResult` có cấu trúc. Khi session kết thúc không còn process nào của server. OQ-13 được đóng bằng ADR (stdio trước).

## 2. Description

[tool-system](../../architecture/tool-system.md) §4.4 (ADR-006): runtime `mcp` ngoài process, một server = một group, khởi động khi dùng lần đầu, transport theo OQ-13. Contracts §1: manifest không liệt kê tool thì server khởi động ở lần `tool_list` đầu; tool không khai báo effects thì effects mặc định là `[exec]`. Client là SDK chính thức hoặc client JSON-RPC tối thiểu theo ADR của Step 046 ([ISSUES I-08](../ISSUES.md#i-08)); interface dưới đây giống nhau cho cả hai.

MCP cần process sống lâu với stdin/stdout là pipe. Process runner của Step 028 có API `spawn(...)` cho việc này: process nằm trong Job Object, đọc output tăng dần, `terminate`, tự kill khi handle bị đóng; Step 054 dùng cùng API cho process nền ([ISSUES I-23](../ISSUES.md#i-23)).

Phân lớp (Step 016): `python/tools/mcp/` thuộc lớp tools, dùng `python/execution/runner.py`, `python/security/env.py`, `python/security/redaction.py` (lớp thấp hơn). `McpGroupActivator` hiện thực Protocol `GroupActivator` của Step 047; loader chọn activator theo `runtime.type`.

**Trong phạm vi:**
- ADR đóng OQ-13; client MCP stdio theo ADR Step 046.
- Vòng đời: spawn lười → `initialize` → `notifications/initialized` → `tools/list` → `tools/call` → đóng.
- Ánh xạ tên, schema, effects, nội dung kết quả sang `ToolSpec`/`ToolResult`.
- Env allowlist, timeout khởi động và từng call, crash, huỷ, dọn process.
- MCP server giả bằng Python cho test.

**Ngoài phạm vi:**
- Transport HTTP, `resources`, `prompts`, `sampling`: cần ADR mới.
- Bộ conformance cho group MCP: [Step 050](STEP_050_plugin_conformance.md). Plugin C# mẫu: [Step 056](STEP_056_external_plugin_sample_guide.md).
- MCP server cụ thể (database, browser): [Step 081](STEP_081_tools_database_mcp.md), [Step 082](STEP_082_tools_browser.md).

## 3. Tasks

1. Viết ADR mới (số kế tiếp trong decisions.md) đóng OQ-13 theo khuyến nghị của Step 046 (khuyến nghị hiện tại: chỉ stdio ở Phase 3; HTTP cần ADR mới). Ghi "Đóng bởi ADR-xxx" vào OQ-13; cập nhật tool-system §4.4 và §6. Manifest có `transport` khác `stdio` → bỏ qua với lý do `unsupported_runtime`.
2. Khởi động server bằng API `spawn(...)` của runner (Step 028), dạng argv không qua shell, stdin là pipe giữ mở để gửi tin nhắn; env (`child_env` với `env_allowlist` của manifest), redaction, event lệnh đã chạy và Job Object do runner áp. Nếu API thiếu lựa chọn cần cho MCP (ví dụ ghi stdin tăng dần), đề xuất bổ sung vào Step 028; không tự spawn process trong `python/tools/mcp/`.
3. Trong `python/tools/mcp/client.py`, hiện thực `McpClient` theo ADR Step 046 (bọc SDK, hoặc client tối thiểu):
   - Khung tin nhắn stdio: mỗi tin nhắn JSON-RPC 2.0 một dòng UTF-8, không có newline bên trong; dòng vượt 4 MiB `[ĐỀ XUẤT]` → lỗi giao thức.
   - `initialize` với `protocolVersion` ghim trong ADR, `clientInfo{name: "shiro", version}`, `capabilities: {}`; server trả version không hỗ trợ → đóng server, `tool_unavailable`.
   - `tools/list` lặp theo `nextCursor`, tối đa 20 trang và 500 tool `[ĐỀ XUẤT]`.
   - `tools/call{name, arguments}` với timeout; hết giờ → gửi `notifications/cancelled{requestId}` và bỏ qua phản hồi đến muộn.
   - Request từ server (ví dụ `sampling/createMessage`, `roots/list`) → trả lỗi JSON-RPC `-32601`; notification `notifications/tools/list_changed` chỉ ghi log (danh sách tool cố định trong session).
   - stderr của server: đọc liên tục, redact, giữ phần cuối 64 KiB và ghi đầy đủ vào artifact log khi group lỗi.
4. Trong `python/tools/mcp/group.py`, hiện thực `McpGroupActivator` (Protocol `GroupActivator` của Step 047) và `McpToolGroup` (Protocol `ToolGroup` của Step 031). Spawn: `command` + `args` từ manifest; placeholder `${plugin_dir}` trong args được thay bằng thư mục plugin `[ĐỀ XUẤT]`; `cwd` là `workspace_root` của session `[ĐỀ XUẤT]`; env = `child_env(...)` của Step 017 với `runtime.env_allowlist` của manifest (luôn loại biến secret của Shiro, gồm key provider và token của HTTP API: token không bao giờ vào env của server, kể cả khi `env_allowlist` liệt kê tên biến chứa nó; tên khớp mẫu cấm phải nằm trong `pass_through` như Step 017 quy định).
5. Khởi động lười: manifest có liệt kê tool → đăng ký metadata lúc quét (Step 047), spawn ở lần `tool_call` đầu. Manifest không liệt kê tool → group xuất hiện trong `tool_groups` với `summary` của manifest; spawn ở lần `tool_list`/`tool_describe`/`tool_call` đầu tới group; tool đọc được gắn vào registry bằng `registry.attach_listed_tools(group, specs)`, chỉ cho phép với group đánh dấu `lazy_listing` (không đổi L0). Mỗi group spawn tối đa một lần mỗi session (`asyncio.Lock`).
6. Ánh xạ trong `python/tools/mcp/mapping.py`:
   - Tên: chữ thường, `-` và `.` thành `_`; phải khớp `^[a-z0-9_]+$`; hai tool trùng tên sau chuẩn hoá → bỏ cả hai + cảnh báo. Giữ bảng tên Shiro → tên server.
   - Manifest có liệt kê tool: chỉ các tool đó được dùng; tool server có mà manifest không có → bỏ qua; tool manifest có mà server không có → `tool_unavailable` cho riêng tool đó.
   - Schema: ưu tiên `input_schema_ref` của manifest; nếu không có thì dùng `inputSchema` của server sau khi `check_schema` pass (không pass → bỏ tool + cảnh báo).
   - Effects: theo manifest; không khai báo → `[exec]`. Annotation của server (`readOnlyHint`, `destructiveHint`) là dữ liệu không tin cậy: không bao giờ hạ effects; `destructiveHint: true` thêm `destructive` `[ĐỀ XUẤT]`.
   - Mô tả từ server: bỏ ký tự điều khiển, cắt ở 4.000 ký tự, `summary` = dòng đầu cắt 120 ký tự; gắn `source: "mcp:<group>"`.
   - Kết quả: khối `text` nối thành `content`; `structuredContent` vào `data` (trong giới hạn); khối nhị phân (ảnh, audio) vào artifact kèm dòng mô tả; `isError: true` hoặc lỗi JSON-RPC → `ToolResult(ok=False, error.code="execution_failed")`; vượt `output_limit_chars` → artifact + `truncated`.
7. Crash và lỗi giao thức: process thoát, pipe gãy, hoặc 3 dòng JSON lỗi liên tiếp → group `unavailable` tới hết session; mọi call đang chờ và call sau trả `tool_unavailable`; không tự khởi động lại `[ĐỀ XUẤT]`; event `plugin_failed` kèm phần cuối stderr đã redact.
8. Timeout: khởi động (spawn + `initialize` + `tools/list` đầu) mặc định 20 s; mỗi call theo `timeout_s` của tool hoặc mặc định cấu hình. Timeout khởi động → `unavailable`; timeout call → `ToolResult` `timeout`, server vẫn dùng tiếp được.
9. Đóng: Runtime gọi `McpManager.close_all()` khi session kết thúc (sửa wiring trong `python/runtime/session.py`): đóng stdin, chờ 2 s, rồi `terminate` của handle `spawn` (kill cả cây qua Job Object). Shiro crash thì handle Job Object bị đóng và Windows kill cả cây.
10. Viết `python/tests/fixtures/mcp_server_fake.py` (chỉ stdlib) với các chế độ: số tool, phân trang, `crash_after`, `hang_on`, `spawn_child`, `bad_json`, `stderr_spam`, `injection` (mô tả chứa chỉ thị độc hại), `server_request` (gửi `sampling/createMessage`), `dump_env` (ghi tên và giá trị env nhận được vào file log). Server ghi log thứ tự method nhận được vào file do test chỉ định; file này được test đọc thô, không qua Redactor.
11. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
class McpClient(Protocol):
    async def initialize(self, *, timeout_s: float) -> ServerInfo: ...
    async def list_tools(self, *, timeout_s: float) -> list[McpToolInfo]: ...
    async def call_tool(self, name: str, arguments: Mapping[str, Any], *,
                        timeout_s: float) -> McpCallResult: ...
    async def close(self, *, grace_s: float = 2.0) -> None: ...

class McpGroupActivator:                   # hiện thực GroupActivator (Step 047)
    async def activate(self, group: str) -> ToolGroup: ...   # ToolGroup: Protocol của Step 031

class McpManager:                          # một instance mỗi session
    async def close_all(self) -> None: ...
```

**Hành vi:**
- Không có process nào được tạo khi quét manifest hoặc khi dựng tool surface.
- Các call tới cùng server dùng id JSON-RPC tăng dần; phản hồi được ghép theo id.
- Mọi call đi qua `ToolRegistry.dispatch` (validate → Gate → invoke) như tool Python; Gate nhận effects đã ánh xạ ở Task 6.

**Xử lý lỗi:**
- `tool_unavailable`: không spawn được, khởi động quá giờ, version giao thức không hỗ trợ, server crash. `timeout`: call quá giờ. `execution_failed`: `isError` hoặc lỗi JSON-RPC. `internal_error`: lỗi bất ngờ trong client, bắt tại ranh giới group.
- Không lỗi nào của server làm hỏng session hay ném exception ra Core.

**Bảo mật:**
- Env chỉ gồm tập cơ bản của `child_env` và `env_allowlist` của manifest; key provider và token của HTTP API không bao giờ có trong env của server, kể cả khi `env_allowlist` liệt kê tên biến đó (token được đăng ký là secret theo Step 017).
- Mô tả, schema, annotation và kết quả từ server là dữ liệu không tin cậy: chỉ vào L5 qua tool result (được Context Manager đóng khung), không vào L0–L2.
- Server MCP đọc ghi file trực tiếp, không qua workspace API: kiểm tra đường dẫn và quy tắc bỏ qua file bí mật (`is_secret_path`, ADR-023) không áp được bên trong server; luật Gate hỏi lại khi lệnh nhắc tới tên file bí mật (I-22) cũng chỉ áp cho lệnh do Shiro chạy. Vì vậy effects mặc định `[exec]`, chỉ nạp server từ nguồn tin cậy (OQ-15), và output của server luôn qua Redactor. Server là process cục bộ nên gọi được HTTP API của Shiro, nhưng mọi endpoint bắt buộc token và token không có trong env của server, nên server không tự duyệt được hành động đang chờ ([ISSUES I-21](../ISSUES.md#i-21)); rủi ro còn lại (process cùng user đọc file hoặc bộ nhớ của Shiro) theo security §4.1.
- stderr và nội dung kết quả được redact trước khi vào log, event, artifact.

**Giới hạn và hiệu năng** (cấu hình được) `[ĐỀ XUẤT]`:
- Dòng tin nhắn ≤4 MiB; ≤500 tool mỗi server; stderr giữ 64 KiB trong bộ nhớ.
- Tối đa 8 MCP server sống đồng thời mỗi session; vượt → `tool_unavailable` với hint.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 017 – Secrets, redaction và logging có cấu trúc](STEP_017_secrets_redaction_logging.md): `child_env` lọc env theo allowlist, `Redactor`.
- [Step 028 – Process runner trên Windows (P2-09 phần 1)](STEP_028_process_runner_windows.md): API `spawn(...)` cho process sống lâu (Job Object, đọc output tăng dần, `terminate`, tự kill khi đóng handle), encoding, artifact cho output.
- [Step 047 – Plugin loader và validate manifest (P3-01)](STEP_047_plugin_loader.md): quét và validate manifest `runtime: mcp`, `GroupActivator`, registry theo session.

**Cổng giai đoạn:** [Step 045 – Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2)](STEP_045_phase2_exit_m2.md).

**Quyết định cần có:** ADR chọn client MCP (Step 046, đã có qua Step 047); ADR đóng OQ-13 (viết ở Task 1); ADR OQ-15 cho nguồn plugin.

**Công cụ / môi trường:** Windows; Python (`sys.executable`) chạy server giả; nếu ADR chọn SDK thì thêm gói vào `python/requirements.txt` với version, hash và dòng lý do (ADR-019).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/tools/mcp/client.py`, `group.py`, `mapping.py` | Client stdio, activator, ánh xạ tên/schema/effects/kết quả |
| Fixture | `python/tests/fixtures/mcp_server_fake.py` | MCP server giả, chỉ stdlib |
| Test | `python/tests/unit/tools/mcp/`, `python/tests/integration/tools/test_mcp.py` | Unit (ánh xạ, khung tin nhắn) và integration (process thật) |
| ADR | `docs/design/decisions.md`, `docs/open-questions.md` | ADR đóng OQ-13 |
| Tài liệu | `docs/architecture/tool-system.md` §4.4, §6 | Transport, client đã chọn |

## 7. Acceptance Criteria

- [ ] AC1. Session có manifest MCP liệt kê tool: sau khi session bắt đầu, bộ đếm lời gọi `spawn` của runner = 0; sau `tool_call` đầu tiên = 1, và log của server giả ghi đúng thứ tự `initialize`, `notifications/initialized`, `tools/list`, `tools/call`.
- [ ] AC2. Manifest không liệt kê tool: `tool_groups` có group với summary của manifest mà không spawn; `tool_list` đầu tiên spawn server, đọc đủ 3 trang `nextCursor` và trả tên đã chuẩn hoá (`my-tool.v2` → `my_tool_v2`); bytes tool definitions L0 trước và sau không đổi.
- [ ] AC3. Tool không khai báo effects có `effects == ["exec"]`; annotation `readOnlyHint: true` không làm đổi; spy trên Gate nhận `["exec"]`.
- [ ] AC4. Đặt trong env của Shiro một biến canary và token HTTP API giả (đăng ký là secret như Step 017), với `env_allowlist: [SAMPLE_DSN, <tên biến chứa token>]`: env mà server giả ghi thô ra file log (không qua Redactor) có `SAMPLE_DSN`, không có tên lẫn giá trị của token, không có biến canary và không có biến ngoài tập cơ bản của `child_env` + allowlist.
- [ ] AC5. Server thoát giữa một call: call đó và 3 call sau trả `tool_unavailable`; bộ đếm spawn vẫn là 1; có đúng 1 event `plugin_failed`, phần stderr trong event không chứa canary.
- [ ] AC6. Tool treo với `timeout_s: 2`: `ToolResult.error.code == "timeout"` trong 2–4 s; log server giả có `notifications/cancelled`; call tiếp theo tới tool khác của server thành công.
- [ ] AC7. Sau khi session kết thúc, PID của server giả và PID process con nó tạo (chế độ `spawn_child`) đều không còn chạy, kiểm bằng `OpenProcess` + `GetExitCodeProcess` như AC1 của Step 028 (không dùng `os.kill(pid, 0)`: trên Windows lệnh này kết thúc process).
- [ ] AC8. Chế độ `injection`: chuỗi chỉ thị trong mô tả chỉ xuất hiện trong content của tool result `tool_list`/`tool_describe`; không xuất hiện trong bytes L0–L2 của bất kỳ request nào ScriptedProvider ghi lại; mô tả dài 10.000 ký tự bị cắt còn ≤4.000.
- [ ] AC9. Chế độ `server_request`: client trả lỗi `-32601`, session tiếp tục, call kế tiếp thành công. Manifest `transport: http` bị bỏ qua với lý do `unsupported_runtime`.
- [ ] AC10. decisions.md có ADR đóng OQ-13; open-questions.md ghi "Đóng bởi ADR-xxx".
- [ ] AC11. `python -m pytest python/tests/unit/tools/mcp python/tests/integration/tools/test_mcp.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** khung tin nhắn (dòng quá dài, JSON lỗi, ghép id); `initialize` sai version; phân trang; chuẩn hoá tên và trùng tên; chọn schema; effects mặc định và annotation; ánh xạ nội dung (text, structured, ảnh → artifact, `isError`); placeholder `${plugin_dir}`.
- **Integration (process thật):** mọi chế độ của server giả ở Task 10; dọn process khi session kết thúc và khi đóng handle Job Object đột ngột; nhiều call đồng thời tới một server.
- **Lệnh:** `python -m pytest python/tests/unit/tools/mcp python/tests/integration/tools/test_mcp.py -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** cấu hình một MCP server có thật đã ghim version, gửi một yêu cầu để agent gọi một tool của server đó, xác nhận event và log không chứa secret.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P3 |
