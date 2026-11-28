# Nhật ký quyết định kiến trúc (ADR)

> Cập nhật 2026-11-28. `Accepted` = THỐNG NHẤT · `Proposed` = ĐỀ XUẤT · `Superseded` = bị thay thế.

| ID | Quyết định | Trạng thái |
|---|---|---|
| ADR-001 | Tự viết lõi, không xây trên SDK có sẵn | Accepted |
| ADR-002 | Dùng nội bộ; giao diện CLI | Accepted (nội bộ) / Superseded bởi ADR-022 (giao diện) |
| ADR-003 | Python cho giai đoạn dựng khung; hợp đồng plugin trung lập ngôn ngữ | Accepted (Python) / Proposed (hợp đồng) |
| ADR-004 | Tool là plugin độc lập; lõi chỉ nạp metadata; khám phá theo tầng | Accepted |
| ADR-005 | Giao thức khám phá: meta-tool cố định + tool pinned | Accepted (đóng OQ-02, 2026-11-28) |
| ADR-006 | Hai runtime plugin: Python trong process và MCP | Proposed |
| ADR-007 | Tự viết adapter provider mỏng; không dùng thư viện gộp | Proposed |
| ADR-008 | Model Registry dạng cấu hình làm cơ sở chọn model | Proposed |
| ADR-009 | Đa tác nhân phân cấp; team là plugin; người dùng chỉ định team | Accepted |
| ADR-010 | Agent là đơn vị duy nhất; giao việc là một tool | Accepted (đóng OQ-03, 2026-11-28) |
| ADR-011 | Độ sâu điều phối thích ứng (cấp 0/1/2) | Proposed |
| ADR-012 | Hợp đồng job/kết quả có cấu trúc; chia sẻ trạng thái qua artifact | Proposed |
| ADR-013 | Worktree cho mỗi job ghi + tập file sở hữu trong TaskGraph | Proposed |
| ADR-014 | Workflow khai báo; runtime thực thi điều kiện dừng | Proposed |
| ADR-015 | Event log append-only là nguồn sự thật | Proposed |
| ADR-016 | Phân tầng Runtime/Tool/Skill/Team role; skill theo chuẩn Agent Skills | Proposed |
| ADR-017 | Hoàn thành chỉ khi có bằng chứng thực thi | Accepted (nguyên tắc) / Proposed (cơ chế) |
| ADR-018 | Có eval nội bộ từ Phase 1; dùng mini-swe-agent làm baseline | Proposed |
| ADR-019 | Dependency tối thiểu, ghim version | Proposed |
| ADR-020 | Đọc `AGENTS.md` làm project instructions | Proposed |
| ADR-021 | Ngoài phạm vi: autocomplete; nền tảng low-code làm runtime | Proposed |
| ADR-022 | Giai đoạn hiện tại: Windows + HTTP API; CLI và đa nền tảng dự trù cho sau | Accepted |
| ADR-023 | Provider do người dùng cấu hình và chọn; bỏ `data_policy` | Accepted (đóng OQ-01, 2026-11-28) |
| ADR-024 | HTTP API: bind localhost, token bắt buộc, kiểm tra `Origin`/`Host`, SSE, phê duyệt bằng `POST` | Accepted (đóng OQ-25, 2026-11-28) |
| ADR-025 | Cấu hình và state chỉ ở phía agent (`~/.shiro/`); không đọc cấu hình từ repo đích | Accepted (2026-11-28) |
| ADR-026 | Shell mặc định `powershell.exe` 5.1 có sẵn, Git Bash tuỳ chọn; sandbox giai đoạn đầu | Accepted (đóng OQ-04, 2026-11-28) |
| ADR-027 | Stack ưu tiên cho MVP: C#/.NET, PL/SQL Oracle, Python | Accepted (đóng OQ-05, 2026-11-28) |
| ADR-028 | Chế độ tự chủ mặc định `ask`; UX phê duyệt | Accepted (đóng OQ-11, 2026-11-28) |
| ADR-029 | Tên package `shiro`, thư mục cấu hình và state `~/.shiro/` | Accepted (đóng OQ-18, 2026-11-28) |
| ADR-030 | Bố cục repo: project Python đặt phẳng trong `python/`, tên import vẫn là `shiro` | Accepted (2026-11-28) |
| ADR-031 | JSON cho cấu hình, manifest và artifact có cấu trúc | Accepted (đóng OQ-09, 2026-11-28) |
| ADR-032 | Bố cục `~/.shiro/`; API key trong `secrets.json`, tham chiếu `secret:NAME`; không khoá vào một hệ điều hành | Accepted (2026-11-28) |

