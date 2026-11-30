# Step 003 – Thiết kế HTTP API v0 và chọn stack HTTP

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P1 — Research & Architecture · **Phân loại:** Core · **Ánh xạ:** ADR-024 (đóng OQ-25), ADR-022, ADR-028 (OQ-11), ADR-019; ADR-023, ADR-025, ADR-029; [agent-runtime](../../architecture/agent-runtime.md) §5; [security](../../architecture/security.md) §4.1, §4.4, §4.5; [ISSUES I-09](../ISSUES.md#i-09), [I-10](../ISSUES.md#i-10), [I-21](../ISSUES.md#i-21); ADR-034; ADR-036; ADR-038
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Có đặc tả `docs/design/http-api.md` theo đúng ADR-024, đủ để [Step 040](STEP_040_http_api_v0.md) hiện thực mà không phải đoán: mọi thao tác của Runtime API có endpoint, request/response mẫu và mã lỗi; mọi endpoint bắt buộc token và kiểm tra `Origin`/`Host`; event được stream bằng SSE và nối lại được; phê duyệt gửi bằng `POST` riêng; cách sinh và phân phối token bảo đảm process do agent chạy không đọc được token; mục "Giới hạn đã biết" ghi rủi ro còn lại. Stack HTTP async cho server được chọn bằng một ADR có danh sách gói kéo theo, và nếu được thì dùng chung cho client provider ([Step 021](STEP_021_provider_transport.md)).

## 2. Description

ADR-022: HTTP API là giao diện duy nhất ở giai đoạn hiện tại, một lớp bọc mỏng quanh Runtime API, không chứa logic nghiệp vụ. Tập thao tác ở [agent-runtime](../../architecture/agent-runtime.md) §5: `start_session`, `submit(request, options)`, `approve` / `deny(request_id, reason)`, `cancel(job_id)`, `resume(session_id)`, `status()`, `subscribe_events()`. Theo ADR-023, `status()` phải trả provider và model đang dùng.

OQ-25 đã đóng bằng ADR-024 (chủ dự án duyệt ngày 2026-11-28). Step này viết đặc tả theo đúng ADR đó: bind `127.0.0.1`; SSE cho event, phê duyệt bằng `POST` riêng; bắt buộc token cho mọi endpoint; bắt buộc kiểm tra `Origin`/`Host` để chặn CSRF và DNS rebinding từ trình duyệt; không bật CORS. Token bắt buộc để xử lý [ISSUES I-21](../ISSUES.md#i-21): nếu không có token, chính process do agent chạy (`shell.run`, script test, MCP server, hook) có thể gửi `POST` tới endpoint phê duyệt và tự duyệt hành động đang chờ.

Việc bảo mật chính của Step này là thiết kế cách sinh và phân phối token sao cho process do agent chạy không đọc được: không truyền qua env của process con (allowlist của [Step 017](STEP_017_secrets_redaction_logging.md)); không ghi vào workspace; nếu cần lưu ra file (cho client không tự khởi động server) thì đặt trong `~/.shiro/` (nơi chứa cấu hình và state theo ADR-025, ADR-029), chỉ user hiện tại đọc được, và đường dẫn nằm trong danh sách mẫu file bí mật, nên tool bỏ qua file và Gate hỏi lại khi lệnh nhắc tới nó ([security](../../architecture/security.md) §4.2 bước 3, §4.5). Token mới được sinh mỗi lần khởi động, so sánh hằng thời gian và được đăng ký với Redactor. Rủi ro còn lại là process cùng user cố ý đọc file token hoặc bộ nhớ của server; [Step 007](STEP_007_research_security_windows.md) đánh giá, [Step 087](STEP_087_sandbox_windows.md) giảm thêm.

Chọn stack theo ADR-019 và [ISSUES I-09](../ISSUES.md#i-09): server cần async và SSE; adapter provider cũng cần client async có SSE; một thư viện cho cả hai vai trò thì ít dependency hơn. Nếu Step 007 đã có kết quả thử đọc token, đưa vào mục "Giới hạn đã biết"; đây là tham khảo, không phải phụ thuộc.

**Trong phạm vi:**
- Bảng endpoint, quy ước chung, định dạng lỗi, SSE, luồng phê duyệt, bind, kiểm tra `Origin`/`Host`, token (sinh, phân phối, kiểm tra), giới hạn kích thước, tham số launcher, mục "Giới hạn đã biết".
- So sánh stack HTTP; ADR chọn stack.

**Ngoài phạm vi:**
- Đóng OQ-25: đã xong bằng ADR-024.
- Hiện thực server và test endpoint: [Step 040](STEP_040_http_api_v0.md). Test bảo mật xuyên module: [Step 043](STEP_043_security_test_suite.md).
- HTTP client, retry và parser SSE cho provider: [Step 021](STEP_021_provider_transport.md). Allowlist env của process con và Redactor: [Step 017](STEP_017_secrets_redaction_logging.md).
- Đánh giá khả năng đọc token của process cùng user: [Step 007](STEP_007_research_security_windows.md); giảm rủi ro bằng cô lập: [Step 087](STEP_087_sandbox_windows.md).
- Endpoint checkpoint / hoàn tác: [Step 063](STEP_063_undo_and_commit_policy.md). Phản hồi của người cho job `blocked`: [Step 068](STEP_068_escalation_flow.md). CLI: ngoài phạm vi theo ADR-022.

## 3. Tasks

1. Đọc đầu vào: ADR-024, ADR-023, ADR-025, ADR-028 (chế độ mặc định `ask`, UX phê duyệt), ADR-029 (thư mục `~/.shiro/`), ADR-031 (JSON), ADR-032 (`config.json`, `secrets.json`, `secret:NAME`); agent-runtime §4.1, §4.3, §5; security §4.1 (các dòng về HTTP API), §4.2, §4.3, §4.4, §4.5; [lifecycle](../../design/lifecycle-and-data-flow.md) §1–§3, §6; [contracts](../../design/contracts.md) §7, §9, §11; ISSUES I-21.
2. Tạo `docs/design/http-api.md` với các mục: Phạm vi và nguyên tắc; Quy ước chung (tiền tố `/v0`, JSON UTF-8, định dạng lỗi, giới hạn); Bind và xác thực; Sinh và phân phối token; Bảng endpoint; SSE; Luồng phê duyệt; Mã lỗi; Launcher; Bảo mật (mối đe doạ → biện pháp); Giới hạn đã biết; Việc để Step sau. Mọi điểm trong đặc tả phải khớp ADR-024; chỗ nào cần khác thì đề nghị ADR mới, không tự đổi.
3. Bảng endpoint: một dòng cho mỗi thao tác của agent-runtime §5 (7 thao tác, `approve`/`deny` tính là một). Cột: thao tác Runtime, method + path, request mẫu (có header `Authorization`), response mẫu kèm mã thành công, mã lỗi có thể trả (luôn có 401), idempotent hay không. Response của `status` có provider đang dùng (`id` trong danh sách provider) và `model` (ADR-023). Điểm xuất phát `[ĐỀ XUẤT]` ở mục 4. Thêm các endpoint cho giao diện quản lý provider và key (ADR-032) `[ĐỀ XUẤT]`: đọc danh sách provider (không có giá trị key); thêm, sửa, xoá provider trong `~/.shiro/config.json`; đặt, xoá key trong `~/.shiro/secrets.json` (ví dụ `PUT` / `DELETE /v0/secrets/{name}`). Không endpoint nào trả giá trị key, chỉ trả tên và trạng thái đã đặt hay chưa; body của request đặt key không ghi vào log hay event; ghi file bằng file tạm rồi đổi tên; thay đổi có hiệu lực cho session mới mà không khởi động lại server.
4. SSE: `GET /v0/sessions/{session_id}/events`, cũng bắt buộc token. Mỗi event SSE có `id` = `seq`, `event` = `type`, `data` = envelope contracts §9 trên một dòng JSON. Hỗ trợ header `Last-Event-ID` và tham số `from_seq`; server đọc lại từ event store rồi stream tiếp (dùng `subscribe` của [Step 019](STEP_019_session_store.md)); heartbeat bằng dòng comment định kỳ; quy định hành vi khi client đọc chậm (buffer có giới hạn, đóng kết nối, client nối lại bằng `Last-Event-ID`).
5. Luồng phê duyệt theo ADR-028 và security §4.4:
   - Event `approval_requested` mang `approval_id`, tool, tham số đã redact, lý do, phạm vi ảnh hưởng (security §4.4).
   - Quyết định gửi bằng `POST` riêng, có token, nhận `decision` (`approve` | `deny`), `scope` (`once` | `session`), `reason`.
   - Idempotent: gửi lại cùng quyết định → cùng kết quả, 200; quyết định khác sau khi đã giải quyết → 409.
   - Hết hạn → `deny` với lý do timeout, không bao giờ tự đồng ý; `scope=session` bị từ chối với hành động `destructive`.
   - Ghi rõ số phận của approval đang chờ khi server dừng rồi `resume`, và hành vi khi chạy không giám sát (`ask` → `blocked`, ADR-028).
6. Thiết kế sinh và phân phối token theo ADR-024 và mục 4:
   - Client tự khởi động server: chọn và mô tả một kênh không qua file và không qua env mà process con của server thừa hưởng (ví dụ client đọc token từ pipe stdout riêng của server, hoặc truyền token qua stdin lúc khởi động).
   - Client không tự khởi động server: file token trong `~/.shiro/`, ghi nguyên tử, ACL Windows chỉ user hiện tại đọc được (thao tác ACL đi qua `python/platforms/windows/`, ADR-022), đường dẫn file nằm trong danh sách mẫu file bí mật mặc định.
   - Mọi cách: token mới mỗi lần khởi động; đăng ký với Redactor ngay khi sinh; không nằm trong env của process con (allowlist, Step 017); không ghi vào workspace, event log, artifact hay log.
7. Bind và kiểm tra request: bind `127.0.0.1`; mọi request phải có `Authorization: Bearer <token>` hợp lệ (so sánh bằng `hmac.compare_digest`); không nhận token qua query string; `Host` chỉ chấp nhận `127.0.0.1:<port>` và `localhost:<port>`; có header `Origin` mà không thuộc allowlist (mặc định rỗng) → 403; không trả header CORS, không phục vụ preflight `OPTIONS`.
8. Mục "Giới hạn đã biết": process cùng user cố ý đọc file token (ACL theo user không chặn được process cùng user) hoặc đọc bộ nhớ của server; giai đoạn đầu chưa có cô lập thật (ADR-026: xin phép + Job Object); các lớp đang giảm rủi ro (allowlist env, file khớp mẫu bí mật nên Gate hỏi lại, Redactor che token trong output); Step 007 đánh giá từng cách lưu, Step 087 giảm thêm. Đưa kết quả của Step 007 vào nếu đã có.
9. Định dạng lỗi thống nhất và bảng mã lỗi (mục 4). Thông điệp lỗi không lộ stack trace, đường dẫn tuyệt đối, token hay secret khác.
10. Giới hạn và quy tắc phụ: kích thước body; số kết nối SSE mỗi session; timeout đọc request; hành vi khi `submit` trong lúc session đang có job gốc chạy (409 hay xếp hàng — chọn và ghi); kiểm tra `workspace` của `start_session` (đường dẫn tuyệt đối, tồn tại, là thư mục; có cần allowlist gốc workspace trong cấu hình người dùng không — chọn và ghi). Server không ghi gì vào repo đích (ADR-025).
11. Launcher `python -m shiro.interfaces.http`: liệt kê đóng các tham số khởi động server được phép (ví dụ `--config`, `--port`, cách nhận kênh token ở Task 6). Không lệnh con, không tham số thao tác agent; mọi thao tác agent đi qua HTTP (ADR-022, [ISSUES I-10](../ISSUES.md#i-10)).
12. So sánh stack cho cả hai vai trò (server SSE, client async SSE): stdlib asyncio tự viết, aiohttp (có cả client và server, dùng lại được cho Step 021), Starlette + uvicorn (client cần thêm, ví dụ httpx), FastAPI (kéo theo pydantic). Tiêu chí: số gói kéo theo, đo bằng `pip install --dry-run --report <file>.json <gói>` trong venv tạm (không cài vào `python/.venv`); có wheel Windows x64 cho version Python của dự án ([ISSUES I-17](../ISSUES.md#i-17)); hỗ trợ SSE phía server và client; asyncio trên Windows; middleware hoặc hook để kiểm token và `Origin`/`Host` cho mọi route; giới hạn body và timeout có sẵn; lịch sử bảo mật; tình trạng bảo trì; giấy phép.
13. Viết ADR mới (số kế tiếp trong decisions.md) chọn stack: quyết định, lý do, bảng so sánh, danh sách gói kéo theo kèm version tại ngày đo, có dùng cho client provider không và vì sao. Hash được ghim khi thêm vào `python/requirements.txt` ở Step 021/040. **Chủ dự án duyệt đặc tả và ADR stack.**
14. Cập nhật tài liệu: thêm đường dẫn file token (nếu đặc tả chọn lưu file) vào danh sách mẫu file bí mật ở security §4.5; ở agent-runtime §5, đổi `design/http-api.md` thành link khi file đã có; thêm `design/http-api.md` vào cây "Cấu trúc" của [docs/README.md](../../README.md). Các nhãn OQ-25 ở agent-runtime §5, [overview](../../architecture/overview.md) §5, security §4.1 và §4.4 đã được đổi sang ADR-024 ngày 2026-11-28.
15. Theo ADR-034, thêm vào bảng endpoint thao tác gửi tin cho session: `followup` (xếp cho lượt sau), `steer` (nhận ở ranh giới bước kế tiếp của job đang chạy), `inject` (thêm context, không đánh thức session đang rỗi); ghi hành vi khi session không có job đang chạy và khi job đã kết thúc. Ghi thêm hai quy định: cấu hình bind khác loopback bị từ chối ngay lúc nạp; mọi route, kể cả route thêm sau, mặc định yêu cầu token.
16. Theo ADR-038: đặc tả `message_id` do client đặt cho `followup` / `steer` / `inject` (gửi lại cùng id và cùng nội dung là idempotent, khác nội dung thì lỗi), thao tác huỷ tin chưa giao, và diff trong payload của `approval_requested`. Chọn cách sinh OpenAPI từ stack HTTP đã chọn và nơi đặt file (`docs/api/openapi.json` `[ĐỀ XUẤT]`), kèm test chống lệch.

## 4. Technical Requirements

**Interface — ánh xạ thao tác `[ĐỀ XUẤT]`** (mọi endpoint bắt buộc token, theo ADR-024):

| Thao tác (agent-runtime §5) | Endpoint |
|---|---|
| `start_session` | `POST /v0/sessions` |
| `submit(request, options)` | `POST /v0/sessions/{session_id}/requests` |
| `approve` / `deny(request_id, reason)` | `POST /v0/sessions/{session_id}/approvals/{approval_id}` |
| `cancel(job_id)` | `POST /v0/sessions/{session_id}/jobs/{job_id}/cancel` |
| `resume(session_id)` | `POST /v0/sessions/{session_id}/resume` |
| `status()` | `GET /v0/sessions/{session_id}` (trạng thái session, cây job, provider và model đang dùng) |
| `subscribe_events()` | `GET /v0/sessions/{session_id}/events` (SSE) |

Endpoint bổ sung (danh sách session, health) được phép nếu ghi rõ; chúng cũng bắt buộc token và kiểm tra `Origin`/`Host`.

**Hành vi:**
- Lớp HTTP chỉ ánh xạ request sang thao tác Runtime; không có logic nghiệp vụ.
- Kiểm tra token và `Origin`/`Host` chạy trước mọi route, kể cả 404; request không qua kiểm tra không chạm tới Runtime.
- Response JSON: `Content-Type: application/json; charset=utf-8`. SSE: `text/event-stream`.
- `options` của `submit` là lớp cuối của cấu hình (agent-runtime §4.3); chỉ ghi đè được khoá cho phép ([Step 018](STEP_018_layered_config.md)).
- Ví dụ một event SSE:

```
id: 1043
event: approval_requested
data: {"seq":1043,"ts":"2026-11-28T09:54:12.345+07:00","session":"s1","job":"job_0001","type":"approval_requested","schema":1,"payload":{}}

```

**Xử lý lỗi:**
- Body lỗi: `{"error": {"code": "<mã>", "message": "<mô tả ngắn>", "details": {}}}`.
- Bảng mã lỗi tối thiểu: 400 `invalid_request`; 401 `unauthorized` (thiếu hoặc sai token, mọi endpoint); 403 `forbidden_origin` / `forbidden_host`; 404 `not_found`; 405 `method_not_allowed`; 409 `conflict`; 413 `body_too_large`; 415 `unsupported_media_type`; 500 `internal_error`; 503 `unavailable`. Đặc tả có thể thêm mã, kèm lý do.

**Bảo mật (theo ADR-024):**
- Token ngẫu nhiên ≥256 bit (ví dụ `secrets.token_urlsafe(32)`), sinh mới mỗi lần khởi động, đăng ký với Redactor; so sánh bằng `hmac.compare_digest`; không qua query string; không xuất hiện trong env của process con, workspace, event, artifact hay log.
- File token (nếu dùng): chỉ trong `~/.shiro/`, ACL chỉ user hiện tại, đường dẫn thuộc danh sách mẫu file bí mật mặc định (tool bỏ qua; lệnh nhắc tới file → Gate hỏi lại, luật allow không ghi đè — security §4.2 bước 3).
- Bind `127.0.0.1`. `Origin` lạ → 403; `Host` lạ → 403; không CORS.

**Giới hạn và hiệu năng `[ĐỀ XUẤT]`:**
- Body tối đa 1 MiB (cấu hình được); heartbeat SSE khoảng 15 giây; payload event lớn đã nằm ở artifact (≤64 KiB mỗi event, Step 019).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)](STEP_002_owner_decisions.md): ADR-023 (`status` trả provider và model), ADR-024 (token bắt buộc, bind, SSE, `POST` phê duyệt), ADR-025 và ADR-029 (file token trong `~/.shiro/`), ADR-028 (chế độ mặc định `ask`, các lựa chọn phê duyệt).

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-023 (gồm khối cập nhật I-19, I-20, I-22), ADR-024, ADR-025, ADR-028, ADR-029 — đều đã có. Step này chọn stack HTTP.

**Công cụ / môi trường:** Windows; venv tạm và mạng (PyPI) để chạy `pip install --dry-run --report`; không cần model thật.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Tài liệu | `docs/design/http-api.md` | Đặc tả HTTP API v0 theo ADR-024, gồm sinh/phân phối token và mục "Giới hạn đã biết" |
| ADR | `docs/design/decisions.md` | ADR mới chọn stack HTTP (kèm danh sách gói kéo theo) |
| Tài liệu | `docs/architecture/agent-runtime.md`, `security.md`; `docs/README.md` | agent-runtime §5 có link tới đặc tả; security §4.5 có đường dẫn file token trong mẫu file bí mật (nếu dùng file); file mới trong cây cấu trúc |

## 7. Acceptance Criteria

- [ ] AC1. `docs/design/http-api.md` tồn tại, có đủ các mục ở Task 2, và mọi quy định về bind, token, `Origin`/`Host`, SSE, phê duyệt khớp ADR-024.
- [ ] AC2. Bảng endpoint có ≥7 dòng phủ đủ 7 thao tác của agent-runtime §5; mỗi dòng có request mẫu, response mẫu kèm mã thành công, danh sách mã lỗi và cột idempotent; response mẫu của `status` có `id` provider và `model` đang dùng.
- [ ] AC3. Mọi endpoint trong bảng, kể cả SSE và endpoint bổ sung, yêu cầu token: request mẫu có header `Authorization`, danh sách mã lỗi của mỗi dòng có 401; đặc tả không có endpoint nào miễn token.
- [ ] AC4. Mục SSE quy định `id` = `seq`, `Last-Event-ID`, `from_seq`, heartbeat, hành vi client chậm, và có ví dụ nối lại: client mất kết nối sau `seq` = k, nối lại nhận từ k+1, không lặp, không thiếu.
- [ ] AC5. Mục phê duyệt quy định: quyết định gửi bằng `POST` riêng; cùng quyết định gửi lại → 200 cùng kết quả; quyết định khác → 409; hết hạn → `deny`; `scope=session` bị từ chối với `destructive`; hành vi của approval đang chờ khi server khởi động lại.
- [ ] AC6. Mục sinh và phân phối token mô tả đủ: kênh cho client tự khởi động server, file token cho client không tự khởi động server (vị trí trong `~/.shiro/`, ACL, mẫu file bí mật), token mới mỗi lần khởi động, đăng ký Redactor, không qua env của process con, không ghi vào workspace.
- [ ] AC7. Mục bảo mật có bảng ≥8 dòng mối đe doạ → biện pháp → kết quả hoặc mã lỗi, gồm: thiếu token; sai token; token trong query string; `Origin` lạ; `Host` lạ (DNS rebinding); body quá lớn; process do agent chạy tìm token trong env; process do agent chạy đọc file token.
- [ ] AC8. Mục "Giới hạn đã biết" nói rõ rủi ro còn lại của token (process cùng user cố ý đọc file token hoặc bộ nhớ server), các lớp đang giảm rủi ro, và việc giao cho Step 007, Step 087.
- [ ] AC9. ADR chọn stack ở trạng thái `Accepted`, có bảng so sánh 4 phương án (stdlib, aiohttp, Starlette + uvicorn, FastAPI) với số gói kéo theo đo được, và danh sách gói của phương án được chọn kèm version.
- [ ] AC10. `git grep -n "OQ-25\]" -- docs/architecture docs/design docs/testing` → rỗng; agent-runtime §5 có link tới `design/http-api.md`; nếu đặc tả chọn lưu token ra file, security §4.5 có đường dẫn file đó trong danh sách mẫu file bí mật.
- [ ] AC11. Mục Launcher liệt kê đóng các tham số; không có lệnh con hay tham số thao tác agent.
- [ ] AC12. Bảng endpoint có các endpoint quản lý provider và key theo ADR-032; response mẫu của chúng không chứa giá trị key (chỉ tên và trạng thái đã đặt); đặc tả ghi rõ cách ghi file (file tạm rồi đổi tên, quyền chỉ cho user hiện tại) và việc không ghi body đặt key vào log hay event; mọi endpoint này yêu cầu token.
- [ ] AC13. Bảng endpoint có `followup`, `steer`, `inject` kèm request, response mẫu và mã lỗi; đặc tả ghi rằng cấu hình bind khác loopback bị từ chối lúc nạp và route mới mặc định yêu cầu token (ADR-034).
- [ ] AC14. Đặc tả có `message_id`, thao tác huỷ tin chưa giao, diff trong yêu cầu phê duyệt, và mục OpenAPI nêu cách sinh, nơi đặt file và test chống lệch (ADR-038).

## 8. Testing

- **Unit / Integration:** Không áp dụng (đặc tả). Request/response mẫu và bảng mối đe doạ trong đặc tả là fixture cho test của Step 040 và Step 043.
- **Lệnh:** `pip install --dry-run --report report-<gói>.json <gói>` trong venv tạm cho từng phương án, đếm số mục trong `install` của report; `git grep` ở AC10.
- **Kiểm tra thủ công:** đi hết kịch bản [lifecycle](../../design/lifecycle-and-data-flow.md) §3 ("tạo cho tôi file abc.py") chỉ bằng request/response mẫu: lấy token theo Task 6 → `start_session` → `submit` → nhận `approval_requested` qua SSE → `POST` approve → nhận `job_state_changed` tới `succeeded`. Thêm kịch bản process con: gửi `POST` approve không có token → 401; tìm biến môi trường chứa token → không có; chạy lệnh đọc file token → Gate hỏi lại. Đặc tả nêu rõ kết quả mong đợi của từng bước.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-28 | NOT_STARTED | Theo ADR-031, ADR-032: thêm endpoint cho giao diện quản lý provider và key (`secrets.json`), AC12 |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 15 và AC13 (followup/steer/inject, bind loopback, route mặc định cần token) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P1 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 16 và AC14 (`message_id`, huỷ tin, diff, OpenAPI) |
