# Sổ đăng ký vấn đề chưa quyết định

> Cập nhật 2026-11-28. Mỗi mục được đóng lại bằng một ADR trong `design/decisions.md`.

## A. Cần chủ dự án trả lời trước Phase 2

| ID | Câu hỏi | Ảnh hưởng | Phương án | Khuyến nghị |
|---|---|---|---|---|
| OQ-01 | Code và dữ liệu repo có được gửi tới API cloud không? vLLM là bắt buộc hay tùy chọn? | Provider, Security, Eval | (a) Cloud được phép, vLLM tùy chọn; (b) chỉ vLLM; (c) quy định theo từng dự án | **Đã chốt** (ADR-023): agent chạy cục bộ; cấu hình là danh sách provider (`base_url` + `model` + `api_key`), model local chỉ là một provider. Người dùng chọn provider để kiểm soát việc gửi code. Bỏ `data_policy`. Giữ: hiển thị provider đang dùng, mặc định bỏ qua file bí mật. |
| OQ-02 | Xác nhận giao thức khám phá tool theo phương án A (ADR-005) | Tool, Provider, Context | A: meta-tool cố định; B: chèn schema vào danh sách tools | **Đã chốt A** (ADR-005): meta-tool cố định + nhóm tool cơ bản nạp sẵn (đọc/ghi/sửa file, chạy lệnh, tìm kiếm). Theo dõi: nếu model local hay lỗi ở bước khám phá, cho phép nạp thêm tool trực tiếp theo từng provider. |
| OQ-03 | Xác nhận nguyên tắc "agent là đơn vị duy nhất, giao việc là một tool" (ADR-010) | Core, Multi-Agent | ADR-010; hoặc cứng hoá 3 tầng PM/team/worker trong lõi | **Đã chốt ADR-010**: agent là đơn vị duy nhất; giao việc là một tool (`delegate`). Không cứng hóa PM/team/worker trong lõi, chỉ cung cấp template cấu hình. Cần bổ sung: giới hạn độ sâu/số agent con, quy tắc truyền context, quyền hạn kế thừa. |
| OQ-04 | Nền tảng đã chốt là Windows native (ADR-022). Còn mở: shell mặc định là PowerShell hay Git Bash? Sandbox trên Windows dùng gì? | Execution, Security, Tool `shell` | (a) PowerShell; (b) Git Bash; (c) cả hai qua "shell profile" | **Đã chốt** (ADR-026): phương án (c). Tool `shell` có `profile`, mặc định `powershell.exe` 5.1 có sẵn trên Windows (không cài thêm gì), Git Bash tùy chọn; mô tả tool nêu rõ shell đang dùng. Sandbox giai đoạn đầu: xin phép trước lệnh + Job Object (không phải cô lập thật); nâng lên restricted token/tài khoản riêng khi public. |
| OQ-05 | Stack nào ưu tiên cho eval nội bộ và skill: C#/.NET, PL/SQL Oracle, PostgreSQL, React/React Native, Python, C++? | Eval, Skills | — | **Đã chốt** (ADR-027): C#/.NET, PL/SQL Oracle (stack đặc thù của team), Python (làm bài kiểm chứng khung eval). Hoãn: PostgreSQL, React/RN, C++. Danh sách eval và skill dùng chung ở MVP; tách hoặc đổi stack bằng ADR mới. |
| OQ-25 | Chi tiết HTTP API (ADR-022): địa chỉ bind, xác thực, stream event và phê duyệt bằng SSE, WebSocket hay long-poll? | Runtime, Security | Bind: chỉ localhost / cho phép mạng nội bộ. Xác thực: token cục bộ / không. Stream: SSE / WebSocket / long-poll | **Đã chốt** (ADR-024): bind `127.0.0.1`; SSE cho event, phê duyệt bằng `POST` riêng; **bắt buộc token** cho mọi endpoint (để process do agent chạy không tự duyệt được — I-21 trong `dev/ISSUES.md`); bắt buộc kiểm tra `Origin`/`Host` (chặn CSRF/DNS rebinding từ trình duyệt). Token không được để process do agent chạy đọc được: không truyền qua env của process con, không ghi vào workspace; cách phân phối token cho client nằm trong đặc tả HTTP API. Ghi rõ rủi ro còn lại: process cùng user cố ý đọc token. |