---

### ADR-001 — Tự viết lõi · Accepted

- **Bối cảnh:** Thiết kế khám phá tool nhiều tầng và tổ chức team dạng plugin không khớp với mô hình của các SDK hiện có (OpenHands SDK, Cline SDK, pi, Claude Agent SDK). Bản thân vòng lặp agent nhỏ; một nghiên cứu mã nguồn 11 agent kết thúc bằng một harness khởi đầu khoảng 90 dòng.
- **Phương án:**
  - (a) Tự viết.
  - (b) Xây trên một SDK mở.
  - (c) Điều phối các agent có sẵn qua chế độ headless hoặc ACP.
- **Quyết định:** (a), kèm ba điều kiện: mượn định dạng và ý tưởng đã kiểm chứng; tuân thủ ADR-019; tuân thủ ADR-018.
- **Hệ quả:** Phải tự giải quyết các phần khó (độ tin cậy khi sửa file, context, sandbox). Các chủ đề nghiên cứu T1–T10 phải đi trước phần triển khai tương ứng.

### ADR-002 — Nội bộ, CLI · Accepted (phần giao diện bị thay bởi ADR-022)

- **Hệ quả:** Không làm IDE extension, không xây mô hình multi-tenant. Lõi vẫn tách khỏi CLI để mở đường cho ACP hoặc IDE sau này (OQ-17).
- **Cập nhật 2026-11-28:** phần "giao diện CLI" được thay bởi ADR-022. Phần "dùng nội bộ" giữ nguyên.

### ADR-003 — Python dựng khung; hợp đồng trung lập ngôn ngữ

- Python: Accepted.
- Hợp đồng trung lập ngôn ngữ: Proposed. Manifest dùng JSON Schema, plugin ngoài process dùng MCP. Mục tiêu: nếu sau này viết lại lõi (OQ-20) thì không phải viết lại plugin.

### ADR-004 — Tool plugin, khám phá theo tầng · Accepted

- Yêu cầu của chủ dự án. Chi tiết: `architecture/tool-system.md` §4.1.

### ADR-005 — Meta-tool cố định + nhóm tool lõi nạp sẵn · Accepted

- **Bối cảnh:** Với Anthropic, sửa tool definitions làm mất toàn bộ prompt cache. Mỗi tầng khám phá tốn thêm một lượt gọi model.
- **Phương án:**
  - A: danh sách tool cố định; schema trả về dưới dạng tool result.
  - B: chèn schema vào danh sách tools.
- **Quyết định (2026-11-28, đóng OQ-02):** A — meta-tool cố định + nhóm tool lõi nạp sẵn (pinned): đọc/ghi/sửa file, chạy lệnh, tìm kiếm. Adapter có thể ánh xạ sang cơ chế native của provider khi có.
- **Hệ quả:** Lõi phải tự validate tham số của `tool_call`.
- **Theo dõi:** nếu model local hay lỗi ở bước khám phá, cho phép nạp thêm tool trực tiếp theo từng provider. Danh sách nạp thêm khai báo trong cấu hình provider, nên vẫn cố định trong suốt phiên `[ĐỀ XUẤT về cơ chế]`.

### ADR-006 — Runtime plugin: Python + MCP · Proposed

- **Lý do:** MCP đã giải quyết bài toán "nhóm tool phát triển độc lập, viết bằng ngôn ngữ bất kỳ". Không cần thêm một giao thức thứ ba.

### ADR-007 — Adapter provider tự viết · Proposed

