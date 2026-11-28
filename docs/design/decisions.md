# Nhật ký quyết định kiến trúc (ADR)

> Cập nhật 2026-11-28. `Accepted` = THỐNG NHẤT · `Proposed` = ĐỀ XUẤT · `Superseded` = bị thay thế.

| ID | Quyết định | Trạng thái |
|---|---|---|
| ADR-001 | Tự viết lõi, không xây trên SDK có sẵn | Accepted |
| ADR-002 | Dùng nội bộ; giao diện CLI | Accepted (nội bộ) / Superseded bởi ADR-022 (giao diện) |
| ADR-003 | Python cho giai đoạn dựng khung; hợp đồng plugin trung lập ngôn ngữ | Accepted (Python) / Proposed (hợp đồng) |
| ADR-004 | Tool là plugin độc lập; lõi chỉ nạp metadata; khám phá theo tầng | Accepted |
| ADR-005 | Giao thức khám phá: meta-tool cố định + tool pinned | Proposed (OQ-02) |
| ADR-006 | Hai runtime plugin: Python trong process và MCP | Proposed |
| ADR-007 | Tự viết adapter provider mỏng; không dùng thư viện gộp | Proposed |
| ADR-008 | Model Registry dạng cấu hình làm cơ sở chọn model | Proposed |
| ADR-009 | Đa tác nhân phân cấp; team là plugin; người dùng chỉ định team | Accepted |
| ADR-010 | Agent là đơn vị duy nhất; giao việc là một tool | Proposed (OQ-03) |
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

### ADR-005 — Meta-tool cố định + tool pinned · Proposed

- **Bối cảnh:** Với Anthropic, sửa tool definitions làm mất toàn bộ prompt cache. Mỗi tầng khám phá tốn thêm một lượt gọi model.
- **Phương án:**
  - A: danh sách tool cố định; schema trả về dưới dạng tool result.
  - B: chèn schema vào danh sách tools.
- **Khuyến nghị:** A, kèm 5–7 tool pinned. Adapter có thể ánh xạ sang cơ chế native của provider khi có.
- **Hệ quả:** Lõi phải tự validate tham số của `tool_call`.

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

### ADR-010 — Agent là đơn vị duy nhất · Proposed

- **Phương án:**
  - Cứng hoá 3 tầng PM/team/worker trong lõi.
  - Một khái niệm agent duy nhất; giao việc là tool `delegate`.
- **Khuyến nghị:** phương án sau. Lõi nhỏ hơn, hình dạng tổ chức hoàn toàn do plugin quyết định, và cấp 0 chỉ đơn giản là một agent không có `delegate`.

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
- **Hệ quả:**
  - Thay phần "giao diện CLI" của ADR-002.
  - Runtime API không phụ thuộc transport. HTTP chỉ là một lớp bọc mỏng; không đặt logic nghiệp vụ trong lớp HTTP. CLI sau này là một client nữa của cùng tập thao tác.
  - Mọi thao tác phụ thuộc hệ điều hành (shell, kill cây process, đường dẫn, encoding) đi qua lớp `platform/`. Lõi không gọi API riêng của Windows trực tiếp.
  - HTTP API mở thêm bề mặt tấn công và cần chốt cách stream event: OQ-25.
  - OQ-04 được thu hẹp: nền tảng là Windows; còn mở việc chọn shell và sandbox trên Windows.
  - Không thêm code vào các thư mục dự trù cho tới khi có ADR mới mở lại phạm vi đó.