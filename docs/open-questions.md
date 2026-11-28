# Sổ đăng ký vấn đề chưa quyết định

> Cập nhật 2026-11-28. Mỗi mục được đóng lại bằng một ADR trong `design/decisions.md`.

## A. Cần chủ dự án trả lời trước Phase 2

| ID | Câu hỏi | Ảnh hưởng | Phương án | Khuyến nghị |
|---|---|---|---|---|
| OQ-01 | Code và dữ liệu repo có được gửi tới API cloud không? vLLM là bắt buộc hay tùy chọn? | Provider, Security, Eval | (a) Cloud được phép, vLLM tùy chọn; (b) chỉ vLLM; (c) quy định theo từng dự án | (c), mặc định (a); khai báo `data_policy` trong cấu hình dự án |
| OQ-02 | Xác nhận giao thức khám phá tool theo phương án A (ADR-005) | Tool, Provider, Context | A: meta-tool cố định; B: chèn schema vào danh sách tools | A, kèm nhóm tool lõi nạp sẵn |
| OQ-03 | Xác nhận nguyên tắc "agent là đơn vị duy nhất, giao việc là một tool" (ADR-010) | Core, Multi-Agent | ADR-010; hoặc cứng hoá 3 tầng PM/team/worker trong lõi | ADR-010 |
| OQ-04 | Nền tảng đã chốt là Windows native (ADR-022). Còn mở: shell mặc định là PowerShell hay Git Bash? Sandbox trên Windows dùng gì? | Execution, Security, Tool `shell` | (a) PowerShell; (b) Git Bash; (c) cả hai qua "shell profile" | Cần biết môi trường của team |
| OQ-05 | Stack nào ưu tiên cho eval nội bộ và skill: C#/.NET, PL/SQL Oracle, PostgreSQL, React/React Native, Python, C++? | Eval, Skills | — | Chọn 2–3 stack cho MVP |
| OQ-25 | Chi tiết HTTP API (ADR-022): địa chỉ bind, xác thực, stream event và phê duyệt bằng SSE, WebSocket hay long-poll? | Runtime, Security | Bind: chỉ localhost / cho phép mạng nội bộ. Xác thực: token cục bộ / không. Stream: SSE / WebSocket / long-poll | Chỉ bind `127.0.0.1`, bắt buộc token, kiểm tra `Origin`; SSE cho event, phê duyệt gửi bằng request riêng |

## B. Quyết định bằng nghiên cứu hoặc thử nghiệm (Phase 1–3)

| ID | Câu hỏi | Ảnh hưởng | Cách quyết định / khuyến nghị |
|---|---|---|---|
| OQ-06 | Định dạng sửa code: search/replace, unified patch hay ghi lại toàn file? | Tool `edit`, Eval | Nghiên cứu T3, thử trên eval với ≥2 model |
| OQ-07 | Cách hiểu repo lớn: repo map (tree-sitter), LSP, index/embedding hay chỉ grep? | Context, `code_intel` | Nghiên cứu T4. MVP dùng grep + đọc file theo dải dòng |
| OQ-08 | Lưu event log/state bằng JSONL hay SQLite? | Runtime | Prototype cả hai cho resume và truy vấn |
| OQ-09 | Định dạng cấu hình, manifest và artifact: YAML, TOML hay JSON? | Runtime, Plugin | Chọn một định dạng thống nhất cho config và manifest |
| OQ-10 | Memory dài hạn do agent tự ghi có thuộc MVP không? | Context & Memory | Khuyến nghị: ngoài MVP |
| OQ-11 | Chế độ tự chủ mặc định và UX phê duyệt qua HTTP API | Security, HTTP API | 3 chế độ đề xuất trong `security.md` |
| OQ-12 | Ngân sách và ngưỡng mặc định: token, chi phí, thời gian, số lượt, ngưỡng nén, ngưỡng không tiến triển | Runtime, Eval | Đặt sau khi có số liệu baseline |
| OQ-13 | MCP transport ban đầu: chỉ stdio hay cả HTTP? | Tool | Khuyến nghị stdio trước |
| OQ-14 | Số worker song song tối đa; xử lý rate limit theo provider | Multi-Agent, Provider | Cấu hình theo provider, mặc định 2–3 |
| OQ-15 | Cơ chế tin cậy cho plugin và skill: allowlist thư mục hay ký số? | Security | Allowlist đường dẫn + ghim version cho MVP |
| OQ-16 | Thứ tự ưu tiên khi chọn model cho một vai trò | Provider, Multi-Agent | Người dùng > dự án > team manifest > gợi ý từ registry |
| OQ-17 | Có hỗ trợ ACP/IDE sau này không? | Runtime API | Ngoài MVP; giữ lõi tách khỏi lớp giao diện (HTTP hiện tại, CLI sau này) |
| OQ-18 | Đặt tên package và thư mục state (`shiro`, `.shiro/`) | Toàn bộ | Đề xuất dùng tên repo |
| OQ-19 | Team phân tích và team review có quyền ghi không? | Security, Multi-Agent | Chỉ đọc, cộng quyền ghi vào thư mục artifact |
| OQ-20 | Ngôn ngữ dài hạn của lõi sau giai đoạn Python | Toàn bộ | Quyết định sau Phase 3 dựa trên số đo |
| OQ-21 | Cách merge kết quả worker (rebase/merge/squash); ai giải quyết conflict? | Execution, Multi-Agent | Manager nhóm giải quyết; không tự giải được thì escalate |
| OQ-22 | Agent có được tự commit/push không? | Execution, Security | Chỉ commit trên nhánh riêng của job; không push khi chưa có phê duyệt |
| OQ-23 | Có cần kênh nhắn tin trực tiếp giữa các agent không? | Multi-Agent | Không có trong MVP |
| OQ-24 | Model nào thực hiện tóm tắt khi nén context? | Context, Provider | Model nhỏ cùng provider; đo chất lượng trên eval |