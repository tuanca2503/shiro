# Step 082 – Tool group browser cho kiểm thử UI

> **Giai đoạn:** E — Nâng cao · **Khối:** P6 — Multi-Agent & Advanced Capabilities · **Phân loại:** Advanced · **Ánh xạ:** [tool-system](../../architecture/tool-system.md) §4.6 (browser); ADR-036
> **Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Tool group `browser` cho agent kiểm thử UI bằng trình duyệt headless qua MCP: mở trang của dev server chạy nền (Step 054), kiểm phần tử, chụp ảnh; ảnh chụp và trace lưu thành artifact. Mọi tool có effects `exec`/`network` và đi qua Permission Gate. Trình duyệt dừng khi job kết thúc, bị huỷ hoặc crash.

## 2. Description

[tool-system](../../architecture/tool-system.md) §4.6: `browser` — kiểm thử UI — exec/network — Advanced. [skills-system](../../architecture/skills-system.md) §4.4: kiểm thử end-to-end là skill + tool chuyên dụng (Advanced). Tool group dạng MCP (Step 049) vì hệ sinh thái tự động hoá trình duyệt chủ yếu nằm ngoài Python; MCP server và trình duyệt là process ngoài, chạy qua runner Windows có Job Object (Step 028) để kill cả cây.

**Chưa có stack mục tiêu trong MVP.** ADR-027 (đóng OQ-05) chốt stack MVP là C#/.NET, PL/SQL Oracle, Python và hoãn React/React Native; hệ quả ghi trong ADR là tool `browser` không có stack mục tiêu trong MVP. Thiết kế dưới đây được giữ nguyên để dùng khi có ADR mới đưa một stack UI vào phạm vi (ví dụ React, hoặc một web app ASP.NET của team). Cho tới lúc đó Step có thể hoãn; quyết định hoãn ghi vào nhật ký (task 1).

