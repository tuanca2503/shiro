# Step 032 – Tool group operating_system (P2-10 phần)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-10; OQ-06 (định dạng tạm); ADR-005; ADR-023; ADR-025; [tool-system](../../architecture/tool-system.md) §4.6, §9; [security](../../architecture/security.md) §4.5; ADR-034; ADR-036; ADR-038
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Có tool group `operating_system` gồm `read` (theo dải dòng), `write`, `edit` (định dạng tạm từ T3), `list_dir`, `glob`, `move`, `delete`, đăng ký vào Tool Registry (Step 031). Mọi truy cập file đi qua API workspace của Step 029. Tool không bao giờ trả nội dung file bí mật (ADR-023). Bốn tool `read`, `write`, `edit`, `list_dir` thuộc nhóm tool cơ bản nạp sẵn (ADR-005).

## 2. Description

**Theo ADR-036:** Step 005 (định dạng edit) ở giai đoạn D; `edit` dùng kiểu `old_string` khớp đúng một lần (ADR-034), Step 005 và 061 chốt định dạng sau.

Đây là các tool agent dùng nhiều nhất, nên độ tin cậy khi sửa file quyết định chất lượng của cả hệ thống. Định dạng `edit` là định dạng tạm theo đề xuất của Step 005; định dạng cuối chốt ở [Step 061](STEP_061_edit_format_final.md) (OQ-06). Mô tả dưới đây giả định định dạng search/replace (khớp chính xác và duy nhất), đúng với các ràng buộc bắt buộc. Nếu Step 005 đề xuất định dạng khác, giữ nguyên các bất biến: nguyên tử, giữ CRLF/BOM, lỗi kèm vị trí ứng viên, file không đổi khi lỗi.

Effects và pinned theo [tool-system](../../architecture/tool-system.md) §4.6:

| Tool | Effects | Pinned | Ghi chú |
|---|---|---|---|
| `read` | read | có | Theo dải dòng, đánh số dòng; đọc được artifact theo id |
| `write` | write | có | Tạo mới hoặc ghi đè toàn file văn bản |
| `edit` | write | có | Nhiều thay thế, nguyên tử |
| `list_dir` | read | có | Độ sâu giới hạn |
| `glob` | read | — | Tìm theo mẫu đường dẫn |
| `move` | write | — | Không ghi đè đích |
| `delete` | destructive | — | Gate luôn hỏi (Step 030) |

File bí mật (ADR-023, [security](../../architecture/security.md) §4.5): so khớp bằng `is_secret_path` của Step 017 (có sẵn qua Step 029) với danh sách mẫu cấu hình được (mặc định `.env`, `.env.*` trừ `.env.example`, `*.pem`, `*.key`, `*.pfx`, `id_rsa*`). Cơ chế xử lý trong tool là `[ĐỀ XUẤT]`.

**Trong phạm vi:**
- 7 tool trên, schema JSON của từng tool, đăng ký group.
- Xử lý encoding, xuống dòng, BOM, file nhị phân, file bí mật.

**Ngoài phạm vi:**
- Chính sách đường dẫn và chặn thoát khỏi `workspace_root`: Step 029 (tool chỉ gọi API). Quyết định quyền: Step 030.
- Thử nghiệm và chốt định dạng `edit`: Step 061.
- Tìm nội dung (`grep`): [Step 033](STEP_033_tools_search_git_read.md).

## 3. Tasks

