# Tool System

> Draft 0.1 · 2026-11-28 · Liên quan: ADR-004, ADR-005, ADR-006, ADR-037

## 1. Purpose

Cho phép dùng số lượng lớn tool, mỗi nhóm tool là một plugin độc lập, trong khi vẫn giữ lượng token tối thiểu và giao diện đơn giản cho model.

## 2. Scope

- **Trong:** hợp đồng plugin, registry, giao thức khám phá, validate tham số, dispatch, kết quả có cấu trúc, danh mục tool.
- **Ngoài:** chạy process, quyết định quyền, skill.

## 3. Responsibilities

1. Chỉ nạp manifest, không nạp code.
2. Cung cấp giao thức khám phá cho model.
3. Validate tham số theo JSON Schema.
4. Kích hoạt plugin khi cần và dispatch lời gọi.
5. Chuẩn hoá kết quả và lỗi.
6. Công bố effects của từng tool cho Permission Gate.
7. Gọi Permission Gate sau khi validate, trước khi thực thi. Đây là điểm gọi Gate duy nhất cho mọi tool call của model, cả tool pinned lẫn `tool_call`, vì chỉ Registry biết effects của tool thật nằm bên trong `tool_call`.

## 4. Architecture

### 4.1 Yêu cầu đã thống nhất `[THỐNG NHẤT · ADR-004]`

- Mỗi tool group là một plugin, phát triển độc lập, không phải sửa lõi.
- Lõi không chứa code của tool nào, kể cả tool điều khiển ở §4.6. Tool group đi kèm Shiro nằm ở `python/plugins/tool_group/<group>/` và được nạp như plugin của người dùng `[THỐNG NHẤT · ADR-037]`.
- Lõi chỉ nạp metadata.
- Khám phá theo tầng:
  1. Danh sách nhóm + mô tả ngắn.
  2. Danh sách tool trong nhóm (`name`, mô tả ngắn).
  3. Mô tả đầy đủ và tham số của tool đã chọn.
  4. Gọi tool.
- Hỗ trợ tool riêng của tổ chức.

### 4.2 Giao thức khám phá — phương án A `[THỐNG NHẤT · ADR-005]`

Danh sách tool gửi tới provider **cố định trong suốt phiên**:

| Tool | Vai trò |
|---|---|
| `tool_groups()` | Tầng 1. Nhóm có ≤3 tool trả kèm luôn danh sách tool |
| `tool_list(group)` | Tầng 2 |
| `tool_describe(tool)` | Tầng 3: mô tả, `input_schema`, effects, ví dụ |
| `tool_search(query, limit)` | Đường tắt: tìm theo tên và mô tả (BM25) |
| `tool_call(tool, arguments)` | Gọi tool đã khám phá |
| Nhóm tool cơ bản nạp sẵn (pinned) | Đọc/ghi/sửa file, chạy lệnh, tìm kiếm; có schema đầy đủ, gọi native |

Meta-tool thuộc plugin đi kèm `tool-group:discovery`, đọc catalog tool qua `ToolContext` (ADR-037). Với `tool_call`, lõi phân giải tool thật, validate và gọi Permission Gate với effects của tool thật.

Lý do:
1. Thay đổi danh sách tool giữa phiên làm mất toàn bộ prompt cache.
2. Đi ba lượt khám phá cho các tool dùng thường xuyên là lãng phí.

Đánh đổi: `tool_call` nhận `arguments` là object chung, nên provider không ép được schema; lõi tự validate và trả lỗi chi tiết. Adapter có thể ánh xạ giao thức này sang cơ chế native của provider khi có.

Theo dõi (ADR-005): nếu model local hay lỗi ở bước khám phá, cho phép nạp thêm tool trực tiếp theo từng provider. Danh sách nạp thêm khai báo trong cấu hình provider (`pinned_extra`, contracts §7), nên vẫn cố định trong suốt phiên `[ĐỀ XUẤT về cơ chế]`.

Phương án B (chèn schema vào danh sách tools mỗi khi khám phá): chính xác tham số hơn nhưng mất cache mỗi lần thêm. Không khuyến nghị làm mặc định.

Ví dụ "tạo cho tôi file abc.py":
- `operating_system.write` là tool pinned → gọi trực tiếp, 1 lượt.
- Nếu là tool không pinned → `tool_groups` → `tool_list` → `tool_describe` → `tool_call`.