- Yêu cầu đa provider: Accepted.
- **Phương án:** dùng thư viện gộp (ví dụ LiteLLM), hoặc tự viết 3 adapter.
- **Khuyến nghị:** tự viết, vì giảm rủi ro supply chain (sự cố LiteLLM 1.82.7/1.82.8 tháng 3/2026) và kiểm soát được cache cùng định dạng tool.

### ADR-008 — Model Registry · Proposed

- **Lý do:** Hiểu biết của một model về các model khác bị giới hạn bởi thời điểm huấn luyện. Lựa chọn nên dựa trên dữ liệu được cập nhật từ eval.

### ADR-009 — Đa tác nhân phân cấp · Accepted

- Yêu cầu của chủ dự án. Chi tiết: `architecture/multi-agent.md` §3.

### ADR-010 — Agent là đơn vị duy nhất · Accepted

- **Phương án:**
  - Cứng hoá 3 tầng PM/team/worker trong lõi.
  - Một khái niệm agent duy nhất; giao việc là tool `delegate`.
- **Quyết định (2026-11-28, đóng OQ-03):** phương án sau. Agent là đơn vị duy nhất; giao việc là một tool (`delegate`). Không cứng hoá PM/team/worker trong lõi, chỉ cung cấp template cấu hình.
- **Lý do:** Lõi nhỏ hơn, hình dạng tổ chức hoàn toàn do plugin và cấu hình quyết định, và cấp 0 chỉ đơn giản là một agent không có `delegate`.
- **Cần bổ sung:** giới hạn độ sâu và số agent con; quy tắc truyền context cho agent con; quyền hạn kế thừa. Đề xuất chi tiết: `architecture/multi-agent.md` §4.8.

### ADR-011 — Độ sâu điều phối thích ứng · Proposed

- Mở rộng yêu cầu "định tuyến theo độ phức tạp" (đã Accepted) bằng cách thêm cấp 0.
- **Lý do:** Chi phí token của hệ đa tác nhân cao, và tác vụ coding thường ít song song hoá được.

### ADR-012 — Hợp đồng job và artifact · Proposed

- **Lý do:** Chỉ dẫn mơ hồ khiến agent con hiểu sai hoặc làm trùng việc. Diễn giải lại qua nhiều tầng làm thất thoát thông tin.

### ADR-013 — Worktree + tập file sở hữu · Proposed

- Worktree chỉ ngăn được xung đột văn bản. Xung đột ngữ nghĩa cần TaskGraph có phụ thuộc, tập file sở hữu và integration gate.

### ADR-014 — Workflow khai báo · Proposed

- Model quyết định làm gì; runtime kiểm soát thứ tự, số vòng lặp và khi nào dừng.

### ADR-015 — Event log · Proposed

- Nền tảng cho resume, audit, debug hệ đa tác nhân và replay test. OpenHands V1 báo cáo event-sourcing giúp giảm lỗi hệ thống với chi phí không đáng kể.
- Cách lưu trữ: OQ-08.

### ADR-016 — Phân tầng năng lực · Proposed

- Tránh biến các chức năng runtime (nén context, retry) thành skill mà model có thể chọn không dùng. Theo chuẩn Agent Skills để tái dùng được hệ sinh thái.

### ADR-017 — Bằng chứng thực thi

- Nguyên tắc: Accepted, từ yêu cầu gốc của dự án.
- Cơ chế (verdict, gate, review chỉ mang tính tư vấn): Proposed.

### ADR-018 — Eval nội bộ sớm · Proposed

- **Lý do:** SWE-bench Verified bị nhiễm dữ liệu huấn luyện; SWE-bench Pro bị Epoch AI đánh giá là có lỗi. Mọi quyết định thiết kế ở Phase 2–5 cần số đo để làm căn cứ.

### ADR-019 — Dependency tối thiểu · Proposed

- Ghim version và hash. Mỗi dependency mới cần ghi rõ lý do.

### ADR-020 — `AGENTS.md` · Proposed

- Chuẩn được nhiều agent dùng chung, nay do AAIF quản lý. Shiro đọc file này; không tự tạo định dạng riêng.

### ADR-021 — Ngoài phạm vi · Proposed

- Nền tảng workflow low-code (ví dụ Dify) không phù hợp làm runtime vì vòng lặp coding cần trạng thái dài, sandbox và thao tác filesystem liên tục. Có thể dùng làm lớp tích hợp bên ngoài.

