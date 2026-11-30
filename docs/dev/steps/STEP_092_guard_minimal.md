# Step 092 – Guard tối thiểu cho giai đoạn A

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** ADR-036, ADR-035; [security](../../architecture/security.md) §4.2, §4.5; ADR-023, ADR-028
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Có interface quyết định quyền mà Tool Registry gọi trước mỗi lời gọi tool, cùng một bản hiện thực tối thiểu đủ an toàn để chạy agent thật ở giai đoạn A: chỉ đọc, ghi trong workspace; hỏi người trước khi ghi file hay chạy lệnh; tool không đọc được file bí mật; không có truy cập mạng. Permission Gate đầy đủ (Step 030, giai đoạn C) thay phần hiện thực mà không đổi nơi gọi.

## 2. Description

ADR-036 cho phép xây lõi trước rồi thêm quyền đầy đủ sau, nhưng agent ở giai đoạn A đã chạy lệnh do model sinh trên máy của người dùng. Chỉ cần một README độc trong repo là đủ để prompt injection, nên an toàn tối thiểu phải có từ đầu.

Guard là phần của lõi (ADR-035): không tắt được và không thay bằng plugin. Plugin chỉ được thêm luật `deny`, không được nới.

**Trong phạm vi:**
- Interface `PermissionDecider` (trong `shiro.contracts`): nhận yêu cầu (tool, effects, đường dẫn đích, lệnh) và trả `allow`, `ask` hoặc `deny` kèm lý do.
- Bản hiện thực `MinimalGuard` với luật ở mục 4.
- Luật `deny` do plugin thêm vào.

**Ngoài phạm vi:**
- Chế độ `plan`/`ask`/`auto`, luật allow theo phiên, phân loại `destructive`, hỏi lại khi lệnh nhắc tới file bí mật: [Step 030](STEP_030_permission_gate.md) (giai đoạn C).
- Luồng phê duyệt qua HTTP: [Step 038](STEP_038_agent_runtime_v0.md), [Step 040](STEP_040_http_api_v0.md).

## 3. Tasks

1. Định nghĩa trong `python/contracts/` (Step 016) Protocol `PermissionDecider` với `decide(request) -> Decision` và dataclass `PermissionRequest{tool, effects, paths, command, job_id}`, `Decision{outcome: allow|ask|deny, reason, rule_id}`. Interface phải đủ cho Step 030 dùng lại.
2. Viết `python/security/guard.py`, lớp `MinimalGuard(workspace, secret_matcher, extra_deny)` theo bảng luật ở mục 4. Đường dẫn được chuẩn hoá bằng chính sách đường dẫn của Step 029 trước khi so.
3. Cho plugin thêm luật `deny` (ví dụ chặn một lệnh) qua `extra_deny`; một luật `deny` khớp thì thắng mọi luật khác.
4. Ghi event `permission_decided` cho mỗi quyết định (không chứa secret); lỗi trong guard → `deny` với lý do `guard_error`.
5. Viết test theo mục 8.

## 4. Technical Requirements

**Luật (theo thứ tự xét):**

| Điều kiện | Quyết định |
|---|---|
| Khớp luật `deny` do plugin thêm | `deny` |
| Đường dẫn đích nằm ngoài workspace, kể cả qua symlink hay junction | `deny` |
| Tool đọc file bí mật (`is_secret_path` của Step 017) | `deny` |
| Effects có `network` | `deny` |
| Effects chỉ có `read` trong workspace | `allow` |
| Effects có `write` hoặc `exec` | `ask` |
| Còn lại | `ask` |

**Hành vi:**
- `ask` trong session không giám sát trở thành `blocked` (ADR-028).
- Guard là hàm thuần, không gọi I/O ngoài đọc thông tin đường dẫn; quyết định giống nhau cho cùng đầu vào.

**Bảo mật:**
- Fail-closed: mọi lỗi → `deny`.
- Event và log không chứa nội dung lệnh có secret; lệnh đi qua Redactor (Step 017).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 016 – Contracts as code và quy tắc phân lớp package](STEP_016_contracts_as_code.md): nơi đặt interface `PermissionDecider`.
- [Step 017 – Secrets, redaction và logging có cấu trúc](STEP_017_secrets_redaction_logging.md): `is_secret_path`, Redactor.
- [Step 018 – Cấu hình nhiều lớp (P2-03)](STEP_018_layered_config.md): khoá cấu hình cho luật `deny` thêm.
- [Step 029 – Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2)](STEP_029_workspace_path_checkpoint.md): chuẩn hoá và kiểm đường dẫn trong workspace.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-023 (bỏ qua file bí mật), ADR-028 (`ask` thành `blocked` khi không giám sát), ADR-035 (Gate thuộc lõi, plugin chỉ thêm luật chặt hơn), ADR-036.

**Công cụ / môi trường:** Windows; không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/contracts/permissions.py` | `PermissionDecider`, `PermissionRequest`, `Decision` |
| Module | `python/security/guard.py` | `MinimalGuard` |
| Test | `python/tests/unit/security/test_guard.py` | Bảng luật, đường dẫn độc hại, fail-closed |

## 7. Acceptance Criteria

- [ ] AC1. Bảng test với ít nhất 20 trường hợp cho đúng quyết định ở mục 4: đọc trong workspace → `allow`; ghi hay chạy lệnh → `ask`; đường dẫn `..\x`, `C:\Windows\x`, UNC, junction ra ngoài → `deny`; đọc `.env` → `deny`; effects `network` → `deny`.
- [ ] AC2. Một luật `deny` do plugin thêm thắng một yêu cầu vốn là `allow`; không có cách nào để plugin biến `deny` thành `allow`.
- [ ] AC3. Guard ném lỗi (giả lập) → `deny` với lý do `guard_error`; session không giám sát nhận `ask` → `blocked`.
- [ ] AC4. `python -m pytest python/tests/unit/security/test_guard.py -q` pass; `ruff check .` và `ruff format --check .` sạch.

## 8. Testing

- **Unit:** bảng luật; đường dẫn độc hại; luật `deny` của plugin; fail-closed.
- **Lệnh:** `python -m pytest python/tests/unit/security/test_guard.py -q`.
- **Kiểm tra thủ công:** chạy một session thật, cho model đề nghị ghi file và chạy lệnh, xác nhận cả hai đều chờ phê duyệt.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-30 | NOT_STARTED | Tạo Step theo ADR-036 |