Hai rủi ro riêng:
- HTTP API của Shiro bind `127.0.0.1` và bắt buộc token (ADR-024, [ISSUES I-21](../ISSUES.md#i-21)). Trình duyệt do agent điều khiển là process cùng user; rủi ro còn lại của I-21 là process cùng user đọc file token. Vì vậy origin của HTTP API luôn bị chặn và scheme `file:` bị chặn, để trình duyệt không thành đường đọc file token hay gọi API.
- Trình duyệt không được dùng profile, cookie hay mật khẩu đã lưu của người dùng.

**Trong phạm vi:**
- Chọn MCP server; manifest; vòng đời gắn với job; profile tạm; giới hạn origin; artifact; kịch bản chuẩn.

**Ngoài phạm vi:**
- Test hiệu năng, quay video, đăng nhập dịch vụ ngoài.
- Đọc tài liệu web không cần JavaScript: [Step 080](STEP_080_tools_web_fetch.md).

## 3. Tasks

1. Kiểm điều kiện bắt đầu: đã có ADR mới (sau ADR-027) đưa một stack UI vào phạm vi, hoặc chủ dự án chỉ định một web app cụ thể cần kiểm thử UI. Chưa có → giữ Step ở `NOT_STARTED`, ghi quyết định hoãn vào nhật ký, không làm các task sau.
2. Chọn MCP server trình duyệt (ví dụ một server dựa trên Playwright). Tiêu chí: chạy headless trên Windows; ghim được version; trình duyệt tải lúc cài đặt chứ không tải lúc chạy; có chụp ảnh và trace; khởi động được qua runner Step 028. Ghi lựa chọn, version và lý do (ADR-019 áp cho mọi thành phần ngoài).
3. Manifest `browser` (runtime `mcp`, stdio): liệt kê tool theo tool thật của server (ví dụ `navigate`, `query`/`assert_text`, `click`, `fill`, `screenshot`, `trace_start`/`trace_stop`); khai effects `[exec, network]` cho mọi tool, không để mặc định; `env_allowlist` tối thiểu.
4. Vòng đời `[ĐỀ XUẤT]`: phạm vi của MCP server là job, không phải session: khởi động lười ở lời gọi đầu tiên trong job; dừng khi job kết thúc, bị huỷ hoặc crash bằng kill cả cây process (Job Object); resume không gắn lại trình duyệt cũ mà khởi động mới.
5. Profile: mỗi job một thư mục profile tạm dưới thư mục session `~/.shiro/sessions/<id>/` (ADR-025, không bao giờ trong repo); xoá khi dừng; không dùng profile, cookie, mật khẩu đã lưu của người dùng; tắt tải file.
6. Origin được phép: mặc định chỉ `http://127.0.0.1:<port>` và `http://localhost:<port>` của process nền do chính job khởi động (Step 054); origin khác thêm qua cấu hình `tools.browser.allowed_origins`. Origin của HTTP API Shiro và scheme `file:` luôn bị chặn. Shiro kiểm URL trong tham số `navigate` trước khi gọi server; tool cho chạy JavaScript tuỳ ý trên trang (nếu server có) không được đưa vào manifest `[ĐỀ XUẤT]`.
7. Artifact: ảnh chụp (PNG) và trace lưu bằng ArtifactStore (`kind: screenshot` / `trace`); ToolResult chỉ chứa tham chiếu và mô tả ngắn, không nhúng dữ liệu ảnh vào context `[ĐỀ XUẤT]`.
8. Gate: effects `exec`/`network` → `ask` ở chế độ `ask` (người dùng có thể "duyệt cho cả phiên" vì không phải `destructive`); `plan` → `deny`.
9. Kịch bản chuẩn trong test: `shell.start_background` chạy server tĩnh cục bộ (fixture) → `read_output` chờ dòng sẵn sàng → `browser.navigate` → kiểm phần tử có text mong đợi → `screenshot` → job kết thúc → không còn process trình duyệt.
10. Chạy bộ conformance của Step 050 (bắt buộc với mọi tool group — [testing/strategy](../../testing/strategy.md) §5): với server thật khi đã cài; với server giả cho phần vòng đời.
11. Viết test theo mục 8.

## 4. Technical Requirements

**Interface** (lớp kiểm phía Shiro; tool thật do MCP server cung cấp):

```python
# python/plugins/tool_group/browser/policy.py
def check_navigation(url: str, allowed: Sequence[Origin], blocked: Sequence[Origin]) -> UrlVerdict: ...
def job_profile_dir(session: str, job: str) -> Path: ...     # tạo mới, xoá khi dừng
```

**Hành vi:**
- Một job có tối đa một MCP server trình duyệt; mọi process con nằm trong Job Object của job.
- Process nền (dev server) và trình duyệt cùng dừng khi job kết thúc (Step 054 dừng process nền; Step này dừng trình duyệt).

**Xử lý lỗi:**
- Server không khởi động được: `tool_unavailable`, group bị đánh dấu không dùng được trong phiên. Trang không tải được, phần tử không thấy: `execution_failed` kèm ảnh chụp lúc lỗi (artifact).

**Bảo mật:**
- Chặn origin của HTTP API Shiro và mọi origin ngoài danh sách; không dùng dữ liệu trình duyệt của người dùng.
- Nội dung trang là dữ liệu không tin cậy, đóng khung như output tool khác.

**Giới hạn và hiệu năng:**
- Timeout mỗi tool theo manifest; giới hạn số ảnh chụp và tổng kích thước artifact theo giới hạn của ArtifactStore.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 030 – Permission Gate v0 (P2-11)](STEP_030_permission_gate.md): effects `exec`/`network` theo bảng chế độ, phê duyệt theo phiên.
- [Step 049 – Runtime MCP qua stdio (P3-03)](STEP_049_mcp_runtime.md): khởi động MCP server lười qua runner Windows, env allowlist, crash và timeout.
- [Step 050 – Bộ conformance cho plugin (P3-04)](STEP_050_plugin_conformance.md): bộ kiểm tra bắt buộc cho manifest `browser` (effects khai báo cho mọi tool, ví dụ, lỗi có cấu trúc).
- [Step 054 – Quản lý process nền](STEP_054_background_processes.md): chạy dev server nền, đọc output tăng dần, tự dừng khi job kết thúc.

**Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md).