### ADR-022 — Windows + HTTP API trước; CLI và đa nền tảng để sau · Accepted

- **Bối cảnh:** ADR-002 chọn giao diện CLI; OQ-04 chưa chốt môi trường chạy. Chủ dự án xác nhận (2026-11-28): API hiện chỉ hỗ trợ HTTP, chưa hỗ trợ CLI; giai đoạn hiện tại tập trung vào Windows.
- **Quyết định:**
  - Giao diện duy nhất ở giai đoạn hiện tại là **HTTP API**: client gọi Runtime qua HTTP.
  - Nền tảng duy nhất ở giai đoạn hiện tại là **Windows native**.
  - CLI và hỗ trợ đa nền tảng (Linux, macOS, WSL2) vẫn nằm trong khung dài hạn nhưng **chưa triển khai**. Khung code giữ sẵn thư mục dự trù, mỗi thư mục chỉ có một `README.md` cảnh báo không can thiệp:
    - `shiro/interfaces/cli/`
    - `shiro/platform/posix/`

    Đường dẫn hiện tại theo ADR-030: `python/interfaces/cli/` và `python/platforms/posix/`.
- **Hệ quả:**
  - Thay phần "giao diện CLI" của ADR-002.
  - Runtime API không phụ thuộc transport. HTTP chỉ là một lớp bọc mỏng; không đặt logic nghiệp vụ trong lớp HTTP. CLI sau này là một client nữa của cùng tập thao tác.
  - Mọi thao tác phụ thuộc hệ điều hành (shell, kill cây process, đường dẫn, encoding) đi qua lớp `platform/` (nay là package `shiro.platforms`, ADR-030). Lõi không gọi API riêng của Windows trực tiếp.
  - HTTP API mở thêm bề mặt tấn công và cần chốt cách stream event: OQ-25 (đã đóng bằng ADR-024).
  - OQ-04 được thu hẹp: nền tảng là Windows; còn mở việc chọn shell và sandbox trên Windows.
  - Không thêm code vào các thư mục dự trù cho tới khi có ADR mới mở lại phạm vi đó.

### ADR-023 — Provider do người dùng cấu hình và chọn; bỏ `data_policy` · Accepted

- **Bối cảnh:** OQ-01 hỏi code và dữ liệu repo có được gửi tới API cloud không, vLLM bắt buộc hay tuỳ chọn. Khuyến nghị cũ là khai báo `data_policy` trong cấu hình từng dự án để registry lọc model.
- **Quyết định (2026-11-28, đóng OQ-01):**
  - Agent chạy cục bộ.
  - Cấu hình là một danh sách provider, mỗi provider gồm `base_url`, `model`, `api_key`. Model local (ví dụ qua vLLM) chỉ là một provider trong danh sách.
  - Người dùng chọn provider, và qua đó kiểm soát việc gửi code ra ngoài.
  - Bỏ `data_policy`.
  - Giữ hai biện pháp: hiển thị provider đang dùng; mặc định bỏ qua file bí mật.
- **Hệ quả:**
  - Model Registry không còn lọc theo `data_policy` (`architecture/model-provider.md`, `design/contracts.md` §7, `architecture/security.md` §4.7).
  - Provider và model đang dùng phải hiện rõ cho người dùng: trong `status()` của Runtime, trong event `model_called` và khi bắt đầu session.
  - Tool đọc, liệt kê và tìm kiếm mặc định bỏ qua file bí mật theo danh sách mẫu cấu hình được (`architecture/security.md` §4.5).
- **Cập nhật 2026-11-28 (chủ dự án chấp nhận các đề xuất I-19, I-20, I-22 trong `dev/ISSUES.md`):**
  - Mỗi provider một `api_key` dạng tham chiếu `env:NAME`. Giá trị literal bị từ chối ở mọi lớp cấu hình (giữ quy tắc của security.md §4.5). Bổ sung bởi ADR-032: thêm tham chiếu `secret:NAME`, trỏ vào `~/.shiro/secrets.json`.
  - Mỗi provider có trường `adapter`: `openai_compatible` (mặc định), `anthropic` hoặc `gemini` (ADR-007), vì chỉ từ `base_url` không biết định dạng API.
  - Lệnh shell nhắc tới tên file bí mật thì Gate hỏi lại, và luật allow không ghi đè được; output của mọi lệnh luôn đi qua bước che secret (security.md §4.2, §4.5).

