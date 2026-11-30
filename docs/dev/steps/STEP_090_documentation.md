# Step 090 – Tài liệu người dùng, vận hành và phát triển plugin

> **Giai đoạn:** E — Nâng cao · **Khối:** P7 — Benchmark & Optimization · **Phân loại:** Important · **Ánh xạ:** [roadmap](../../planning/roadmap.md) Phase 7; ADR-036
> **Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có bộ tài liệu trong `docs/guides/` cho người dùng, người vận hành và người viết plugin: cài đặt trên Windows, cấu hình phía agent trong `~/.shiro/` (gồm danh sách provider và cách chọn provider), vận hành server HTTP, HTTP API reference, viết tool/team/skill/workflow, xử lý sự cố, và mục "Giới hạn bảo mật đã biết". Mọi ví dụ chạy được và được kiểm tự động; link được `check_docs` (Step 015) kiểm. Step 091 dùng tài liệu này để cài trên máy Windows sạch.

## 2. Description

Đối tượng: người dùng nội bộ gọi HTTP API (không có CLI — ADR-022), người vận hành server trên Windows, người viết plugin (tool group Python/MCP, team, skill, workflow). Hướng dẫn viết tool group đã có từ Step 056 (`docs/guides/plugin-authoring.md`); Step này mở rộng, không viết lại. Đặc tả kỹ thuật vẫn ở `docs/design/http-api.md` (Step 003/040); reference trong guides phải khớp đặc tả.