## B. Quyết định bằng nghiên cứu hoặc thử nghiệm (Phase 1–3)

| ID | Câu hỏi | Ảnh hưởng | Cách quyết định / khuyến nghị |
|---|---|---|---|
| OQ-06 | Định dạng sửa code: search/replace, unified patch hay ghi lại toàn file? | Tool `edit`, Eval | Nghiên cứu T3, thử trên eval với ≥2 model |
| OQ-07 | Cách hiểu repo lớn: repo map (tree-sitter), LSP, index/embedding hay chỉ grep? | Context, `code_intel` | Nghiên cứu T4. MVP dùng grep + đọc file theo dải dòng |
| OQ-08 | Lưu event log/state bằng JSONL hay SQLite? | Runtime | Prototype cả hai cho resume và truy vấn |
| OQ-09 | Định dạng cấu hình, manifest và artifact: YAML, TOML hay JSON? | Runtime, Plugin | **Đã chốt** (ADR-031): JSON cho cấu hình, manifest và artifact có cấu trúc; đọc ghi bằng module `json` của thư viện chuẩn |
| OQ-10 | Memory dài hạn do agent tự ghi có thuộc MVP không? | Context & Memory | Khuyến nghị: ngoài MVP |
| OQ-11 | Chế độ tự chủ mặc định và UX phê duyệt qua HTTP API | Security, HTTP API | **Đã chốt** (ADR-028): 3 chế độ `plan` / `ask` / `auto` như `security.md` §4.3, mặc định `ask`; UX phê duyệt theo §4.4, qua HTTP API (ADR-024) |
| OQ-12 | Ngân sách và ngưỡng mặc định: token, chi phí, thời gian, số lượt, ngưỡng nén, ngưỡng không tiến triển | Runtime, Eval | Đặt sau khi có số liệu baseline |
| OQ-13 | MCP transport ban đầu: chỉ stdio hay cả HTTP? | Tool | Khuyến nghị stdio trước |
| OQ-14 | Số worker song song tối đa; xử lý rate limit theo provider | Multi-Agent, Provider | Cấu hình theo provider, mặc định 2–3 |
| OQ-15 | Cơ chế tin cậy cho plugin và skill: allowlist thư mục hay ký số? | Security | Allowlist đường dẫn + ghim version cho MVP |
| OQ-16 | Thứ tự ưu tiên khi chọn model cho một vai trò | Provider, Multi-Agent | Người dùng trong phiên > cấu hình theo dự án của người dùng (trong `~/.shiro/`, ADR-025) > team manifest > gợi ý từ registry |
| OQ-17 | Có hỗ trợ ACP/IDE sau này không? | Runtime API | Ngoài MVP; giữ lõi tách khỏi lớp giao diện (HTTP hiện tại, CLI sau này) |
| OQ-18 | Đặt tên package và thư mục state (`shiro`, `.shiro/`) | Toàn bộ | **Đã chốt** (ADR-029): dùng tên repo — package Python `shiro`, thư mục cấu hình và state `~/.shiro/` (vị trí theo ADR-025). Tên sản phẩm "Shiro Harness" theo ADR-033; tên kỹ thuật giữ nguyên |
| OQ-19 | Team phân tích và team review có quyền ghi không? | Security, Multi-Agent | Chỉ đọc, cộng quyền ghi vào thư mục artifact |
| OQ-20 | Ngôn ngữ dài hạn của lõi sau giai đoạn Python | Toàn bộ | Quyết định sau Phase 3 dựa trên số đo |
| OQ-21 | Cách merge kết quả worker (rebase/merge/squash); ai giải quyết conflict? | Execution, Multi-Agent | Manager nhóm giải quyết; không tự giải được thì escalate |
| OQ-22 | Agent có được tự commit/push không? | Execution, Security | Chỉ commit trên nhánh riêng của job; không push khi chưa có phê duyệt |
| OQ-23 | Có cần kênh nhắn tin trực tiếp giữa các agent không? | Multi-Agent | Không có trong MVP |
| OQ-24 | Model nào thực hiện tóm tắt khi nén context? | Context, Provider | Model nhỏ cùng provider; đo chất lượng trên eval |