### ADR-024 — HTTP API: bind localhost, token bắt buộc, SSE, phê duyệt bằng POST · Accepted

- **Bối cảnh:** ADR-022 chọn HTTP API làm giao diện hiện tại; OQ-25 hỏi bind, xác thực và cách stream event. Đề xuất đơn giản hoá ban đầu (không token ở MVP) để lộ một rủi ro: chính process do agent chạy có thể gọi endpoint phê duyệt để tự duyệt hành động đang chờ (I-21 trong `dev/ISSUES.md`).
- **Quyết định (2026-11-28, đóng OQ-25):**
  - Bind `127.0.0.1`.
  - Bắt buộc token cho mọi endpoint. Token sinh mới mỗi lần khởi động, so sánh hằng thời gian, đăng ký với Redactor.
  - Process do agent chạy không được đọc được token: không truyền qua env của process con, không ghi vào workspace; nếu lưu ra file thì file nằm trong `~/.shiro/`, chỉ user hiện tại đọc được, và đường dẫn thuộc danh sách mẫu file bí mật.
  - Bắt buộc kiểm tra `Origin`/`Host` (chặn CSRF, DNS rebinding từ trình duyệt); không bật CORS.
  - SSE cho event; quyết định phê duyệt gửi bằng `POST` riêng.
- **Hệ quả:**
  - Bảng endpoint, cách phân phối token cụ thể và stack HTTP nằm trong đặc tả `design/http-api.md` (Step 003 của `docs/dev/`).
  - Tài liệu phải ghi rõ rủi ro còn lại: process cùng user cố ý đọc file token hoặc bộ nhớ của server. Sandbox (security.md §4.8) giảm thêm rủi ro này.

### ADR-025 — Cấu hình và state chỉ ở phía agent (`~/.shiro/`) · Accepted

- **Bối cảnh:** agent-runtime.md §4.3 có lớp cấu hình dự án `<repo>/.shiro/`, và state nằm ở `<repo>/.shiro/sessions/`. Repo đích có thể do người khác viết, nên lớp này cho repo tự đặt provider, quyền, thư mục plugin hay mẫu file bí mật (I-26 trong `dev/ISSUES.md`). Rà soát cho thấy không có mục nào thật sự cần nằm trong repo.
- **Quyết định (2026-11-28):**
  - Shiro không đọc cấu hình từ repo đích. Bỏ lớp `<repo>/.shiro/`. Thứ tự lớp còn: mặc định → `~/.shiro/` → biến môi trường → options của request.
  - Thiết lập riêng cho từng dự án, nếu cần, đặt ở phía agent trong `~/.shiro/` `[ĐỀ XUẤT về cách định danh dự án]`.
  - Thông tin của dự án (lệnh test, build, quy ước) lấy từ `AGENTS.md` (ADR-020). Shiro đọc nó như dữ liệu, không phải cấu hình; lệnh lấy từ đó vẫn phải qua Permission Gate.
  - State (event log, artifact, log, cache, memory) nằm ở `~/.shiro/`, không ghi vào repo đích.
- **Hệ quả:**
  - Không cần thêm gì vào `.gitignore` của repo đích.
  - Ngoại lệ là dữ liệu do git quản lý bên trong `.git` của repo: ref checkpoint `refs/shiro/checkpoints/...` (execution-engine.md §4.3) và metadata của worktree. Chúng không nằm trong cây làm việc, không bị commit và mặc định không bị push.
  - Team không chia sẻ cấu hình Shiro qua repo; thông tin dự án chia sẻ qua `AGENTS.md`.
  - I-26 không còn cần (không còn lớp cấu hình trong repo để chặn). OQ-18 thu hẹp: vị trí đã chốt, còn xác nhận tên (đã đóng bằng ADR-029).

