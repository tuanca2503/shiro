# Step 040 – HTTP API v0 (P2-14)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-14; ADR-022; ADR-023; ADR-024 (đóng OQ-25); ADR-025; [agent-runtime](../../architecture/agent-runtime.md) §5; [security](../../architecture/security.md) §4.1, §4.4, §4.5; [ISSUES I-10](../ISSUES.md#i-10), [I-21](../ISSUES.md#i-21); ADR-034; ADR-036; ADR-038
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Có server HTTP theo đặc tả của Step 003: endpoint cho mọi thao tác Runtime (Step 038, 039), stream event bằng SSE có reconnect, phê duyệt bằng `POST` riêng, bind `127.0.0.1`, bắt buộc token cho mọi endpoint và bắt buộc kiểm tra `Origin`/`Host`. `status` cho biết provider và model đang dùng. Launcher chỉ khởi động server.

## 2. Description

**Theo ADR-036:** Step 039 (resume) ở giai đoạn C; endpoint resume thêm ở Step 039.

ADR-022: HTTP API là giao diện duy nhất ở giai đoạn này; lớp HTTP chỉ ánh xạ thao tác sang endpoint, không chứa logic nghiệp vụ. ADR-024 (Accepted, đóng OQ-25) quy định; bảng endpoint, cách phân phối token và stack nằm trong đặc tả `docs/design/http-api.md` của Step 003:

- Bind `127.0.0.1`; SSE cho event; phê duyệt gửi bằng `POST` riêng; không bật CORS.
- **Bắt buộc token cho mọi endpoint**, kể cả stream SSE. Token sinh mới mỗi lần khởi động, so sánh bằng thời gian hằng, được đăng ký vào Redactor (Step 017), không bao giờ có trong env của process con, không bao giờ ghi vào workspace, phân phối cho client theo đặc tả của Step 003.
- **Bắt buộc kiểm tra `Origin` và `Host`** để chặn CSRF và DNS rebinding từ trình duyệt.

