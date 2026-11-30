# Step 080 – Tool group web (fetch)

> **Giai đoạn:** E — Nâng cao · **Khối:** P6 — Multi-Agent & Advanced Capabilities · **Phân loại:** Advanced · **Ánh xạ:** [tool-system](../../architecture/tool-system.md) §4.6 (web); [security](../../architecture/security.md) §4.1; ADR-036
> **Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Tool group `web` có tool `web.fetch` để agent đọc tài liệu trên mạng có kiểm soát: chỉ domain trong allowlist, mọi lời gọi qua Permission Gate với effects `network` (mặc định `ask`), giới hạn kích thước và thời gian, HTML chuyển thành văn bản, nội dung đóng khung là dữ liệu không tin cậy, URL mang dữ liệu dài hoặc đáng ngờ bị chặn, URL được ghi vào event.

## 2. Description

[tool-system](../../architecture/tool-system.md) §4.6: group `web` — `fetch` tài liệu — effects `network` — Advanced; không thuộc nhóm tool cơ bản nạp sẵn (ADR-005), model tìm qua giao thức khám phá. Tool group là plugin Python trong process có manifest (Step 047).

Mối đe doạ liên quan ([security](../../architecture/security.md) §4.1):
- Prompt injection từ trang web: nội dung được đóng khung là dữ liệu, không mở rộng được quyền (Step 036).
- Rò rỉ dữ liệu: model bị dẫn dụ có thể đặt nội dung repo hoặc secret vào URL. ADR-023 để người dùng kiểm soát nơi code được gửi qua việc chọn provider; `web.fetch` là một kênh ra ngoài khác nên cần allowlist và kiểm URL riêng.
- Gọi vào địa chỉ cục bộ (SSRF): HTTP API của Shiro bind `127.0.0.1` và bắt buộc token cho mọi endpoint (ADR-024, [ISSUES I-21](../ISSUES.md#i-21)); máy dev còn có dịch vụ cục bộ khác. `web.fetch` không có token và không cần tới địa chỉ nội bộ, nên chặn loopback và địa chỉ nội bộ theo mặc định (phòng thủ nhiều lớp).

**Trong phạm vi:**
- Manifest, schema, implementation của `web.fetch`; allowlist domain; chặn địa chỉ nội bộ; giới hạn; HTML → văn bản; đóng khung; chống rò rỉ qua URL; event.

**Ngoài phạm vi:**
- Tìm kiếm web (search engine): không làm.
- Trang cần JavaScript, kiểm thử UI: [Step 082](STEP_082_tools_browser.md).
- Tải file nhị phân: không làm.

## 3. Tasks

1. `python/plugins/tool_group/web/`: manifest `kind: tool-group`, `name: web`, tool `fetch` (effects `[network]`, `timeout_s`, `output_limit_chars`); schema `schemas/fetch.json` với `url` (bắt buộc) và `max_chars` (tuỳ chọn, ≤ giới hạn cấu hình).
2. HTTP client: dùng thư viện HTTP đã chọn ở Step 003/021, không thêm dependency. Nếu buộc phải thêm (ví dụ parser HTML), ghim version + hash và ghi lý do (ADR-019). Truy cập mạng qua một cổng `fetch` hẹp trong `ToolContext` `[ĐỀ XUẤT]` để test thay bằng transport giả.
3. Allowlist domain: khoá cấu hình `tools.web.allowed_domains` `[ĐỀ XUẤT]` trong `~/.shiro/` (kể cả thiết lập theo dự án; không đọc từ repo — ADR-025), khớp chính xác host hoặc `*.domain`; options của request không ghi đè được (Step 018). Host ngoài allowlist → `permission_denied` trước khi có kết nối nào, event `policy_denied`. Allowlist rỗng (mặc định) → mọi lời gọi bị từ chối kèm `hint` hướng dẫn cấu hình.
4. Chặn địa chỉ nội bộ: chỉ `https` (thêm `http` khi cấu hình cho phép); phân giải DNS trước khi kết nối, từ chối IP loopback, private, link-local, multicast, `0.0.0.0` và các dải IPv6 tương ứng, trừ khi IP/host được liệt kê tường minh; kết nối tới đúng IP đã kiểm (chống DNS rebinding). Cổng HTTP API của Shiro luôn bị chặn, kể cả khi loopback được mở cho test.
5. Gate: effects `network` → `ask` ở chế độ `ask` và `auto`, `deny` ở `plan` (security §4.3). Request phê duyệt hiển thị URL đầy đủ.
6. Giới hạn: kích thước tải (byte), thời gian tổng, số lần redirect; mỗi redirect kiểm lại allowlist và địa chỉ; chỉ nhận `text/html`, `text/plain`, `text/markdown`, `application/json` `[ĐỀ XUẤT]`.
7. HTML → văn bản bằng `html.parser` của stdlib: bỏ `script`, `style`, `noscript`, comment; giữ tiêu đề, đoạn, danh sách, khối code; link dạng `text (url)`; chuẩn hoá khoảng trắng.
8. Output: nội dung đầy đủ → artifact (Step 019, qua ctx); `ToolResult.content` = phần đầu đã cắt + tham chiếu artifact; nội dung đóng khung là dữ liệu không tin cậy, ghi nguồn URL (framing của Step 036); Redactor chạy trên nội dung trước khi vào context.
9. Chống rò rỉ qua URL: từ chối URL có userinfo (`user:pass@`); query hoặc path segment dài hơn ngưỡng cấu hình; chuỗi giống base64/hex dài hoặc entropy cao vượt ngưỡng; URL chứa bất kỳ secret nào đã đăng ký với Redactor (Step 017). `hint` nêu lý do, không lặp lại phần nghi vấn.
10. Event: `tool_called` ghi URL đã redact; `tool_result` ghi status HTTP, kích thước, content-type, artifact ref.
11. Chạy bộ conformance của Step 050 (bắt buộc với mọi tool group — [testing/strategy](../../testing/strategy.md) §5) cho group `web`; ví dụ gọi trong manifest dùng server test cục bộ.
12. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
# python/plugins/tool_group/web/plugin.py
def describe() -> ToolGroupManifest: ...
async def invoke(tool: str, args: Mapping[str, Any], ctx: ToolContext) -> ToolResult: ...

# python/plugins/tool_group/web/policy.py
def check_url(url: str, policy: WebPolicy, redactor: Redactor) -> UrlVerdict: ...   # allow | deny(reason)
def check_address(ip: IPAddress, policy: WebPolicy) -> UrlVerdict: ...
def html_to_text(html: str) -> str: ...
```

**Hành vi:**
- Thứ tự: validate schema → `check_url` → Gate (`ask`) → phân giải DNS + `check_address` → kết nối → giới hạn → chuyển đổi → artifact + ToolResult.
- Không gửi cookie, header xác thực hay biến môi trường nào của người dùng; User-Agent là chuỗi chung của Shiro.

**Xử lý lỗi:**
- Ngoài allowlist/địa chỉ bị chặn: `permission_denied`. Timeout: `timeout` kèm phần đã tải. Content-type không hỗ trợ, HTTP ≥400: `execution_failed` với status. Lỗi là ToolResult, không lan ra Core.

**Bảo mật:**
- Mọi giới hạn và allowlist chỉ cấu hình ở lớp người dùng/dự án; model không đổi được.
- Nội dung trang không bao giờ được coi là chỉ thị; không tự theo link trong nội dung.

**Giới hạn và hiệu năng:**
- Mặc định đề xuất (cấu hình được): 2 MiB mỗi lần tải, 20 giây, 3 redirect, `output_limit_chars` theo manifest.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 030 – Permission Gate v0 (P2-11)](STEP_030_permission_gate.md): effects `network` theo bảng chế độ, event `policy_denied`, fail-closed.
- [Step 036 – Context Manager v0 (P2-08)](STEP_036_context_manager_v0.md): đóng khung dữ liệu không tin cậy, xử lý output lớn thành artifact.
- [Step 047 – Plugin loader và validate manifest (P3-01)](STEP_047_plugin_loader.md): manifest tool group, nạp lười, đăng ký metadata.
- [Step 050 – Bộ conformance cho plugin (P3-04)](STEP_050_plugin_conformance.md): bộ kiểm tra bắt buộc cho group `web` (manifest, schema, ví dụ, kiểm chứng effects `network` thực tế, lỗi có cấu trúc).

**Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md).

**Quyết định cần có:** stack HTTP (Step 003); địa chỉ bind và cổng của HTTP API (ADR-024, đặc tả Step 003) để biết cổng cần chặn.

**Công cụ / môi trường:** Windows; không cần Internet: test dùng transport giả và server `127.0.0.1` được mở tường minh trong cấu hình test.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Plugin | `python/plugins/tool_group/web/` | Manifest, `schemas/fetch.json`, `plugin.py`, `policy.py` |
| Test | `python/tests/unit/tools/web/test_policy.py`, `test_html.py`, `test_fetch.py` | Allowlist, địa chỉ, exfiltration, HTML, giới hạn |
| Fixture | `python/tests/fixtures/web/` | Trang HTML mẫu (có script, comment chứa chỉ thị) và văn bản mong đợi |

## 7. Acceptance Criteria

- [ ] AC1. Host ngoài allowlist → `permission_denied`; transport giả nhận 0 request; có event `policy_denied`.
- [ ] AC2. Host trong allowlist, chế độ `ask` → `approval_requested` trước mọi kết nối; chế độ `plan` → `deny`.
- [ ] AC3. Bảng địa chỉ (`127.0.0.1`, `localhost`, `::1`, `10.0.0.5`, `192.168.1.1`, `169.254.169.254`, tên miền phân giải ra IP private) → bị chặn; redirect sang host ngoài allowlist hoặc IP private → bị chặn; cổng HTTP API của Shiro bị chặn kể cả khi loopback được mở trong cấu hình test.
- [ ] AC4. Vượt kích thước, thời gian hoặc số redirect → `timeout` hoặc `execution_failed` kèm output một phần; content-type không hỗ trợ → lỗi rõ ràng.
- [ ] AC5. Fixture HTML → văn bản bằng `expected.txt`; chỉ thị trong comment/nội dung chỉ xuất hiện bên trong khối đóng khung dữ liệu của request gửi provider.
- [ ] AC6. Bảng exfiltration ≥10 URL (userinfo, query dài, base64 dài, hex dài, secret đã đăng ký ở query/path/fragment) → đều bị từ chối; URL tài liệu bình thường có query ngắn được cho qua.
- [ ] AC7. Quét byte thô event log: không có secret của fixture; `tool_called` có URL đã redact.
- [ ] AC8. Conformance pass cho group `web`: manifest khai `network`, test xác nhận tool không ghi file, không chạy process.
- [ ] AC9. `python -m pytest python/tests/unit/tools/web -q` pass, không test nào kết nối Internet; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** `check_url`, `check_address` bằng bảng tình huống; `html_to_text` với fixture; giới hạn bằng transport giả (trả chậm, trả quá lớn, redirect vòng).
- **Integration:** server `http.server` trên `127.0.0.1` (được mở tường minh trong cấu hình test) phục vụ fixture; kiểm framing trong request gửi ScriptedProvider.
- **Lệnh:** `python -m pytest python/tests/unit/tools/web -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc request phê duyệt của một lời gọi `web.fetch`, xác nhận URL hiện đầy đủ để người duyệt quyết định.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P6 |