### ADR-026 — Shell mặc định `powershell.exe` 5.1, Git Bash tuỳ chọn; sandbox giai đoạn đầu · Accepted

- **Bối cảnh:** OQ-04. ADR-022 đã chốt Windows native; đề xuất (c) là tool `shell` có profile, còn mở việc chọn `pwsh` 7 hay `powershell.exe` 5.1.
- **Quyết định (2026-11-28, đóng OQ-04):**
  - Tool `shell` có `profile`. Mặc định là `powershell`, chạy `powershell.exe` 5.1 có sẵn trên Windows, không phải cài thêm gì. Shiro không yêu cầu `pwsh` 7.
  - `git_bash` là profile tuỳ chọn (Git for Windows vốn đã cần cho git).
  - Mô tả tool nêu rõ shell đang dùng.
  - Sandbox giai đoạn đầu: xin phép trước lệnh (Permission Gate) + Job Object. Đây không phải cô lập thật. Nâng lên restricted token hoặc tài khoản riêng khi public.
- **Hệ quả:**
  - Mẫu lệnh phá huỷ, lệnh chỉ đọc và cú pháp trong prompt viết cho PowerShell 5.1. Bản 5.1 không có toán tử `&&`/`||`, toán tử ba ngôi hay `??`, nên prompt và mô tả tool phải nhắc model dùng `;` và `if ($?) { … }`.
  - Output của PowerShell 5.1 mặc định không phải UTF-8, nên process runner phải đặt encoding cho output (`[Console]::OutputEncoding`, `$OutputEncoding`) trước khi chạy lệnh.
  - Ghi đè đường dẫn executable vẫn để trong cấu hình người dùng, phòng máy đặc biệt.

### ADR-027 — Stack ưu tiên cho MVP: C#/.NET, PL/SQL Oracle, Python · Accepted

- **Bối cảnh:** OQ-05; cần chọn 2–3 stack cho eval nội bộ và skill.
- **Quyết định (2026-11-28, đóng OQ-05, theo đề xuất):**
  - Stack MVP: C#/.NET; PL/SQL Oracle (stack đặc thù của team); Python, dùng trước để kiểm chứng khung eval.
  - Hoãn: PostgreSQL, React/React Native, C++.
  - Danh sách eval và danh sách skill dùng chung ở MVP. Tách danh sách hoặc đổi stack bằng ADR mới.
- **Hệ quả:** eval v0, skill, `build_test`, `code_intel` và tool `database` (Oracle trước) ưu tiên ba stack này. Tool `browser` (kiểm thử UI) không có stack mục tiêu trong MVP vì React đang hoãn.

### ADR-028 — Chế độ tự chủ mặc định `ask`; UX phê duyệt · Accepted

- **Bối cảnh:** OQ-11.
- **Quyết định (2026-11-28, đóng OQ-11, theo đề xuất):**
  - Ba chế độ `plan`, `ask`, `auto` theo bảng ở security.md §4.3. Mặc định là `ask`.
  - UX phê duyệt theo security.md §4.4: duyệt một lần, duyệt mẫu cho cả phiên (không áp cho hành động `destructive`), từ chối kèm lý do; hết thời gian chờ thì `deny`.
  - Khi chạy không giám sát, mọi `ask` chuyển thành `blocked`.
  - Yêu cầu phê duyệt gửi qua SSE, quyết định gửi bằng `POST` (ADR-024).
- **Hệ quả:** security.md §4.3, §4.4 chuyển thành `[THỐNG NHẤT]`. Chuyển sang `auto` là lựa chọn rõ ràng của người dùng theo từng session hoặc trong cấu hình người dùng; repo không đổi được (ADR-025).

### ADR-029 — Tên package `shiro`, thư mục `~/.shiro/` · Accepted

- **Bối cảnh:** OQ-18; khuyến nghị dùng tên repo.
- **Quyết định (2026-11-28, đóng OQ-18, theo đề xuất):**
  - Package Python: `shiro`.
  - Thư mục cấu hình và state: `~/.shiro/` (vị trí theo ADR-025).