Token là cách chặn lệnh do chính agent chạy (`shell.run`, script test, MCP server) tự gửi `POST` duyệt hành động đang chờ ([I-21](../ISSUES.md#i-21), đã giải quyết bằng token). Theo ADR-024: nếu token được lưu ra file thì file nằm trong `~/.shiro/`, chỉ user hiện tại đọc được và đường dẫn thuộc danh sách mẫu file bí mật (security §4.5), để tool bỏ qua và Gate hỏi lại khi lệnh nhắc tới. Rủi ro còn lại phải ghi trong tài liệu: process cùng user cố ý đọc file token hoặc bộ nhớ của server; Step 007 đánh giá, Step 087 giảm thêm.

Ánh xạ endpoint tối thiểu `[ĐỀ XUẤT — nếu khác đặc tả Step 003 thì theo Step 003]`:

| Thao tác Runtime | Endpoint |
|---|---|
| `start_session` | `POST /v0/sessions` |
| `submit` | `POST /v0/sessions/{session_id}/requests` |
| `status` | `GET /v0/status`, `GET /v0/sessions/{session_id}` |
| `subscribe_events` | `GET /v0/sessions/{session_id}/events` (SSE) |
| `approve` / `deny` | `POST /v0/approvals/{request_id}` |
| `cancel` | `POST /v0/jobs/{job_id}/cancel` |
| `resume` | `POST /v0/sessions/{session_id}/resume` |

**Trong phạm vi:**
- App, route, kiểm `Host`/`Origin`, sinh và kiểm token, phân phối token theo Step 003, SSE, giới hạn body, mã lỗi, graceful shutdown, launcher.
- Cập nhật `docs/design/http-api.md` theo hành vi đã hiện thực, gồm rủi ro còn lại của token.

**Ngoài phạm vi:**
- Logic session/job/phê duyệt: [Step 038](STEP_038_agent_runtime_v0.md); resume: [Step 039](STEP_039_resume_recovery.md).
- Endpoint checkpoint/hoàn tác: Step 063. Phản hồi cho job `blocked`: Step 068. CLI: ngoài phạm vi (ADR-022). Cô lập process để giảm rủi ro còn lại: Step 087.

## 3. Tasks

1. Đọc `docs/design/http-api.md` và ADR chọn stack HTTP của Step 003. Thêm gói server vào `python/requirements.txt` với version, hash và một dòng lý do (ADR-019); nếu Step 003 chọn một stack cho cả server và client provider ([ISSUES I-09](../ISSUES.md#i-09)) thì dùng lại gói đã có.
2. `python/interfaces/http/app.py`: `create_app(runtime, config, token) -> App` gắn middleware theo thứ tự: giới hạn body → kiểm `Host` → kiểm `Origin` → kiểm token → route. Không giữ trạng thái toàn cục; `runtime` và `token` được inject.
3. Kiểm `Host` (`auth.py`): chỉ nhận `127.0.0.1:<port>`, `localhost:<port>` (và `[::1]:<port>` nếu bind IPv6), cộng các host trong `http.allowed_hosts` khi cấu hình bind khác (chỉ khi cấu hình rõ). Sai → `403 forbidden_host`.
4. Kiểm `Origin`: không có header → cho qua bước này; có header (kể cả `null`) mà không thuộc `http.allowed_origins` (mặc định rỗng) → `403 forbidden_origin`. Không trả header CORS cho origin không được phép; `OPTIONS` từ origin lạ → 403. Request ghi (`POST`) phải có `Content-Type: application/json`, sai → `415`.
5. Token (`auth.py`):
   - Sinh `secrets.token_urlsafe(32)` mỗi lần khởi động; đăng ký vào Redactor của process ngay sau khi sinh, trước khi có log hay event nào.
   - Mọi endpoint (cả SSE) yêu cầu `Authorization: Bearer <token>`; so sánh bằng `hmac.compare_digest`; thiếu hoặc sai → `401 unauthorized`. Không nhận token qua query string, cookie hay body.
   - Không đặt token vào `os.environ` của server; allowlist env của process con (Step 017) không chứa tên biến nào mang token.
   - Phân phối theo đặc tả của Step 003. Nếu đặc tả dùng file: ghi trong `~/.shiro/` (ADR-024), đường dẫn thuộc danh sách mẫu file bí mật (ví dụ hậu tố `.key`), ACL chỉ cho user hiện tại (hàm trong `python/platforms/windows/`), ghi đè mỗi lần khởi động, xoá khi shutdown. `start_session` với workspace chứa file token (ví dụ workspace là `~` hoặc `~/.shiro/`) → từ chối session (`400 invalid_workspace`), vì token không bao giờ được nằm trong workspace.
   - Không ghi token vào log, event, artifact, response (trừ kênh phân phối của Step 003).
6. `routes.py`: mỗi route chỉ parse JSON (schema của Step 003), gọi đúng một thao tác của `Runtime`, chuyển kết quả thành JSON. Không import `shiro.core`, `shiro.tools`, `shiro.security.gate`. `GET /v0/status` và `GET /v0/sessions/{id}` trả provider và model đang dùng (ADR-023). Route quản lý provider và key theo đặc tả Step 003 (ADR-031, ADR-032): ghi `~/.shiro/config.json` và `~/.shiro/secrets.json` bằng file tạm rồi `os.replace`, đặt quyền chỉ cho user hiện tại qua `shiro.platforms`; đăng ký key mới với Redactor ngay khi nhận; không response nào chứa giá trị key; body của request đặt key không vào log hay event; sau khi ghi, nạp lại cấu hình cho session mới (Step 018).
7. `sse.py`: `text/event-stream`; mỗi event gửi `id: <seq>`, `event: <type>`, `data: <envelope JSON>`; nhận `Last-Event-ID` (hoặc `from_seq` nếu đặc tả có) → `subscribe_events(from_seq = last + 1)`; comment keep-alive mỗi 15 giây; hàng đợi giới hạn mỗi client, client chậm vượt giới hạn → đóng stream để client nối lại bằng `Last-Event-ID`; client ngắt → huỷ subscription.
8. Giới hạn body `http.max_body_bytes` (mặc định 1 MiB) → `413`. Mã lỗi: `NotFoundError` → 404 `not_found`; `InvalidTransitionError` → 409 `invalid_state`; `InvalidApprovalScopeError` → 422 `invalid_scope`; body sai schema → 400 `invalid_request`; `UnsupportedSchemaError` → 409 `unsupported_schema`; lỗi khác → 500 `internal_error` không kèm traceback. Định dạng `{"error": {"code", "message"}}`; tên mã cuối cùng theo Step 003.
9. Graceful shutdown: bắt Ctrl+C / Ctrl+Break trên Windows → ngừng nhận kết nối, đóng stream SSE, gọi `runtime.close()` (Step 038: không đánh dấu `cancelled`, flush event, `session_ended`), xoá file token nếu có, thoát trong ≤ 10 giây.
10. `__main__.py`: `python -m shiro.interfaces.http --config <path> [--host H] [--port P]`. Chỉ nhận tham số khởi động server (danh sách cho phép: `--config`, `--host`, `--port`), không có subcommand hay lệnh thao tác agent ([ISSUES I-10](../ISSUES.md#i-10)). In địa chỉ đang nghe và cách lấy token theo Step 003 (không in giá trị token, trừ khi Step 003 chọn in ra console làm kênh phân phối).
11. Cập nhật `docs/design/http-api.md`: endpoint đã hiện thực, mã lỗi, token bắt buộc và cách phân phối, kiểm `Origin`/`Host`, rủi ro còn lại (process cùng user cố ý đọc token).
12. Viết test theo mục 8.
13. Theo ADR-034, hiện thực endpoint `followup`, `steer`, `inject` theo đặc tả Step 003; server từ chối khởi động nếu cấu hình bind khác loopback lọt qua Step 018; route mới mặc định yêu cầu token.
14. Theo ADR-038: (a) endpoint `followup` / `steer` / `inject` nhận `message_id`; thêm thao tác huỷ tin chưa giao theo đặc tả của Step 003. (b) Payload SSE của `approval_requested` có diff (Step 038). (c) Sinh `openapi.json` từ định nghĩa route và model request/response, commit theo vị trí Step 003 chốt; test sinh lại và so với file đã commit, lệch thì fail.

## 4. Technical Requirements

**Interface:**

```python
def create_app(runtime: Runtime, config: HttpConfig, token: str) -> App: ...   # App: kiểu của stack Step 003
async def serve(config_path: str, host: str | None = None, port: int | None = None) -> int: ...  # mã thoát
def new_token() -> str: ...                       # secrets.token_urlsafe(32)
def token_matches(presented: str | None, expected: str) -> bool: ...   # hmac.compare_digest

@dataclass(frozen=True)
class HttpConfig:
    host: str = "127.0.0.1"
    port: int = 0                              # 0 = cổng ngẫu nhiên (test)
    allowed_hosts: tuple[str, ...] = ()
    allowed_origins: tuple[str, ...] = ()
    max_body_bytes: int = 1_048_576
    sse_keepalive_s: float = 15.0
```

**Hành vi:**
- Lớp HTTP không có logic nghiệp vụ: mỗi route một lời gọi Runtime.
- Không có endpoint nào bỏ qua kiểm `Host`, `Origin` và token.
- SSE giữ đúng thứ tự `seq`; nối lại bằng `Last-Event-ID` không mất và không lặp event.

**Xử lý lỗi:**
- Theo bảng ở task 8; không lộ traceback, đường dẫn tuyệt đối, cấu hình nội bộ hay token.
- Lỗi cấu hình (cổng bận, không ghi được file token) → dừng với mã thoát ≠ 0 và thông báo nêu cách sửa. Workspace chứa file token → `400 invalid_workspace` ở `start_session`.

**Bảo mật:**
- Token: sinh mỗi lần khởi động, so sánh thời gian hằng, có trong Redactor, không trong env process con, không trong workspace, không trong URL.
- Rủi ro còn lại được ghi trong http-api.md: process cùng user cố ý đọc file token hoặc bộ nhớ server ([I-21](../ISSUES.md#i-21)).

**Giới hạn và hiệu năng:**
- p95 < 50 ms cho `GET /v0/status` với 10 job; SSE đẩy event tới client < 100 ms sau khi ghi.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 003 – Thiết kế HTTP API v0 và chọn stack HTTP](STEP_003_http_api_design.md): đặc tả theo ADR-024 (endpoint, schema, mã lỗi, SSE, cách phân phối token), ADR stack HTTP.
- [Step 038 – Agent Runtime v0: session, job và phê duyệt](STEP_038_agent_runtime_v0.md): toàn bộ thao tác Runtime, `status` có provider, `close()`.

**Phụ thuộc đã cắt (ADR-036):** Step 039: Step 039 (resume) ở giai đoạn C; endpoint resume thêm ở Step 039.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-024; ADR stack HTTP và cách phân phối token trong đặc tả của Step 003 ([I-21](../ISSUES.md#i-21)); ADR-022, ADR-023, ADR-025.

**Công cụ / môi trường:** Windows; gói HTTP server đã ghim hash; `icacls` để kiểm ACL file token trong test (nếu Step 003 dùng file).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/interfaces/http/app.py` | `create_app`, middleware |
| Module | `python/interfaces/http/routes.py` | Route ánh xạ thao tác Runtime |
| Module | `python/interfaces/http/auth.py` | Kiểm `Host`/`Origin`, sinh/kiểm/phân phối token |
| Module | `python/interfaces/http/sse.py` | Stream event, `Last-Event-ID`, keep-alive |
| Module | `python/interfaces/http/__main__.py` | Launcher chỉ khởi động server |
| Module | `python/platforms/windows/` (file mới) | Ghi file chỉ user hiện tại đọc được (file token nếu có, `secrets.json`) |
| Dependency | `python/requirements.txt` | Gói server, version + hash + lý do |
| Test | `python/tests/integration/http/` | Endpoint, token, `Origin`/`Host`, SSE, launcher, shutdown |
| Tài liệu | `docs/design/http-api.md` | Hành vi đã hiện thực, rủi ro còn lại |

## 7. Acceptance Criteria

- [ ] AC1. Mỗi endpoint ở bảng mục 2 có test thành công và test lỗi (404, 409, 400/422) qua server thật trên cổng ngẫu nhiên; mã và `error.code` đúng đặc tả.
- [ ] AC2. Test tham số hoá trên mọi endpoint (gồm SSE): thiếu token → 401, token sai → 401, token đặt trong query string → 401, token đúng → không phải 401.
- [ ] AC3. `Host: evil.example` → 403; `Origin: http://evil.example` → 403; `Origin: null` → 403 — kể cả khi token đúng; `POST` với `Content-Type: text/plain` → 415.
- [ ] AC4. Hai lần khởi động liên tiếp cho hai token khác nhau; token cũ bị từ chối (401) ở lần thứ hai. `token_matches` dùng `hmac.compare_digest` (test AST hoặc patch).
- [ ] AC5. Token không xuất hiện ở đâu ngoài kênh phân phối: quét byte của event log, log, artifact, response và SSE stream của một session mẫu → 0 lần; `Get-ChildItem env:` chạy qua `shell.run` trong session đó không có token; không có file nào trong workspace chứa token. Nếu dùng file token: file nằm trong `~/.shiro/` và ngoài workspace, đường dẫn khớp `is_secret_path`, `icacls` chỉ cho user hiện tại.
- [ ] AC6. SSE: nhận 50 event, ngắt kết nối, nối lại với `Last-Event-ID: 30` → nhận đúng `seq` 31..cuối, không lặp, không thiếu; có keep-alive khi không có event (đo với `sse_keepalive_s` nhỏ trong test).
- [ ] AC7. `GET /v0/status` trả `provider.id` và `provider.model` của session; body 2 MiB → 413.
- [ ] AC8. Launcher: test duyệt các action của argparse chỉ thấy `--config`, `--host`, `--port` (và `-h`), không có subparser; Ctrl+Break gửi tới process server → có `session_ended{reason: "shutdown"}`, file token (nếu có) bị xoá và process thoát trong ≤ 10 giây.
- [ ] AC9. Test AST: `python/interfaces/http` không import `shiro.core`, `shiro.tools`, `shiro.security.gate`; không thêm file nào vào `python/interfaces/cli/` (`git ls-files python/interfaces/cli` chỉ có `README.md`).
- [ ] AC10. Đặt key qua endpoint của ADR-032 → `secrets.json` có key, `icacls` chỉ cho user hiện tại; endpoint đọc chỉ trả tên và trạng thái đã đặt; quét log, event log, response và SSE → giá trị key 0 lần; session mới sau khi đặt key gọi được provider giả bằng key mới mà không khởi động lại server.
- [ ] AC11. `python -m pytest python/tests/integration/http -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC12. Qua server thật: `steer` vào job đang chạy xuất hiện trong request model kế tiếp; ba endpoint này trả 401 khi thiếu token; khởi động với bind `0.0.0.0` bị từ chối (ADR-034).
- [ ] AC13. Gửi lại `steer` cùng `message_id` qua HTTP → cùng kết quả, không giao hai lần; huỷ tin đã giao → 409; thêm một route mà chưa sinh lại `openapi.json` → test chống lệch fail (ADR-038).

## 8. Testing

- **Integration:** server thật trong event loop của test (cổng 0) với Runtime thật + ScriptedProvider; launcher chạy bằng `subprocess` cho test khởi động, token và shutdown; client HTTP là client của stack Step 003 hoặc `http.client` của stdlib; parser SSE dùng lại của Step 021.
- **Unit:** kiểm `Host`/`Origin`, `token_matches`, ánh xạ lỗi, phân tích `Last-Event-ID`.
- **Lệnh:** `python -m pytest python/tests/integration/http -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** chạy launcher, gọi bằng `curl` có và không có token, và từ một trang HTML cục bộ trong trình duyệt (bị chặn bởi `Origin`); ghi kết quả vào nhật ký Step.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-28 | NOT_STARTED | Theo ADR-031, ADR-032: route quản lý provider và key, ghi `config.json`/`secrets.json`; thêm AC10 (AC cũ AC10 thành AC11) |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 13 và AC12 (endpoint followup/steer/inject) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2; Bỏ phụ thuộc Step 039 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 14 và AC13 (`message_id`, huỷ tin, diff trong SSE, OpenAPI) |