**Quyết định cần có:** ADR-027 (MVP chưa có stack UI) và một ADR mới đưa stack UI vào phạm vi, hoặc chỉ định của chủ dự án, trước khi làm (task 1); chi tiết HTTP API (ADR-024, đặc tả Step 003, [ISSUES I-21](../ISSUES.md#i-21)) để biết origin và vị trí file token cần chặn.

**Công cụ / môi trường:** Windows; MCP server trình duyệt và trình duyệt headless cài sẵn (test cần chúng bị bỏ qua có lý do khi chưa cài); không cần Internet.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Plugin | `python/plugins/tool_group/browser/` | Manifest MCP, `policy.py` (kiểm điều hướng, profile tạm) |
| Fixture | `python/tests/fixtures/web_app/` | Trang tĩnh có phần tử để kiểm |
| Test | `python/tests/integration/tools/test_browser.py` | Kịch bản chuẩn, vòng đời, chặn origin |
| Test | `python/tests/unit/tools/browser/test_policy.py` | Bảng điều hướng được phép/bị chặn |

## 7. Acceptance Criteria

- [ ] AC1. Nhật ký Step dẫn chiếu ADR đưa stack UI vào phạm vi (hoặc quyết định của chủ dự án chỉ định web app cần kiểm thử), ghi trước khi chuyển `IN_PROGRESS`.
- [ ] AC2. Kịch bản chuẩn: ToolResult của bước kiểm phần tử `ok: true`; artifact ảnh tồn tại, bắt đầu bằng chữ ký PNG `89 50 4E 47`, kích thước > 0.
- [ ] AC3. Sau khi job kết thúc, bị huỷ giữa chừng, hoặc process Shiro bị kill: không còn process của MCP server hay trình duyệt (kiểm theo PID đã ghi hoặc Job Object rỗng).
- [ ] AC4. `navigate` tới origin ngoài danh sách, tới origin của HTTP API Shiro, và tới URL `file:` (kể cả đường dẫn file token) → `permission_denied`; server không nhận lời gọi.
- [ ] AC5. Thư mục profile tạm bị xoá sau khi dừng; tham số khởi động không trỏ tới profile của người dùng.
- [ ] AC6. Chế độ `ask`: lời gọi đầu tiên tạo `approval_requested` với effects `exec`, `network`; chế độ `plan`: `deny`.
- [ ] AC7. Manifest khai effects cho mọi tool; conformance pass (server giả luôn chạy; server thật khi đã cài).
- [ ] AC8. `python -m pytest python/tests/unit/tools/browser python/tests/integration/tools/test_browser.py -q` pass (test cần trình duyệt thật bị skip có lý do khi chưa cài); `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** `check_navigation` bằng bảng (origin của process nền, origin của API Shiro, host ngoài, scheme `file:`, `data:`); tạo/xoá profile tạm.
- **Integration:** kịch bản chuẩn với server tĩnh `python -m http.server` chạy nền; vòng đời với MCP server giả (kill giữa chừng, crash).
- **Lệnh:** `python -m pytest python/tests/unit/tools/browser python/tests/integration/tools/test_browser.py -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** xem ảnh chụp của kịch bản chuẩn, xác nhận đúng trang fixture.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-28 | NOT_STARTED | ADR-027: MVP chưa có stack UI mục tiêu (React/React Native hoãn). Giữ thiết kế; Step có thể hoãn tới khi có ADR mới đưa stack UI vào phạm vi |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P6 |