Nội dung bắt buộc theo các quyết định đã có:
- ADR-025: cấu hình và state chỉ ở phía agent, trong `~/.shiro/`. Shiro không đọc cấu hình từ repo đích (không có lớp `<repo>/.shiro/`); thiết lập riêng theo dự án đặt ở phía agent (ví dụ `~/.shiro/projects/<dự án>/` `[ĐỀ XUẤT]`, cách định danh dự án theo [ISSUES I-23](../ISSUES.md#i-23)); thông tin dự án (lệnh test, build, quy ước) lấy từ `AGENTS.md` như dữ liệu. State (session, artifact, log, cache, memory, worktree) nằm trong `~/.shiro/`. Shiro không ghi gì vào repo đích ngoài dữ liệu git trong `.git` (ref checkpoint, metadata worktree), nên repo đích không cần thêm gì vào `.gitignore`.
- ADR-023: agent chạy cục bộ; cấu hình là danh sách provider (`base_url`, `model`, `api_key` chỉ dạng `env:NAME` hoặc `secret:NAME`, `adapter` mặc định `openai_compatible` — [ISSUES I-19](../ISSUES.md#i-19), [I-20](../ISSUES.md#i-20)); model local chỉ là một provider; người dùng chọn provider và qua đó kiểm soát việc gửi code; Shiro hiển thị provider đang dùng; mặc định bỏ qua file bí mật theo danh sách mẫu ([security](../../architecture/security.md) §4.5).
- ADR-023, [ISSUES I-22](../ISSUES.md#i-22): Gate hỏi lại khi lệnh `exec` nhắc tới tên file bí mật; output của mọi tool, kể cả `shell.run`, luôn đi qua Redactor. Đây là heuristic, không phải bảo đảm tuyệt đối.
- ADR-026 (đóng OQ-04): shell mặc định là profile `powershell`, chạy `powershell.exe` 5.1 có sẵn trên Windows (không cần `pwsh` 7); `git_bash` là profile tuỳ chọn. Bản 5.1 không có `&&`/`||`, toán tử ba ngôi hay `??`: ví dụ lệnh dùng `;` và `if ($?) { … }`. Output của 5.1 mặc định không phải UTF-8; runner đặt encoding. Sandbox giai đoạn đầu chỉ là xin phép trước lệnh + Job Object, không phải cô lập thật.
- ADR-027 (đóng OQ-05): stack MVP là C#/.NET, PL/SQL Oracle, Python; hoãn PostgreSQL, React/React Native, C++ (tool `browser` chưa có stack mục tiêu).
- ADR-028 (đóng OQ-11): chế độ tự chủ mặc định là `ask`; `auto` chỉ do người dùng bật theo session hoặc trong `~/.shiro/`.
- ADR-029 (đóng OQ-18): tên package `shiro`, thư mục `~/.shiro/`, tiền tố biến môi trường `SHIRO_`, ref `refs/shiro/…`, nhánh `shiro/<session>/<job>`.
- ADR-024 (đóng OQ-25): bind `127.0.0.1`, SSE cho event, phê duyệt bằng `POST` riêng, **bắt buộc token cho mọi endpoint** và bắt buộc kiểm tra `Origin`/`Host`, không bật CORS. Token sinh mới mỗi lần khởi động, được đăng ký với Redactor, không có trong env của process con, không nằm trong workspace; nếu lưu ra file thì file nằm trong `~/.shiro/`, chỉ user hiện tại đọc được và thuộc mẫu file bí mật. Cách phân phối token cụ thể theo đặc tả HTTP API (Step 003). Rủi ro còn lại: process cùng user cố ý đọc file token hoặc bộ nhớ server ([ISSUES I-21](../ISSUES.md#i-21)).

Tài liệu ghi theo trạng thái thật lúc làm Step: chỗ nào quyết định đã đổi so với lúc viết Step này, viết theo quyết định cuối. Ngôn ngữ: tiếng Việt, thuật ngữ kỹ thuật tiếng Anh ([docs/dev/README.md](../README.md) §7). Không có secret trong ví dụ.

**Trong phạm vi:**
- Các file trong `docs/guides/`; cơ chế kiểm ví dụ; chạy `check_docs`; thử cài trên Windows sạch.

**Ngoài phạm vi:**
- Tài liệu kiến trúc (đã có trong `docs/architecture/`, `docs/design/`).
- Tài liệu CLI, Linux/macOS (ADR-022).

## 3. Tasks

1. Tạo `docs/guides/README.md` (mục lục, đối tượng của từng file) và các file:
   - `installation.md`: Windows; version Python của dự án ([ISSUES I-17](../ISSUES.md#i-17)); tạo venv; `pip install --require-hashes`; version git tối thiểu và `core.longpaths` (Step 029, 073); `powershell.exe` 5.1 có sẵn (không cần cài `pwsh` 7 — ADR-026); Git for Windows (git, và `git_bash` nếu muốn dùng profile này); SDK của stack MVP theo nhu cầu (ADR-027: .NET SDK, Python, công cụ PL/SQL Oracle); thành phần tuỳ chọn (Node cho MCP server browser khi có stack UI, MCP server Oracle, plugin C#).
   - `configuration.md`: các lớp cấu hình và thứ tự theo ADR-025 (mặc định → `~/.shiro/`, gồm cả thiết lập theo dự án ở phía agent → biến môi trường → options của request; [agent-runtime](../../architecture/agent-runtime.md) §4.3); nói rõ Shiro không đọc cấu hình nào từ repo đích và thông tin dự án lấy từ `AGENTS.md` như dữ liệu; `~/.shiro/config.json` và `~/.shiro/secrets.json` (ADR-031, ADR-032: đặt và đổi API key từ giao diện qua HTTP API; key không bao giờ được trả về); **danh sách provider** (`base_url`, `model`, `api_key: env:NAME` hoặc `api_key: secret:NAME` — giá trị literal bị từ chối, `adapter` mặc định `openai_compatible`, tier, roles, `pinned_extra`), ví dụ một provider cloud và một model local (vLLM); chọn provider cho session bằng `session.provider`, `session.fallback_providers`, `session.allowed_providers` (tên theo quyết định cuối của [ISSUES I-23](../ISSUES.md#i-23)) và chọn model cho PM; các khoá này chỉ đặt được ở `~/.shiro/` hoặc qua options của request (ADR-025); nơi xem provider đang dùng; shell profile (`powershell` mặc định với lưu ý không có `&&`/`||`, `git_bash` tuỳ chọn, ghi đè đường dẫn executable — ADR-026); chế độ tự chủ (mặc định `ask`, `plan`/`auto` và cách bật — ADR-028); ngân sách; giới hạn đa tác nhân (`max_depth`, `max_children`, `max_active_jobs`) và song song; **danh sách mẫu file bí mật mặc định** và cách mở ngoại lệ; allowlist web; database chỉ đọc; sandbox; khoá request được phép ghi đè.
   - `operations.md`: chạy server (`python -m shiro.interfaces.http`); bind `127.0.0.1`; token bắt buộc — server sinh và lưu token ở đâu, client lấy token thế nào, đổi token, vì sao token không bao giờ nằm trong workspace hay env của process con (theo đặc tả Step 003); kiểm tra `Origin`/`Host`; log; vị trí state trong `~/.shiro/` (session, artifact, cache, memory, worktree ở `~/.shiro/worktrees/`); thứ duy nhất Shiro để lại trong repo đích là ref checkpoint và metadata worktree trong `.git`; resume; dọn worktree và ref checkpoint; nâng cấp version; sao lưu `~/.shiro/`.
   - `http-api.md`: reference endpoint, xác thực bằng token, SSE, phê duyệt bằng `POST`, mã lỗi; ví dụ request/response; kiểm khớp với `docs/design/http-api.md`.
   - `plugin-authoring.md` (mở rộng Step 056), `team-authoring.md`, `skill-authoring.md`, `workflow-authoring.md`: manifest, schema, conformance, quyền (team và workflow không nâng được quyền; team là template cấu hình, không có code — ADR-010), ví dụ tối thiểu đầy đủ.
   - `security-limits.md` — "Giới hạn bảo mật đã biết": (1) HTTP API dùng token bắt buộc cho mọi endpoint; token không có trong env của process con và không nằm trong workspace; rủi ro còn lại: process cùng user (kể cả lệnh do agent chạy) cố ý đọc file token hoặc bộ nhớ server rồi tự duyệt (ADR-024, I-21) — nêu trạng thái của Step 087 và khuyến nghị không dùng chế độ `auto` trên máy dùng chung khi chưa có sandbox; (2) sandbox giai đoạn đầu không phải cô lập thật (ADR-026); (3) lệnh shell vẫn có thể đọc file bí mật: Gate hỏi lại khi lệnh nhắc tới tên file bí mật và output luôn được che, nhưng đây là heuristic (I-22); (4) phân tích lệnh shell chỉ là heuristic (security §10); (5) nội dung được gửi tới provider người dùng đã chọn (ADR-023).
   - `troubleshooting.md`: triệu chứng → nguyên nhân → cách xử lý (thiếu hoặc sai token, `Origin`/`Host` bị từ chối, lệnh dùng `&&` lỗi cú pháp trên PowerShell 5.1, ký tự tiếng Việt lỗi encoding trong output, MAX_PATH, file bị khoá, git cũ, encoding, `rate_limit` của provider, plugin `unavailable`, phê duyệt hết hạn, sandbox không hỗ trợ, chọn nhầm provider).
2. Cơ chế kiểm ví dụ `[ĐỀ XUẤT]`: khối code có đánh dấu `<!-- example: run -->` được `python/tests/docs/test_guides_examples.py` trích và chạy — ví dụ HTTP chạy trên server thật với ScriptedProvider; manifest validate bằng schema và conformance; cấu hình nạp bằng loader của Step 018. Khối không chạy được đánh dấu `<!-- example: illustrative -->` kèm lý do. Khối không đánh dấu → test fail.
3. Ví dụ plugin tối thiểu (team, skill, workflow) đặt trong `docs/guides/examples/` và được test docs nạp thật.
4. Chạy `python/scripts/check_docs.py` (Step 015) cho toàn bộ `docs/`; sửa mọi link hỏng; thêm `docs/guides/` vào phạm vi kiểm nếu chưa có.
5. Thử cài thực tế: một người (hoặc agent) làm theo `installation.md` trên Windows sạch (VM hoặc user profile mới), ghi kết quả và chỗ phải sửa vào nhật ký Step.
6. Cập nhật `README.md` gốc trỏ tới `docs/guides/`; cập nhật overview §10 nếu thêm thư mục.

## 4. Technical Requirements

**Hành vi:**
- Ví dụ cấu hình provider chỉ dùng `api_key: env:NAME` hoặc `api_key: secret:NAME`, không có giá trị key; ví dụ HTTP dùng `127.0.0.1` và lấy token đúng cách tài liệu hướng dẫn, không in giá trị token.
- Reference HTTP API có cùng danh sách endpoint với routes của server (kiểm bằng test).
- Mục "Giới hạn bảo mật đã biết" được dẫn từ `installation.md`, `operations.md` và `configuration.md`.

**Bảo mật:**
- Quét `docs/guides/` bằng Redactor/regex: không có chuỗi giống key, token hay DSN thật.

**Giới hạn và hiệu năng:**
- Test docs chạy trong thời gian của bộ test thường (ví dụ HTTP dùng ScriptedProvider, không gọi model thật).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 015 – CI trên Windows, script kiểm tra và kiểm tra tài liệu](STEP_015_ci_and_checks.md): `python/scripts/check_docs.py` kiểm link và tính nhất quán của docs; CI chạy test docs mới.
- [Step 040 – HTTP API v0 (P2-14)](STEP_040_http_api_v0.md): endpoint, SSE có reconnect, phê duyệt bằng `POST` riêng, bind `127.0.0.1`, bắt buộc token và kiểm tra `Origin`/`Host` — nội dung của `http-api.md` và `operations.md`.
- [Step 056 – Tool group mẫu ngoài repo lõi (C# qua MCP) và hướng dẫn viết plugin (P3-09)](STEP_056_external_plugin_sample_guide.md): `docs/guides/plugin-authoring.md` và plugin C# mẫu để mở rộng.
- [Step 078 – Workflow large_project và workflow plugin (P6b)](STEP_078_workflow_large_project.md): workflow plugin, team template và luồng cấp 2 để viết `workflow-authoring.md`, `team-authoring.md`.

**Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md).

**Quyết định cần có:** ADR-026 (shell, sandbox giai đoạn đầu); ADR-027 (stack MVP); ADR-028 (chế độ mặc định `ask`); ADR-029 (tên và thư mục); ADR-024 (token; cách phân phối cụ thể theo đặc tả Step 003); ADR-025 (cấu hình và state chỉ ở `~/.shiro/`; cách định danh dự án theo [ISSUES I-23](../ISSUES.md#i-23)); danh sách mẫu file bí mật (security §4.5); `api_key` dạng `env:NAME` hoặc `secret:NAME` và `adapter` đã chốt trong ADR-023.

**Công cụ / môi trường:** Windows sạch (VM hoặc user profile mới) cho task 5; `python/scripts/check_docs.py` (Step 015).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Tài liệu | `docs/guides/README.md`, `installation.md`, `configuration.md`, `operations.md`, `http-api.md` | Người dùng và vận hành |
| Tài liệu | `docs/guides/plugin-authoring.md`, `team-authoring.md`, `skill-authoring.md`, `workflow-authoring.md` | Người viết plugin |
| Tài liệu | `docs/guides/security-limits.md`, `troubleshooting.md` | Giới hạn bảo mật đã biết; xử lý sự cố |
| Ví dụ | `docs/guides/examples/` | Plugin team, skill, workflow tối thiểu |
| Test | `python/tests/docs/test_guides_examples.py` | Chạy ví dụ, kiểm đánh dấu, so endpoint |

## 7. Acceptance Criteria

- [ ] AC1. Có đủ 11 file: `docs/guides/README.md`, `installation.md`, `configuration.md`, `operations.md`, `http-api.md`, `plugin-authoring.md`, `team-authoring.md`, `skill-authoring.md`, `workflow-authoring.md`, `security-limits.md`, `troubleshooting.md`.
- [ ] AC2. `configuration.md` có ví dụ danh sách provider gồm một provider cloud và một model local, ví dụ đặt `session.provider`, `session.fallback_providers`, `session.allowed_providers` và chọn model cho PM, và danh sách mẫu file bí mật mặc định; mọi ví dụ cấu hình nạp được bằng loader của Step 018 (test docs). Không ví dụ nào đặt cấu hình trong repo đích hay khuyên sửa `.gitignore` của repo; mọi đường dẫn cấu hình và state trong `docs/guides/` nằm dưới `~/.shiro/` (test quét `docs/guides/` không thấy `<repo>/.shiro`). `configuration.md` nêu shell mặc định `powershell` (`powershell.exe` 5.1), `git_bash` tuỳ chọn và chế độ mặc định `ask`; `installation.md` liệt kê stack MVP của ADR-027; không khối lệnh PowerShell nào trong `docs/guides/` dùng `&&` hay `||` (test docs quét).
- [ ] AC3. `security-limits.md` có đủ 5 mục ở task 1, mỗi mục dẫn ADR/ISSUES tương ứng (ADR-024, I-21, ADR-026, I-22, ADR-023); mục (1) nêu rõ API dùng token và rủi ro còn lại khi process cùng user đọc token; test docs chạy một ví dụ HTTP không kèm token và nhận lỗi xác thực theo đặc tả Step 003 (ví dụ 401).
- [ ] AC4. `python -m pytest python/tests/docs -q` pass; mọi khối code trong `docs/guides/` có đánh dấu `run` hoặc `illustrative`.
- [ ] AC5. `python python/scripts/check_docs.py` sạch cho toàn bộ `docs/`.
- [ ] AC6. Mọi endpoint trong routes của HTTP API (Step 040) xuất hiện trong `docs/guides/http-api.md` (test so danh sách).
- [ ] AC7. Nhật ký Step có bản ghi cài đặt trên Windows sạch theo `installation.md` (ngày, edition, version Python và git, kết quả).
- [ ] AC8. Quét `docs/guides/` không thấy chuỗi giống key/token/DSN; `ruff check .` và `ruff format --check .` sạch cho test mới.

## 8. Testing

- **Docs:** `python/tests/docs/test_guides_examples.py` chạy ví dụ `run`, validate manifest và cấu hình, so endpoint, kiểm đánh dấu khối code.
- **Link:** `python python/scripts/check_docs.py`.
- **Lệnh:** `python -m pytest python/tests/docs -q`; `python python/scripts/check_docs.py`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** cài trên Windows sạch theo `installation.md`; một người chưa biết dự án làm theo `configuration.md` để thêm provider local và chọn nó cho session.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P7 |
