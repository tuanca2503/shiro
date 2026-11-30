# Step 046 – Nghiên cứu T9: ranh giới mở rộng và tin cậy plugin; chốt OQ-15

> **Giai đoạn:** B — Plugin hoá và nhóm công việc · **Khối:** P3 — Tool System & Skills · **Phân loại:** Core · **Ánh xạ:** P3-10; T9; OQ-15, OQ-13; ADR-006, ADR-016; [ISSUES I-08](../ISSUES.md#i-08); [security](../../architecture/security.md) §4.6; [agent-runtime](../../architecture/agent-runtime.md) §4.4; ADR-036
> **Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả) · **Cập nhật:** 2026-11-30

## 1. Objective

Trả lời có căn cứ ba câu hỏi mà plugin loader, runtime MCP, skill và Hook Bus cần trước khi viết code: mỗi cơ chế mở rộng (skill, MCP, hook, plugin) dùng cho việc gì và ranh giới nằm ở đâu; Shiro tin một plugin dựa trên cái gì; client MCP dùng SDK Python chính thức hay client JSON-RPC tối thiểu. Đầu ra: `docs/research/t9-extension.md`, ADR đóng OQ-15, ADR chọn client MCP và khuyến nghị cho OQ-13.

## 2. Description

[landscape](../../research/landscape.md) §3 xếp T9 trước Phase 3, đối tượng là Claude Code, chuẩn Agent Skills, Goose và Cline SDK. [reference-systems](../../research/reference-systems.md) §1 đã ghi bài học của Claude Code: mỗi cơ chế mở rộng có một vai trò riêng, chỉ nạp mô tả lúc khởi động. Phía Shiro, [security](../../architecture/security.md) §4.6 mới đề xuất "chỉ nạp từ thư mục đã cấu hình, MCP khai báo tường minh, ghi version và cảnh báo khi đổi"; OQ-15 khuyến nghị allowlist đường dẫn + ghim version cho MVP. [tool-system](../../architecture/tool-system.md) §6 ghi dùng MCP Python SDK chính thức, trong khi gói này có thể kéo nhiều dependency, trái ADR-019 ([ISSUES I-08](../ISSUES.md#i-08)).

Step này chỉ nghiên cứu và chốt quyết định. Không viết code trong `python/`.

**Trong phạm vi:**
- Bảng so sánh 4 hệ thống theo 7 câu hỏi (Task 2).
- Bảng ranh giới các loại plugin của Shiro, nhất quán ADR-006 và ADR-016.
- Cấu trúc thư mục, tên file manifest, nguồn plugin và thứ tự ưu tiên.
- Cơ chế tin cậy cho plugin, hook và skill (OQ-15): allowlist, ghim version và digest, cảnh báo khi đổi, ký số.
- Đo dependency của MCP SDK; prototype client tối thiểu; ADR chọn client.
- Khuyến nghị OQ-13 (stdio hay cả HTTP).

**Ngoài phạm vi:**
- Hiện thực loader và kiểm tin cậy: [Step 047](STEP_047_plugin_loader.md).
- Đóng OQ-13 và hiện thực MCP: [Step 049](STEP_049_mcp_runtime.md).
- Ký số plugin: chỉ đánh giá; nếu ADR chọn thì cần Step chèn riêng.

## 3. Tasks

1. Đọc nguồn: landscape §3–§4, reference-systems §1, [skills-system](../../architecture/skills-system.md) §4, tool-system §4.4 và §9, agent-runtime §4.4, §4.7, §9, security §4.6. Với mỗi hệ thống ngoài, ghi ngày tra cứu và version tài liệu (landscape cảnh báo số liệu có thể đã đổi).
2. Với Claude Code, Agent Skills, Goose, Cline SDK, trả lời: (a) cấu trúc thư mục plugin và tên file manifest; (b) cách khai báo loại plugin; (c) nơi tìm plugin và thứ tự ưu tiên giữa các nguồn (đi kèm sản phẩm, người dùng, dự án, tổ chức); (d) phân quyền theo nguồn: plugin đi theo repo có được nạp mặc định không, có hỏi người không; (e) cơ chế tin cậy: allowlist thư mục, xác nhận lần đầu, ký số; (f) ghim version/hash và hành vi khi plugin đổi (cảnh báo, chặn, hỏi lại); (g) cách đưa mô tả tool/skill vào context và cách xử lý nội dung không tin cậy. Mỗi ô ghi nguồn (URL + ngày) hoặc "không tìm thấy".
3. Lập bảng ranh giới cho Shiro gồm 7 loại: skill, tool group `python`, tool group `mcp`, hook, team, workflow, provider. Cột: dùng cho; ai kích hoạt; chạy ở đâu (trong process, ngoài process, chỉ văn bản); có hiệu ứng không; đi qua Permission Gate thế nào; nguồn tin cậy. Không tạo giao thức plugin thứ ba (ADR-006); không biến chức năng runtime thành skill (ADR-016). Điểm khác tài liệu hiện có ghi `[ĐỀ XUẤT]`.
4. Đề xuất cấu trúc thư mục: một plugin một thư mục; tên file manifest (JSON theo ADR-031); giá trị `kind` cho từng loại; ngoại lệ cho skill theo chuẩn Agent Skills (thư mục có `SKILL.md`, không cần manifest Shiro); vị trí mặc định từng nguồn (`python/plugins/tool_group/`, `python/plugins/skill/`, `~/.shiro/plugins/`); khoá cấu hình `plugins.dirs` chỉ ở cấu hình phía agent (`~/.shiro/` hoặc biến môi trường; Step 018 cấm options của request ghi đè; ADR-025 bỏ lớp cấu hình trong repo).
5. So sánh phương án tin cậy cho OQ-15: (a) allowlist thư mục; (b) allowlist + ghim version và digest sha256 trong file do Shiro quản lý; (c) ký số. Tiêu chí: chống plugin bị sửa lén, chống plugin đi kèm repo lạ, chi phí vận hành, số dependency (ADR-019), trải nghiệm khi cập nhật plugin. Kết luận phải nêu đủ 6 điểm: (1) nguồn được phép: chỉ thư mục builtin của Shiro và `plugins.dirs` trong cấu hình người dùng `~/.shiro/`; theo ADR-025 Shiro không đọc cấu hình từ repo đích, nên repo không thêm được thư mục plugin, hook hay skill; (2) digest tính trên file nào và bỏ thư mục nào (`__pycache__`, `bin/`, `obj/`, `node_modules/`); (3) bản ghim lưu ở đâu trong `~/.shiro/`, định dạng gì; (4) digest hoặc version đổi thì cảnh báo và vẫn nạp, hay không nạp cho tới khi người dùng xác nhận; (5) áp dụng cho hook; (6) áp dụng cho skill.
6. Đo dependency của MCP Python SDK: trong venv tạm ngoài repo, chạy `python -m pip install --dry-run --ignore-installed --report t9-mcp-sdk.json mcp==<version mới nhất>`. Đếm số gói, liệt kê tên + version, đánh dấu gói có wheel biên dịch. Ghi version SDK, ngày đo, version Python. Không cài vào `python/.venv` của dự án.
7. Viết prototype client tối thiểu trong `python/scripts/research/t9/` (chỉ stdlib, ngoài `python/`): JSON-RPC 2.0 qua stdio, `initialize` → `notifications/initialized` → `tools/list` (có `cursor`) → `tools/call`, timeout từng request, đóng server. Chạy với một MCP server giả viết bằng Python; nếu có thì thêm một server tham chiếu đã ghim version. Ghi số dòng code, version giao thức MCP, lỗi đã gặp.
8. So sánh SDK với client tối thiểu theo: số gói kéo theo, tính năng Phase 3 cần (chỉ stdio, chỉ tools), chi phí theo kịp version giao thức, rủi ro supply chain, khả năng kiểm thử trên Windows. Ghi kết luận thành ADR mới (số kế tiếp trong decisions.md), kèm điều kiện xem lại (khi cần HTTP transport, resources, sampling).
9. Ghi khuyến nghị OQ-13 và lý do vào `t9-extension.md`. Không đóng OQ-13 ở đây.
10. Viết `docs/research/t9-extension.md` theo bố cục ở mục 4. Chủ dự án duyệt mục 5 và mục 6; sau đó viết ADR đóng OQ-15 (số kế tiếp trong decisions.md) và ghi "Đóng bởi ADR-xxx" vào OQ-15 trong open-questions.md.
11. Cập nhật tài liệu theo hai ADR (ADR trước, tài liệu sau): security.md §4.6; agent-runtime.md §4.4 và §9; tool-system.md §6 (nếu không dùng SDK); skills-system.md §9; trạng thái I-08 trong ISSUES.md.

## 4. Technical Requirements

**Bố cục `docs/research/t9-extension.md`:** 1. Phạm vi và nguồn; 2. Bảng so sánh 4 hệ thống; 3. Ranh giới cơ chế mở rộng trong Shiro; 4. Cấu trúc thư mục và manifest; 5. Tin cậy plugin, hook và skill; 6. Client MCP (số đo, prototype, kết luận); 7. Khuyến nghị OQ-13; 8. Hệ quả cho Step 047–052 và 056; 9. Rủi ro và câu hỏi còn mở.

**Yêu cầu nội dung:**
- Tách rõ "hệ thống khác làm gì" và "đề xuất cho Shiro". Mỗi kết luận có nguồn hoặc số đo.
- ADR đóng OQ-15 phải đủ cụ thể để Step 047 viết test: danh sách nguồn, quy tắc ưu tiên, cách tính digest, nơi lưu bản ghim, hành vi khi đổi, quy tắc cho nguồn dự án.
- ADR client MCP ghi danh sách gói kéo theo (nếu chọn SDK) hoặc danh sách thao tác giao thức tự hiện thực (nếu chọn client tối thiểu).

**Ràng buộc:**
- Chỉ Windows native (ADR-022). Không thêm dependency vào `python/requirements*.txt` ở Step này.
- Prototype chỉ dùng stdlib, nằm ngoài `python/`, xoá hoặc giữ trong `python/scripts/research/t9/` có README nói rõ "không phải code sản phẩm".

**Bảo mật:**
- Không chạy MCP server tải từ nguồn không ghim version. Server tham chiếu (nếu dùng) chạy trong thư mục tạm, env tối thiểu.
- Ghi rõ trong tài liệu: mô tả tool trả về từ MCP server là dữ liệu không tin cậy, không bao giờ được vào L0–L2.

## 5. Dependencies

**Step phụ thuộc:** Không có.

**Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả).

**Quyết định cần có:** Không bắt buộc. ADR-025 (cấu hình và state chỉ ở `~/.shiro/`) là ràng buộc đầu vào, không phải câu hỏi nghiên cứu. Ví dụ manifest viết bằng JSON (ADR-031).

**Công cụ / môi trường:** Windows; Python và pip ≥22.2 (cho `--report`) trong venv tạm; mạng để tra cứu tài liệu và chạy `pip --dry-run`.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Tài liệu | `docs/research/t9-extension.md` | Báo cáo nghiên cứu T9 theo bố cục mục 4 |
| ADR | `docs/design/decisions.md` | ADR đóng OQ-15; ADR chọn client MCP |
| Tài liệu | `docs/open-questions.md` | OQ-15 đóng; OQ-13 có khuyến nghị |
| Script | `python/scripts/research/t9/` | Prototype client tối thiểu, server giả, file `--report` của pip |
| Tài liệu | `docs/architecture/security.md`, `agent-runtime.md`, `tool-system.md`, `skills-system.md`; `docs/dev/ISSUES.md` | Cập nhật theo ADR |

## 7. Acceptance Criteria

- [ ] AC1. `docs/research/t9-extension.md` có đủ 9 mục ở mục 4; bảng so sánh có 4 hệ thống × 7 câu hỏi (a)–(g), mỗi ô có nguồn kèm ngày hoặc ghi "không tìm thấy".
- [ ] AC2. Bảng ranh giới có đủ 7 loại plugin với 6 cột ở Task 3; người review xác nhận không mâu thuẫn ADR-006, ADR-016 và ghi tên vào nhật ký mục 9.
- [ ] AC3. Mục 6 của báo cáo có version SDK, ngày đo, số gói kéo theo và danh sách tên + version lấy từ file `--report` (lưu trong `python/scripts/research/t9/`); prototype chạy đủ `initialize` → `tools/list` → `tools/call` với server giả, lệnh và output ghi trong báo cáo.
- [ ] AC4. decisions.md có ADR mới đóng OQ-15, trạng thái Accepted sau khi chủ dự án duyệt, nêu đủ 6 điểm ở Task 5; open-questions.md ghi OQ-15 "Đóng bởi ADR-xxx".
- [ ] AC5. decisions.md có ADR mới chọn client MCP, có lý do theo ADR-019 và điều kiện xem lại; I-08 trong ISSUES.md đổi trạng thái và trỏ tới ADR này.
- [ ] AC6. OQ-13 có khuyến nghị kèm lý do trong báo cáo và vẫn ở trạng thái mở.
- [ ] AC7. Các tài liệu ở Task 11 đã cập nhật: nếu ADR chọn client tối thiểu thì `grep "MCP Python SDK chính thức" docs/architecture` không còn kết quả; `git diff --stat` của Step không chạm `python/` và `python/requirements*.txt`.

## 8. Testing

- **Unit:** không có code sản phẩm.
- **Kiểm tra prototype:** chạy client với server giả: liệt kê tool, gọi một tool thành công, gọi tool lỗi (`isError`), server treo (timeout), server thoát giữa chừng (lỗi được báo, không treo client).
- **Lệnh:** `python -m pip install --dry-run --ignore-installed --report t9-mcp-sdk.json mcp==<version>` trong venv tạm; `python python/scripts/research/t9/<client>.py`; nếu script kiểm tra tài liệu của Step 015 đã có thì chạy để kiểm link và số ADR/OQ.
- **Kiểm tra thủ công:** chủ dự án đọc mục 5–6 của báo cáo trước khi ADR chuyển Accepted.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn B, khối P3 |