- **Hệ quả:** tên package giữ nguyên; bố cục thư mục theo ADR-030. Các tên dẫn xuất dùng cùng gốc: tiền tố biến môi trường `SHIRO_`, ref checkpoint `refs/shiro/…`, nhánh worktree `shiro/<session>/<job>`.

### ADR-030 — Bố cục repo: project Python đặt phẳng trong `python/` · Accepted

- **Bối cảnh:** chủ dự án chuyển khung code vào thư mục `python/` (2026-11-28) và chọn giữ dạng phẳng: nội dung package nằm thẳng trong `python/`, không có thư mục `shiro/` bên trong. Ở dạng này `import shiro` không chạy được nếu không khai ánh xạ. Thư mục con `platform/` còn che module chuẩn `platform` của Python mỗi khi `python/` nằm trên `sys.path` (ví dụ chạy `python -m pytest` trong `python/`), làm pytest và nhiều thư viện lỗi.
- **Quyết định (2026-11-28):**
  - Project Python nằm trong `python/`: `pyproject.toml`, `requirements.txt`, `requirements-dev.txt`, `README.md` (cài đặt, lệnh kiểm tra), `.gitignore` của project, venv `python/.venv`.
  - Bố cục phẳng: thư mục `python/` chính là package. Tên import vẫn là `shiro` (ADR-029), nhờ khai `package-dir = {"shiro" = "."}` cho setuptools; khi dev, package được cài ở chế độ editable. Mỗi package con mới phải thêm vào danh sách `packages` trong `pyproject.toml`.
  - Đổi `platform/` thành `platforms/`. Tên package con không được trùng tên module chuẩn của Python (`sys.stdlib_module_names`).
  - Test nằm trong `python/tests/`, không phải package con (không có `__init__.py`, không vào wheel). Bỏ test khung kiểm cấu trúc package của Step 014.
  - Python 3.15 là bản dùng lâu dài cho dev và CI; `requires-python = ">=3.15"`. Đóng I-17 trong `dev/ISSUES.md`.
  - Đường dẫn trong tài liệu tính từ gốc repo (`python/core/…`, `python/tests/…`). Lệnh chạy ở gốc repo, dùng Python của `python/.venv`. Tên module viết theo tên import (`shiro.core`, `shiro.platforms.windows`).
  - Công cụ dev viết bằng Python nhưng không thuộc package (`python/bench/`, `python/scripts/`) cũng nằm trong `python/`; chúng không có trong danh sách `packages` nên không vào wheel.
  - Gốc repo chỉ còn `docs/`, `python/`, `.github/` (CI, đường dẫn do GitHub quy định), một `README.md` ngắn và một `.gitignore` cho file dùng chung toàn repo (`.env*`, file IDE/OS, `.claude/settings.local.json`).
- **Hệ quả:**
  - Thư mục dự trù của ADR-022 nay là `python/interfaces/cli/` và `python/platforms/posix/`; lớp phụ thuộc hệ điều hành là `shiro.platforms`.
  - setuptools là build backend. Bản cài editable hiện dùng build isolation của pip; Step 015 ghim version và hash của setuptools cho CI rồi cài với `--no-build-isolation` (ADR-019).
  - Pytest không thêm `python/` vào `sys.path` và chạy với `--import-mode=importlib`, để không có hai bản của cùng một module (`core` và `shiro.core`).

### ADR-031 — JSON cho cấu hình, manifest và artifact có cấu trúc · Accepted

- **Bối cảnh:** OQ-09 hỏi chọn YAML, TOML hay JSON. Giao diện (client của HTTP API) cần đọc và ghi cấu hình, kể cả thêm hoặc sửa API key trong lúc Shiro đang chạy.
- **Quyết định (2026-11-28, đóng OQ-09):**
  - Một định dạng chung là JSON (UTF-8, phần mở rộng `.json`) cho cấu hình (`~/.shiro/config.json`, thiết lập theo dự án), manifest (tool group, team, workflow, agent) và artifact có cấu trúc.
  - Đọc và ghi bằng module `json` của thư viện chuẩn, không thêm dependency (ADR-019). Validate bằng JSON Schema (Step 016).
  - Shiro ghi file cấu hình bằng cách ghi file tạm rồi đổi tên, để giao diện không làm hỏng file đang dùng. File sai cú pháp thì báo lỗi kèm dòng và cột, không chạy tiếp với cấu hình hỏng.