1. Đọc đề xuất định dạng `edit` và danh sách tool pinned của Step 005; đọc API workspace của Step 029 (đọc/ghi bytes nguyên tử, stat, liệt kê, glob, move, delete, mkdir). Ghi tên định dạng `edit` đang dùng vào docstring của `edit.py`.
2. Tạo plugin `python/plugins/tool_group/operating_system/`: `manifest.json` (Step 095), `__init__.py` (object `plugin` là `OperatingSystemGroup` hiện thực `ToolGroup` của `shiro.contracts`), `schemas/<tool>.json` (JSON Schema 2020-12, `additionalProperties: false`), `textfile.py` (encoding, BOM, xuống dòng), `read.py`, `write.py`, `edit.py`, `listing.py` (`list_dir`, `glob`), `files.py` (`move`, `delete`), `secrets.py` (lọc file bí mật). Tạo thư mục mới `python/plugins/tool_group/` thì cập nhật overview §10 trong cùng thay đổi ([ISSUES I-06](../ISSUES.md#i-06)).
3. Khai báo `ToolSpec` theo bảng ở mục 2, `PermissionHints.path_args` cho mọi tham số đường dẫn (`read`, `list_dir`, `glob`: read; `write`, `edit`, `move.src`, `move.dst`, `delete`: write), `pinned_candidate=True` cho 4 tool pinned.
4. `textfile.py`: `decode(data: bytes) -> TextFile{text, encoding, bom, newline}`. Có NUL trong 8 KiB đầu → `BinaryFileError`. BOM UTF-8 → `utf-8-sig`. BOM UTF-16 LE/BE → giải mã và báo `utf-16-le`/`utf-16-be`. Không BOM thì giải mã UTF-8 strict; lỗi → `EncodingError` nêu offset byte lỗi, không đoán code page. `newline` là `crlf`, `lf` hoặc `mixed`. `encode(file, new_text)` làm ngược lại: giữ BOM và kiểu xuống dòng của file gốc.
5. `read{path | artifact, start_line=1, end_line?, max_chars_per_line=2000}` (đúng một trong `path`, `artifact`): trả các dòng dạng `<số dòng>\t<nội dung>`. `artifact` `[ĐỀ XUẤT]` là id artifact của session hiện tại (khớp regex id của Step 019), đọc bằng `ctx.artifacts.read_text(ref, start_line, end_line)`: theo ADR-025 artifact nằm trong `~/.shiro/sessions/<id>/artifacts/`, ngoài `workspace_root`, nên không đọc được bằng `path`; id lạ hoặc của session khác → `execution_failed`. `artifact` không phải tham số đường dẫn, nên không có `PathTarget`. mặc định tối đa 2000 dòng mỗi lần; dòng dài hơn giới hạn bị cắt kèm dấu `…[+N chars]`. `data = {path, total_lines, start_line, end_line, encoding, newline}`. `start_line > total_lines` → `invalid_arguments`. File nhị phân, sai encoding → `execution_failed` kèm thông báo rõ.
6. `write{path, content, create_dirs=false}`: `content` có ký tự NUL → `invalid_arguments`. Ghi đè file nhị phân có sẵn → `execution_failed`. File mới: UTF-8 không BOM, giữ nguyên xuống dòng của `content`. Ghi đè file có sẵn: giữ BOM và kiểu xuống dòng của file cũ. Thư mục cha chưa có và `create_dirs=false` → `execution_failed`. Ghi nguyên tử qua API workspace. File UTF-16 → `execution_failed` "UTF-16 chưa hỗ trợ ghi" `[ĐỀ XUẤT]`. `data = {path, bytes, created}`.
7. `edit{path, edits: [{old, new}]}` (theo định dạng tạm): chuẩn hoá văn bản file và `old`/`new` về `\n`, áp lần lượt từng thay thế trong bộ nhớ; mỗi `old` (khác rỗng) phải khớp chính xác đúng một lần trong văn bản hiện tại. 0 khớp → `execution_failed`, `data.candidates` gồm tối đa 3 vùng gần giống nhất (difflib) có số dòng. Hơn 1 khớp → `execution_failed`, `data.matches` liệt kê số dòng (tối đa 10). Một thay thế lỗi thì không ghi gì (nguyên tử). Thành công: mã hoá lại bằng `encode` (giữ CRLF/BOM), ghi nguyên tử, `data = {path, replacements, first_changed_line}`.
8. `list_dir{path=".", depth=2}`: `depth` tối đa 5; bỏ `.git`, `.venv`, `node_modules`, `.shiro` (danh sách cấu hình được); sắp theo tên không phân biệt hoa thường, thư mục có hậu tố `/`; tối đa 500 mục, vượt thì `truncated` và báo số mục còn lại.
9. `glob{pattern, path="."}`: trả đường dẫn tương đối dạng `/`, sắp theo tên; bỏ các thư mục ở task 8 trừ khi mẫu bắt đầu bằng chính thư mục đó; tối đa 1000 kết quả.
10. `move{src, dst}`: `dst` đã tồn tại → `execution_failed`, không ghi đè (để effects vẫn là `write`). `delete{path, recursive=false}`: thư mục cần `recursive=true`; từ chối xoá chính `workspace_root` và thư mục `.git` (`execution_failed`).
11. File bí mật (`secrets.py`): đường dẫn tương đối khớp `is_secret_path` → `read` và `edit` trả `permission_denied`, `hint` nêu mẫu đã khớp và khoá cấu hình để mở ngoại lệ (theo Step 017/018). `edit` bị chặn vì thông báo ứng viên có thể làm lộ nội dung. `list_dir` và `glob` bỏ file khỏi kết quả, đặt `data.skipped_secret = N` và thêm một dòng "N file bí mật đã bị ẩn". Không đường nào đưa nội dung file bí mật vào `ToolResult`.
12. Viết `description` (tầng 3) bằng tiếng Anh cho từng tool: ràng buộc, giới hạn, ví dụ một lời gọi. Xuất object `plugin` theo `runtime.entry` của manifest; Runtime đăng ký group qua loader (Step 095, 038), plugin không gọi Registry và chỉ import `shiro.contracts`.
13. Test AST `python/tests/unit/tools/operating_system/test_no_direct_io.py`: package không import `os`, `io`, `shutil`, `subprocess`, không gọi `open(`, không dùng `pathlib.Path` (chỉ cho `PurePosixPath`/`PureWindowsPath`).
14. Viết test theo mục 8, gọi qua `ToolRegistry.dispatch` với Gate thật (Step 030) và workspace thật trong thư mục tạm.
15. Theo ADR-034, bật mặc định quy tắc đọc trước khi sửa: `edit` và `write` lên file đã có chỉ chạy khi file đã được `read` trong session và hash nội dung chưa đổi từ lần đọc đó; `write` tạo file mới yêu cầu file chưa tồn tại. Vi phạm → `ToolResult` lỗi `not_read` hoặc `stale_file` kèm gợi ý đọc lại. Tắt được bằng cấu hình người dùng.
16. Theo ADR-038: `edit` so khớp `old` theo ba tầng và dừng ở tầng đầu tiên khớp đúng một chỗ: (1) chính xác; (2) chuẩn hoá dấu nháy cong, gạch dài, khoảng trắng không ngắt về dạng ASCII; (3) bỏ khoảng trắng cuối dòng. Khớp ở tầng 2 hay 3 thì thay đúng vùng gốc trong file và ghi tầng vào `data.match`. Giữ kiểu xuống dòng của từng vùng được sửa. Không khớp thì lỗi không khớp hiện có kèm `hint` gồm tối đa 5 dòng gần nhất có số dòng; file bí mật không có gợi ý.

## 4. Technical Requirements

**Interface** (schema rút gọn; tên trường cuối cùng theo Step 005):

```python
# operating_system.read  (oneOf: path | artifact)
{"path": str, "artifact": str (id artifact), "start_line": int >= 1 = 1, "end_line": int >= 1 | None,
 "max_chars_per_line": int = 2000}
# operating_system.write
{"path": str, "content": str, "create_dirs": bool = False}
# operating_system.edit
{"path": str, "edits": [{"old": str (minLength 1), "new": str}] (minItems 1, maxItems 50)}
# operating_system.list_dir
{"path": str = ".", "depth": int 1..5 = 2}
# operating_system.glob
{"pattern": str, "path": str = "."}
# operating_system.move
{"src": str, "dst": str}
# operating_system.delete
{"path": str, "recursive": bool = False}

def decode(data: bytes) -> TextFile: ...      # TextFile(text, encoding, bom, newline)
def encode(original: TextFile, new_text: str) -> bytes: ...
```

**Hành vi:**
- Mọi đường dẫn đi qua API workspace (Step 029); tool không tự ghép đường dẫn tuyệt đối.
- Kết quả tất định: liệt kê và glob luôn sắp xếp; cùng file cho cùng output.
- Lỗi là `ToolResult` có cấu trúc (`invalid_arguments`, `execution_failed`, `permission_denied`), không ném exception ra Registry.

**Xử lý lỗi:**
- File không tồn tại → `execution_failed` "file not found" kèm gợi ý dùng `list_dir`/`glob`.
- File đổi giữa lúc đọc và lúc ghi của `edit` (hash khác) → `execution_failed`, không ghi.

**Bảo mật:**
- File bí mật không bao giờ trả nội dung; chỉ trả tên mẫu đã khớp và số file bị ẩn.
- Thông báo lỗi chỉ chứa đường dẫn tương đối trong workspace.

**Giới hạn và hiệu năng:**
- `read` file 10 MiB theo dải dòng trong < 500 ms; file lớn hơn giới hạn đọc của Step 029 → `execution_failed` gợi ý đọc theo dải dòng.
- Output của mọi tool tuân `output_limit_chars` của Registry (Step 031).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 029 – Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2)](STEP_029_workspace_path_checkpoint.md): API file của workspace, resolve đường dẫn, ghi nguyên tử.
- [Step 031 – Tool Registry v0 và tool điều khiển cơ bản](STEP_031_tool_registry.md): `ToolSpec`, `ToolGroup`, `ToolContext`, `dispatch`.
- [Step 095 – Plugin loader v0: nạp plugin đi kèm từ manifest](STEP_095_plugin_loader_v0.md): định dạng manifest, nạp plugin `tool-group`.