### 4.3 Đặt tên tool

- Tên đầy đủ có dạng `group.tool`, ví dụ `operating_system.write`. Mọi tool đều theo dạng này, kể cả tool điều khiển (`agent.finish`) `[THỐNG NHẤT · ADR-037]`.
- Tool khai được `alias` trong manifest: tên ngắn gửi cho model, ví dụ `finish` cho `agent.finish`, `tool_call` cho `discovery.tool_call`. Alias trùng là lỗi khi nạp `[THỐNG NHẤT · ADR-037]`. Alias cho tool pinned khác vẫn là `[ĐỀ XUẤT]`.

### 4.4 Runtime plugin `[ĐỀ XUẤT · ADR-006]`

| Runtime | Dùng cho | Đặc điểm |
|---|---|---|
| `python` (trong process) | Tool group đi kèm, tool cần hiệu năng | Import khi dùng lần đầu; lỗi được bắt tại ranh giới plugin |
| `mcp` (ngoài process) | Tool viết bằng ngôn ngữ bất kỳ (C#, Node…), hệ thống ngoài | Một MCP server = một tool group; khởi động khi dùng lần đầu; transport theo OQ-13 |

Không tạo thêm giao thức plugin thứ ba.

### 4.5 Kết quả tool

Mọi tool trả về `ToolResult` (`contracts.md` §3). Lỗi là dữ liệu dành cho model, không phải exception lan ra Core.

### 4.6 Danh mục tool dự kiến

**Tool điều khiển** (trước gọi là tool kernel): là tool của plugin đi kèm, không nằm trong lõi; dùng dịch vụ của lõi qua `ToolContext` và khai dịch vụ cần dùng trong `controls` của manifest `[THỐNG NHẤT · ADR-037]`. Model thấy tên alias ở cột đầu.

| Tool (alias) | Group | Mục đích | Ưu tiên |
|---|---|---|---|
| Các meta-tool ở §4.2 | `discovery` | Khám phá và gọi tool | Core |
| `finish(summary)` | `agent` | Kết thúc job, kích hoạt verification | Core |
| `ask_user(question)` | `agent` | Hỏi người | Core |
| `update_task`, `get_progress` | `planning` | Theo dõi tiến độ | Core |
| `skill_list`, `skill_load` | `skills` | Nạp skill | Important |
| `delegate`, `await_jobs` | `jobs` | Giao việc và chờ kết quả | Advanced (Phase 6) |

**Tool group plugin:**

| Group | Tool tiêu biểu | Effects | Pinned | Ưu tiên |
|---|---|---|---|---|
| `operating_system` | `read` (theo dải dòng), `write`, `edit`, `list_dir`, `glob`, `move`, `delete` | read / write / destructive | `read`, `write`, `edit`, `list_dir` | Core |
| `search` | `grep`, `find_files` | read | `grep` | Core |
| `shell` | `run`, `start_background`, `read_output`, `stop` | exec | `run` | Core |
| `git` | `status`, `diff`, `log`, `show`, `blame`, `commit` | read / write | — | Core |
| `build_test` | `detect_commands`, `run_tests` (kết quả có cấu trúc), `run_build`, `run_lint` | exec | — | Important |
| `code_intel` | `repo_map`, `symbols`, `references`, `definition` | read | — | Important (OQ-07) |
| `package` | Cài hoặc khôi phục dependency | exec / network | — | Important |
| MCP do người dùng cấu hình | Tuỳ server | Khai báo trong cấu hình | — | Important |
| `web` | `fetch` tài liệu | network | — | Advanced |
| `browser` | Kiểm thử UI | exec / network | — | Advanced |
| `database` | Truy vấn Oracle/PostgreSQL, mặc định chỉ đọc | read / write | — | Advanced (ứng viên MCP) |

Tool `shell` có `profile`: mặc định `powershell.exe` 5.1 có sẵn trên Windows, Git Bash tuỳ chọn; mô tả tool nêu rõ shell đang dùng, kể cả việc PowerShell 5.1 không có `&&`/`||` `[THỐNG NHẤT · ADR-026]`.

Thao tác worktree và merge **không** phải là tool cho model; chúng do Execution Engine thực hiện theo lệnh của runtime.

## 5. Interfaces

- **`ToolRegistry`:** `groups()`, `list(group)`, `describe(tool)`, `search(q)`, `dispatch(tool, args, ctx)`, `effects(tool)`.
- **Plugin Python** cung cấp `describe()` và `invoke(tool, args, ctx)`. Plugin chỉ được truy cập hệ thống qua `ctx` (Execution Engine), không tự gọi subprocess. `[ĐỀ XUẤT]`
- **Dịch vụ cho tool điều khiển** trong `ctx`: hỏi người, catalog tool, job con, skill, kế hoạch. Interface nằm trong `shiro.contracts`; `ctx` chỉ có dịch vụ mà loader đã cấp theo `controls` của manifest (ADR-037).
- Schema manifest và meta-tool: `contracts.md`.

## 6. Dependencies

Plugin loader, Execution Engine, Permission Gate, MCP Python SDK chính thức.

## 7. Data Flow

Manifest → Registry → model khám phá → `tool_call` → validate → Permission Gate → kích hoạt plugin (lần đầu) → invoke → Execution Engine → ToolResult → Context Manager.

## 8. Failure Handling

| Tình huống | `error.code` | Xử lý |
|---|---|---|
| Tool không tồn tại | `unknown_tool` | Gợi ý tên gần nhất hoặc dùng `tool_search` |
| Tham số sai | `invalid_arguments` | Trả về đường dẫn trường lỗi + schema rút gọn |
| Plugin không khởi động được | `tool_unavailable` | Đánh dấu group không dùng được trong phiên |
| Timeout | `timeout` | Kèm output một phần |
| Plugin crash | `internal_error` | Bắt tại ranh giới, ghi event |

## 9. Security Considerations

- Effects do manifest khai báo, nhưng lõi mới là bên áp chính sách. Khai báo sai effects bị coi là lỗi nghiêm trọng (kiểm tra bằng conformance test).
- Mô tả tool được đưa thẳng vào context. Vì vậy chỉ nạp plugin từ nguồn tin cậy (OQ-15).
- Biến môi trường truyền cho MCP server phải được lọc qua allowlist.
- Tool đọc, liệt kê và tìm kiếm mặc định bỏ qua file bí mật (ADR-023, `security.md` §4.5).

## 10. Implementation Considerations

- Mô tả ngắn chính là bộ định tuyến. Mỗi plugin cần kèm bộ kiểm thử chọn tool (`testing/strategy.md` §5).
- Giới hạn độ dài: `summary` ≤ 120 ký tự.
- Nhóm tool cơ bản đã chốt theo chức năng (ADR-005). Tool cụ thể trong nhóm được rà lại theo số liệu sử dụng thực tế sau Phase 2.
- Nguyên tắc pipeline: hook và bước kiểm tra không sửa được tham số của lời gọi; bước đứng sau một lần từ chối không mở lại được; `timeout_s` của tool không gửi cho model; nhiều lời gọi chỉ chạy song song khi mọi tool liên quan khai `concurrency_safe`, kết quả trả theo thứ tự model gọi `[THỐNG NHẤT · ADR-034]`.
- Đọc trước khi sửa, bật mặc định: sửa hay ghi đè file đã có chỉ được khi file đã được đọc trong session và chưa đổi từ lần đọc đó; tạo file mới yêu cầu file chưa tồn tại `[THỐNG NHẤT · ADR-034]`.
- `edit` so khớp ba tầng (chính xác; chuẩn hoá dấu nháy, gạch, khoảng trắng kiểu chữ; bỏ khoảng trắng cuối dòng), chỉ áp khi khớp đúng một chỗ, giữ kiểu xuống dòng của từng vùng; không khớp thì gợi ý các dòng gần nhất, trừ file bí mật `[THỐNG NHẤT · ADR-038]`.
- `shell.run` hết timeout mà lệnh còn chạy thì chuyển thành process nền và job được báo khi lệnh xong (từ Step 054; trước đó vẫn dừng lệnh) `[THỐNG NHẤT · ADR-038]`.
- Giai đoạn hiện tại chỉ có tool group Python chạy trong process; runtime MCP làm ở giai đoạn E `[THỐNG NHẤT · ADR-035, ADR-036]`. Tool group chỉ import `shiro.contracts`, nên phát triển và test được độc lập với lõi.

## 11. Open Questions

OQ-06 (định dạng `edit`), OQ-07, OQ-13, OQ-15. (Đã đóng: OQ-02 bằng ADR-005, OQ-04 bằng ADR-026.)