- **Hệ quả:**
  - File JSON không có comment: mô tả từng khoá nằm trong JSON Schema và tài liệu cấu hình (Step 090).
  - Ví dụ trong contracts.md bản 0.1 viết dạng YAML cho dễ đọc; contracts v1 (Step 010) chuyển sang JSON.
  - `SKILL.md` theo chuẩn Agent Skills (ADR-016) giữ frontmatter của chuẩn đó, không thuộc phạm vi ADR này.
  - Không chọn TOML vì thư viện chuẩn chỉ đọc được (`tomllib`), giao diện muốn ghi phải thêm gói; không chọn YAML vì phải thêm gói.

### ADR-032 — Bố cục `~/.shiro/`; API key trong `secrets.json`; không khoá vào một hệ điều hành · Accepted

- **Bối cảnh:** giao diện cần thêm, sửa API key trong lúc Shiro đang chạy. Biến môi trường (`env:NAME`) chỉ được nạp lúc khởi động và giao diện không ghi được. Chủ dự án không dùng cơ chế chỉ có trên một hệ điều hành (ví dụ Windows Credential Manager).
- **Quyết định (2026-11-28, bổ sung ADR-023 và ADR-025):**
  - Bố cục thư mục phía agent (vị trí theo ADR-025, tên theo ADR-029):

    ```
    ~/.shiro/
    ├── config.json              # cấu hình người dùng; giao diện sửa được
    ├── secrets.json             # API key; chỉ user hiện tại đọc, ghi được
    ├── projects/<dự án>/        # thiết lập riêng theo dự án
    ├── sessions/<session_id>/   # event log và artifacts/ của từng phiên
    ├── cache/<dự án>/
    ├── memory/<dự án>/
    ├── worktrees/<session>/<job>/
    └── logs/
    ```

  - `api_key` của provider nhận một trong hai tham chiếu: `env:NAME` (biến môi trường) hoặc `secret:NAME` (khoá `NAME` trong `~/.shiro/secrets.json`). Giá trị literal vẫn bị từ chối trong mọi file cấu hình (ADR-023).
  - `secrets.json` là một object JSON `{tên: key}`. Giao diện thêm, sửa, xoá key qua HTTP API (token theo ADR-024); Shiro ghi file tạm rồi đổi tên. Shiro đọc lại file mỗi lần cần key, nên thay đổi có hiệu lực ngay, không cần khởi động lại.
  - Không API nào trả key về, chỉ trả tên và trạng thái đã đặt hay chưa. Nội dung request đặt key không ghi vào log hay event; mọi key được đăng ký với Redactor.
  - Chỉ user hiện tại đọc, ghi được `secrets.json`. Cách đặt quyền khác nhau theo hệ điều hành nên nằm trong `shiro.platforms` (ACL trên Windows; `chmod 600` khi có POSIX).
  - `secrets.json` và file token của HTTP API (nếu có) thuộc danh sách mẫu file bí mật: tool bỏ qua, Gate hỏi lại khi lệnh nhắc tới tên file (ADR-023).
  - Không dùng cơ chế chỉ có trên một hệ điều hành (Credential Manager, DPAPI, Keychain…) cho các tính năng của lõi. Phần phụ thuộc hệ điều hành chỉ nằm sau interface trung lập của `shiro.platforms` (ADR-022).
- **Hệ quả:**
  - Key nằm trong file dạng chữ thường. Rủi ro còn lại: process cùng user cố ý đọc file, giống rủi ro của token (I-21 trong `dev/ISSUES.md`); giảm bằng Gate, Redactor và sandbox (Step 087).
  - Có thể thêm sau một kiểu lưu mã hoá bằng mật khẩu nhập lúc khởi động (cần gói `cryptography`) mà không đổi `config.json` hay giao diện.
  - Đặc tả endpoint quản lý key thuộc Step 003; đọc tham chiếu ở Step 018 và 026; endpoint ở Step 040; test bảo mật ở Step 043.