**Phụ thuộc đã cắt (ADR-036):** Step 005: Step 005 (định dạng edit) ở giai đoạn D; `edit` dùng kiểu `old_string` khớp đúng một lần (ADR-034), Step 005 và 061 chốt định dạng sau.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** đề xuất OQ-06 của Step 005 (định dạng tạm); ADR-005 (nhóm tool cơ bản nạp sẵn); ADR-023 và danh sách mẫu file bí mật (Step 017).

**Công cụ / môi trường:** Windows (fixture có CRLF, BOM, UTF-16, tên file Unicode).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/plugins/tool_group/operating_system/` | `manifest.json`, group, 7 tool, `textfile.py`, `secrets.py` |
| Schema | `python/plugins/tool_group/operating_system/schemas/*.json` | JSON Schema của từng tool |
| Test | `python/tests/unit/tools/operating_system/` | Test từng tool, encoding, file bí mật, AST |
| Fixture | `python/tests/fixtures/files/` | File CRLF+BOM, UTF-16, nhị phân, `.env` canary, `server.pem` |
| Tài liệu | `docs/architecture/overview.md` | Bổ sung `python/plugins/tool_group/` vào §10 |

## 7. Acceptance Criteria

- [ ] AC1. File 5000 dòng: `read(start_line=100, end_line=120)` trả đúng 21 dòng đánh số 100..120 và `data.total_lines == 5000`; `read` không tham số dải dòng trả ≤ 2000 dòng kèm `truncated`. `read(artifact="art_0001", start_line=10, end_line=12)` trả đúng 3 dòng của artifact; id không tồn tại → `execution_failed`; có cả `path` lẫn `artifact` → `invalid_arguments`.
- [ ] AC2. Encoding: file UTF-8 BOM → nội dung không có ký tự BOM, `data.encoding == "utf-8-sig"`; file UTF-16 LE có BOM → `data.encoding == "utf-16-le"`; byte UTF-8 sai → `execution_failed` nêu offset; file PNG → `execution_failed` "binary".
- [ ] AC3. `edit` trên file CRLF + BOM với `old`/`new` dùng `\n`: file kết quả vẫn bắt đầu bằng BOM, mọi xuống dòng là `\r\n`, và chỉ vùng được sửa khác byte so với file gốc (so với file mong đợi trong fixture).
- [ ] AC4. `edit` 0 khớp → `execution_failed` có ≥1 ứng viên kèm số dòng; 2 khớp → liệt kê cả 2 số dòng; 3 thay thế mà thay thế thứ 2 lỗi → không ghi. Trong cả ba ca, `sha256` của file không đổi.
- [ ] AC5. `write` thiếu thư mục cha với `create_dirs=false` → lỗi, với `true` → tạo được; `content` có NUL → `invalid_arguments`; ghi đè file nhị phân → `execution_failed`.
- [ ] AC6. `list_dir(depth=2)` trên fixture không có mục nào dưới `.git`, `.venv`, `node_modules`, `.shiro`; kết quả đã sắp xếp; `move` tới đích đã tồn tại và `delete` thư mục không có `recursive` đều lỗi, cả hai file/thư mục không đổi.
- [ ] AC7. File bí mật: fixture có `.env` (chứa chuỗi canary), `.env.example`, `certs/server.pem`. `read(".env")` và `edit(".env", …)` → `permission_denied` có `hint` nêu khoá cấu hình; `list_dir`/`glob("**/*")` không có `.env`, `server.pem` nhưng có `.env.example`, `data.skipped_secret == 2`. Quét toàn bộ `ToolResult` (content + data) của test: chuỗi canary xuất hiện 0 lần.
- [ ] AC8. Effects và `pinned_candidate` của 7 tool đúng bảng mục 2 (test so với bảng); đường dẫn `..\outside.txt` và `C:\Windows\win.ini` qua `dispatch` với Gate thật → `permission_denied`.
- [ ] AC9. Test AST của task 13 pass.
- [ ] AC10. `python -m pytest python/tests/unit/tools/operating_system -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC11. `edit` file chưa đọc → `not_read`; đọc, sửa file từ bên ngoài, rồi `edit` → `stale_file`; đọc rồi `edit` → thành công; `write` lên file đã tồn tại mà chưa đọc → `not_read` (ADR-034).
- [ ] AC12. File có dấu nháy cong, `old` dùng dấu nháy thẳng → sửa đúng vùng, `data.match == 2`; `old` khớp hai chỗ ở tầng 2 → lỗi khớp nhiều chỗ, file không đổi; file CRLF sửa một đoạn → các dòng còn lại giữ CRLF; không khớp → `hint` có dòng gần nhất kèm số dòng (ADR-038).

## 8. Testing

- **Unit:** từng tool với workspace tạm; bảng ca encoding/xuống dòng/BOM; `edit` (khớp duy nhất, 0 khớp, nhiều khớp, nguyên tử, file đổi giữa chừng); giới hạn dòng/ký tự/mục; file bí mật; lỗi có cấu trúc; AST cấm I/O trực tiếp.
- **Integration / e2e:** kịch bản "tạo file abc.py" và sửa file qua HTTP ở Step 042; đường dẫn tấn công ở Step 043.
- **Lệnh:** `python -m pytest python/tests/unit/tools/operating_system -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** mở file đã `edit` bằng trình soạn thảo trên Windows, xác nhận CRLF và BOM còn nguyên.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 15 và AC11 (đọc trước khi sửa, bật mặc định) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2; Bỏ phụ thuộc Step 005 |
| 2026-11-30 | NOT_STARTED | Theo ADR-037: plugin đi kèm ở `python/plugins/`, thêm phụ thuộc Step 095 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 16 và AC12 (so khớp ba tầng, gợi ý khi không khớp) |
