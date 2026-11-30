# Security & Permission System

> Draft 0.1 · 2026-11-28 · Liên quan: ADR-019, ADR-022, ADR-023
> Yêu cầu có cơ chế bảo mật và phê duyệt hành động nguy hiểm: `[THỐNG NHẤT]`. Cơ chế cụ thể: `[ĐỀ XUẤT]`.

## 1. Purpose

Bảo đảm Shiro:
- Chỉ làm những gì được phép.
- Hỏi trước khi làm hành động nguy hiểm.
- Không làm lộ secrets.
- Chống được nội dung độc hại đến từ repo, output của tool hoặc plugin.

## 2. Scope

- **Trong:** mô hình mối đe doạ, Permission Gate, chế độ tự chủ, phê duyệt, secrets, độ tin cậy của plugin, chọn provider, sandbox, audit.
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
| Lộ secrets | Key trong env hoặc log bị đưa vào context; file `.env` hay khoá riêng bị đọc rồi gửi lên provider | Lọc env theo allowlist, redaction; mặc định bỏ qua file bí mật (ADR-023) |
| Prompt injection | Chỉ thị ẩn trong README, comment, trang web, mô tả tool | Đóng khung dữ liệu; nội dung không thể mở rộng quyền; hỏi người với effects rủi ro |
| Plugin độc hại | Khai báo sai effects | Allowlist nguồn plugin; conformance test |
| Supply chain | Dependency bị chèn mã độc (LiteLLM 3/2026) | Ít dependency; ghim version và hash |
| Chi phí mất kiểm soát | Vòng lặp vô hạn, bùng nổ số job con | Ngân sách; giới hạn độ sâu và số job |
| Leo thang quyền qua delegate | Job con có quyền rộng hơn cha | Quyền con ⊆ quyền cha |
| Repo tự cấu hình agent | Repo đích chứa file cấu hình để đổi provider, nới quyền, thêm thư mục plugin hay bỏ mẫu file bí mật | Không đọc cấu hình từ repo đích; `AGENTS.md` chỉ là dữ liệu, lệnh lấy từ đó vẫn qua Gate (ADR-025) |
| Gọi HTTP API trái phép từ trình duyệt | Trang web gọi vào API cục bộ (CSRF, DNS rebinding) để gửi request hay tự duyệt | Chỉ bind `127.0.0.1`; bắt buộc token; bắt buộc kiểm tra `Origin`/`Host` `[THỐNG NHẤT · ADR-024]` |
| Gọi HTTP API từ process cục bộ | Tiến trình khác trên cùng máy, kể cả lệnh do chính agent chạy (`shell.run`, script test, MCP server), gọi endpoint phê duyệt để tự duyệt hành động đang chờ | Bắt buộc token cho mọi endpoint. Process do agent chạy không được đọc được token: không truyền qua env của process con (allowlist), không ghi vào workspace; nếu lưu ra file thì file nằm ngoài workspace và khớp mẫu file bí mật (§4.5). Rủi ro còn lại: process cùng user cố ý đọc file hoặc bộ nhớ của server — giảm thêm bằng sandbox (§4.8) `[THỐNG NHẤT · ADR-024]` |

### 4.2 Permission Gate

Thứ tự đánh giá; dừng ở bước đầu tiên đưa ra quyết định:

1. Luật `deny`, gồm cả denylist mẫu lệnh → `deny`.
2. Phạm vi của job: ngoài phạm vi → `deny`.
3. Giới hạn cứng của chế độ tự chủ, luật `allow` không ghi đè được:
   - Effects `destructive` → `ask` (chế độ `plan`: `deny`).
   - Chế độ `plan`: `write`, `network`, và `exec` không thuộc danh sách lệnh chỉ đọc → `deny`.
   - Lệnh `exec` có tham số nhắc tới tên file khớp mẫu bí mật (§4.5) → `ask` `[THỐNG NHẤT · ADR-023]`.
4. Luật `allow`, gồm cả các mẫu người dùng đã "duyệt cho cả phiên" (§4.4) → `allow`.
5. Chính sách theo effects và chế độ tự chủ (bảng §4.3).
6. Mặc định khi chưa bước nào quyết định, ví dụ effects không xác định: `ask`.

Luật `allow` đứng trước bảng chế độ (bước 5) để phê duyệt theo phiên và luật allow trong cấu hình có hiệu lực. Bước 3 đứng trước luật `allow` để không luật nào mở được hành động `destructive`, phá chế độ `plan`, hay tự cho phép lệnh đọc file bí mật.

