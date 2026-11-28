# Security & Permission System

> Draft 0.1 · 2026-11-28 · Liên quan: ADR-019
> Yêu cầu có cơ chế bảo mật và phê duyệt hành động nguy hiểm: `[THỐNG NHẤT]`. Cơ chế cụ thể: `[ĐỀ XUẤT]`.

## 1. Purpose

Bảo đảm Shiro:
- Chỉ làm những gì được phép.
- Hỏi trước khi làm hành động nguy hiểm.
- Không làm lộ secrets.
- Chống được nội dung độc hại đến từ repo, output của tool hoặc plugin.

## 2. Scope

- **Trong:** mô hình mối đe doạ, Permission Gate, chế độ tự chủ, phê duyệt, secrets, độ tin cậy của plugin, data policy, sandbox, audit.
- **Ngoài:** bảo mật của code do agent viết ra (thuộc về skill `security-review`).

## 3. Responsibilities

1. Quyết định `allow` / `ask` / `deny` cho từng tool call.
2. Giới hạn phạm vi filesystem, lệnh và mạng.
3. Quản lý và che giấu secrets.
4. Kiểm soát nguồn plugin.
5. Ghi audit.

## 4. Architecture

### 4.1 Mô hình mối đe doạ

| Mối đe doạ | Ví dụ | Biện pháp |
|---|---|---|
| Lệnh phá huỷ | Xoá thư mục, `git push --force`, `DROP TABLE` | Effects `destructive` luôn phải hỏi; denylist theo mẫu lệnh |
| Ghi ra ngoài phạm vi | Sửa file nằm ngoài repo | Kiểm tra đường dẫn sau khi resolve |
| Lộ secrets | Key trong env hoặc log bị đưa vào context | Lọc env theo allowlist, redaction |
| Prompt injection | Chỉ thị ẩn trong README, comment, trang web, mô tả tool | Đóng khung dữ liệu; nội dung không thể mở rộng quyền; hỏi người với effects rủi ro |
| Plugin độc hại | Khai báo sai effects | Allowlist nguồn plugin; conformance test |
| Supply chain | Dependency bị chèn mã độc (LiteLLM 3/2026) | Ít dependency; ghim version và hash |
| Chi phí mất kiểm soát | Vòng lặp vô hạn, bùng nổ số job con | Ngân sách; giới hạn độ sâu và số job |
| Leo thang quyền qua delegate | Job con có quyền rộng hơn cha | Quyền con ⊆ quyền cha |
| Gọi HTTP API trái phép | Process khác trên máy, hoặc trang web trong trình duyệt, gọi vào API cục bộ để gửi request hay tự duyệt | Chỉ bind localhost; bắt buộc token; kiểm tra `Origin` `[ĐỀ XUẤT · OQ-25]` |

### 4.2 Permission Gate

Thứ tự đánh giá; dừng ở bước đầu tiên đưa ra quyết định:

1. Luật `deny`, gồm cả denylist mẫu lệnh → `deny`.
2. Phạm vi của job: ngoài phạm vi → `deny`.
3. Giới hạn cứng của chế độ tự chủ, luật `allow` không ghi đè được:
   - Effects `destructive` → `ask` (chế độ `plan`: `deny`).
   - Chế độ `plan`: `write`, `network`, và `exec` không thuộc danh sách lệnh chỉ đọc → `deny`.
4. Luật `allow`, gồm cả các mẫu người dùng đã "duyệt cho cả phiên" (§4.4) → `allow`.
5. Chính sách theo effects và chế độ tự chủ (bảng §4.3).
6. Mặc định khi chưa bước nào quyết định, ví dụ effects không xác định: `ask`.

Luật `allow` đứng trước bảng chế độ (bước 5) để phê duyệt theo phiên và luật allow trong cấu hình có hiệu lực. Bước 3 đứng trước luật `allow` để không luật nào mở được hành động `destructive` hoặc phá chế độ `plan`.

Gate hoạt động theo kiểu fail-closed: nếu bản thân gate gặp lỗi, kết quả là `deny`.

### 4.3 Chế độ tự chủ `[ĐỀ XUẤT · OQ-11]`

| Chế độ | read | write (trong phạm vi) | exec | network | destructive |
|---|---|---|---|---|---|
| `plan` | allow | deny | ask (chỉ lệnh chỉ đọc) | deny | deny |
| `ask` (mặc định) | allow | ask | ask | ask | ask |
| `auto` | allow | allow | allow (trừ denylist) | ask | ask |

Khi chạy không giám sát, mọi `ask` chuyển thành `blocked` và hệ thống báo cho người.

### 4.4 Phê duyệt qua HTTP API

- Hiển thị cho người duyệt: tool, tham số, lý do cần duyệt, phạm vi ảnh hưởng.
- Các lựa chọn:
  - Duyệt một lần.
  - Duyệt mẫu này cho cả phiên. Mẫu này trở thành một luật `allow` ở bước 4 của §4.2, nên không áp dụng cho hành động `destructive`.
  - Từ chối, kèm lý do được gửi lại cho agent.
- Hết thời gian chờ thì kết quả là `deny`.

### 4.5 Secrets

- Key lấy từ env hoặc keychain; không lưu trong file cấu hình nằm trong repo.
- Process con chỉ nhận các biến môi trường nằm trong allowlist.
- Redaction được áp dụng trước khi ghi event và trước khi đưa nội dung vào context.

### 4.6 Plugin trust `[ĐỀ XUẤT · OQ-15]`

- Chỉ nạp plugin từ thư mục đã cấu hình.
- MCP server phải được khai báo tường minh.
- Ghi lại version; cảnh báo khi plugin thay đổi.

### 4.7 Data policy `[CHƯA QUYẾT · OQ-01]`

Mỗi dự án khai báo provider nào được phép nhận code. Model Registry lọc model theo chính sách này.

### 4.8 Sandbox `[CHƯA QUYẾT · OQ-04]`

Các phương án:
- Chỉ dùng chính sách (MVP).
- Container hoặc WSL2.
- Windows Sandbox.

## 5. Interfaces

- `PermissionGate.check(request) -> Decision`
- `Redactor.redact(text)`
- Event: `approval_requested`, `approval_resolved`, `policy_denied`.

## 6. Dependencies

Tool Registry (effects), Runtime, Execution Engine (resolve đường dẫn), cấu hình.

## 7. Data Flow

Tool call → Tool Registry (phân giải + validate) → Gate → (nếu `ask`) Runtime → HTTP API → client → người → quyết định → thực thi hoặc deny → event audit.

Gate chỉ được gọi từ hai nơi: `ToolRegistry.dispatch` (mọi tool call của model) và Evaluation Engine (lệnh gate).

## 8. Failure Handling

| Tình huống | Kết quả |
|---|---|
| Gate gặp lỗi | `deny` |
| Phê duyệt hết hạn | `deny`, lý do là timeout |

## 9. Security Considerations

Tài liệu này là chính sách tổng. Mỗi tài liệu thành phần có mục bảo mật riêng.

## 10. Implementation Considerations

- Gate được viết dưới dạng hàm thuần để kiểm thử bằng bảng tình huống.
- Phân tích lệnh shell chỉ là heuristic, không thay thế được sandbox. Cần ghi rõ giới hạn này trong tài liệu.
- Thêm `.shiro/sessions/` vào `.gitignore` của repo đích. Không ignore cả `.shiro/`, vì `<repo>/.shiro/` còn chứa cấu hình dự án.

## 11. Open Questions

OQ-01, OQ-04, OQ-11, OQ-15, OQ-19, OQ-22, OQ-25.