Gate hoạt động theo kiểu fail-closed: nếu bản thân gate gặp lỗi, kết quả là `deny`.

### 4.3 Chế độ tự chủ `[THỐNG NHẤT · ADR-028]`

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
- Yêu cầu phê duyệt tới client qua SSE; quyết định gửi bằng `POST` riêng `[THỐNG NHẤT · ADR-024]`.

### 4.5 Secrets

- Key lấy từ biến môi trường (`env:NAME`) hoặc từ `~/.shiro/secrets.json` (`secret:NAME`); file cấu hình chỉ chứa tham chiếu, không chứa giá trị (ADR-023, ADR-032). Giao diện đặt key qua HTTP API; không API nào trả key về. Chỉ user hiện tại đọc, ghi được `secrets.json`; cách đặt quyền nằm trong `shiro.platforms`. Không dùng kho bí mật chỉ có trên một hệ điều hành (ADR-032).
- Process con chỉ nhận các biến môi trường nằm trong allowlist.
- Redaction được áp dụng trước khi ghi event và trước khi đưa nội dung vào context.
- Mặc định bỏ qua file bí mật `[THỐNG NHẤT · ADR-023]`: tool đọc, liệt kê và tìm kiếm không trả nội dung của file khớp danh sách mẫu bí mật. Danh sách mẫu (ví dụ `.env`, `.env.*` trừ `.env.example`, `*.pem`, `*.key`, `*.pfx`, `id_rsa*`) và cách mở ngoại lệ: `[ĐỀ XUẤT]`. Danh sách luôn có `~/.shiro/secrets.json` và file token của HTTP API (ADR-024, ADR-032).
- Lệnh shell vẫn có thể đọc file bí mật, nên Gate hỏi lại khi lệnh nhắc tới tên file bí mật (§4.2 bước 3), và output của mọi tool, kể cả `shell.run`, luôn đi qua Redactor trước khi vào context, event hoặc artifact `[THỐNG NHẤT · ADR-023]`. Đây là heuristic, không phải bảo đảm tuyệt đối.

### 4.6 Plugin trust `[ĐỀ XUẤT · OQ-15]`

- Chỉ nạp plugin từ thư mục đã cấu hình.
- MCP server phải được khai báo tường minh.
- Ghi lại version; cảnh báo khi plugin thay đổi.

### 4.7 Chọn provider `[THỐNG NHẤT · ADR-023]`

- Agent chạy cục bộ. Người dùng cấu hình danh sách provider và chọn provider; đó là cách kiểm soát việc gửi code ra ngoài. Model local chỉ là một provider.
- Không có `data_policy`; Model Registry không lọc model theo chính sách dữ liệu.
- Shiro luôn hiển thị provider và model đang dùng.

### 4.8 Sandbox `[THỐNG NHẤT · ADR-026]`

- Giai đoạn đầu: xin phép trước khi chạy lệnh + Job Object (giới hạn tài nguyên, kill cả cây process). Đây không phải cô lập thật.
- Khi public: nâng lên restricted token hoặc tài khoản riêng.
- Các phương án khác đã cân nhắc: container hoặc WSL2, Windows Sandbox.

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
- Shiro không đọc cấu hình từ repo đích và không ghi state vào đó (ADR-025), nên repo đích không cần thêm gì vào `.gitignore`. Chỉ có ref checkpoint và metadata worktree nằm trong `.git` của repo.
- Cấu hình `http.bind` khác địa chỉ loopback bị từ chối ngay lúc nạp; mọi route HTTP, kể cả route thêm sau, mặc định yêu cầu token `[THỐNG NHẤT · ADR-024, ADR-034]`.
- Gate tách lệnh shell thành lệnh con (PowerShell 5.1 và Git Bash) và áp luật cho từng lệnh con; lệnh không phân tích được thì `ask` và không tạo được luật "luôn cho phép" cho lệnh đó `[THỐNG NHẤT · ADR-038]`.
- Yêu cầu phê duyệt cho tool có effect `write` kèm diff đã redact. Người dùng từ chối một yêu cầu thì các lời gọi chưa chạy trong cùng lượt không chạy (`sibling_denied`) `[THỐNG NHẤT · ADR-038]`.

## 11. Open Questions

OQ-15, OQ-19, OQ-22. (Đã đóng: OQ-01 bằng ADR-023, OQ-25 bằng ADR-024, OQ-04 bằng ADR-026, OQ-11 bằng ADR-028.)