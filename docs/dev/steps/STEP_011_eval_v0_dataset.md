# Step 011 – Xây eval v0: bộ task nội bộ (P1-08)

> **Giai đoạn:** D — Evals · **Khối:** P1 — Research & Architecture · **Phân loại:** Core · **Ánh xạ:** P1-08, OQ-05 (ADR-027), ADR-018; ADR-023; [benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §2, §4, §7; [ISSUES I-12](../ISSUES.md#i-12); ADR-036
> **Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có bộ eval v0 gồm 20–30 task thật lấy từ repo nội bộ theo ba stack đã chốt ở ADR-027, đúng format task v0 của [Step 009](STEP_009_research_evaluation_method.md). Mỗi task có snapshot, mô tả công việc, test ẩn, tiêu chí, nhãn và lời giải tham chiếu, và đã được kiểm: test ẩn FAIL trên snapshot gốc, PASS trên lời giải, có log. Bộ task có tập held-out riêng, được lưu ở một repo private tách biệt; repo này chỉ có tài liệu mô tả ở mức tổng hợp.

## 2. Description

Eval nội bộ là thước đo chính của dự án; benchmark công khai chỉ để tham khảo ([benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §2). Task lấy từ repo không công khai để tránh nhiễm dữ liệu huấn luyện, và giữ riêng một tập held-out (§4). Task chứa code nội bộ, còn repo Shiro có remote GitHub, nên bộ task được lưu ở repo riêng private ([ISSUES I-12](../ISSUES.md#i-12)). Repo này chỉ chứa runner ([Step 044](STEP_044_metrics_eval_runner.md)), format task và báo cáo tổng hợp không có code nội bộ.

Stack đã chốt (ADR-027, [Step 002](STEP_002_owner_decisions.md)): C#/.NET, PL/SQL Oracle (stack đặc thù của team), Python (dùng trước để kiểm chứng khung eval); hoãn PostgreSQL, React/RN, C++. Danh sách stack của eval và của skill dùng chung ở MVP (ADR-027).

Mỗi task phải chạy và chấm được trên Windows native (ADR-022; phương án runner chốt ở Step 009). Theo ADR-023, người dùng chọn provider và qua đó quyết định code được gửi tới đâu; vì task chứa code nội bộ, chủ dự án xác nhận một lần những provider nào được dùng để chạy bộ task.

**Trong phạm vi:**
- Chọn repo nguồn và task ứng viên; tạo 20–30 task theo format Step 009; kiểm từng task; chọn tập held-out và tập smoke; version bộ task; tài liệu mô tả.

**Ngoài phạm vi:**
- Runner chạy Shiro trên eval: [Step 044](STEP_044_metrics_eval_runner.md). Chạy baseline: [Step 012](STEP_012_baseline_and_thresholds.md).
- Mở rộng lên ≥50 task và thêm stack đã hoãn (eval v1): [Step 084](STEP_084_eval_v1.md).

## 3. Tasks

1. Đọc ADR-027 (stack của task); đọc đặc tả format task v0, quy định giữ test ẩn và giao thức chạy của Step 009.
2. **Chủ dự án** tạo repo private riêng cho eval (tên đề xuất `shiro-eval` `[ĐỀ XUẤT]`) và cấp quyền; duyệt danh sách repo nội bộ được dùng làm nguồn; xác nhận danh sách provider được dùng để chạy bộ task (ADR-023). Ghi hai danh sách cùng ngày xác nhận vào `README.md` của repo eval.
3. Chọn task ứng viên từ lịch sử thật của các repo đã duyệt (commit sửa bug, PR feature nhỏ, refactor…). Mỗi ứng viên ghi: repo, commit gốc (trước thay đổi), commit lời giải, loại, stack.
4. Lập bảng phân bố mục tiêu trước khi tạo task:
   - Tổng 20–30 task; mỗi stack của ADR-027 (C#/.NET, PL/SQL Oracle, Python) có ≥5 task.
   - Mỗi loại trong 8 loại của benchmark §4 (sửa bug, feature nhỏ, refactor, viết test, thay đổi nhiều file, tác vụ dài, database, câu hỏi định vị code) có ≥2 task. Loại database là bắt buộc và lấy từ stack PL/SQL Oracle (PostgreSQL đang hoãn).
   - Có đủ ba mức độ khó; ≥3 task có nhãn song song hoá được (dùng ở Phase 6, benchmark §7).
5. Làm trước 3–5 task Python để kiểm chứng format, script kiểm (Task 8) và cách chấm; sửa format hoặc script nếu cần (ghi lại cho Step 009), rồi mới làm các stack còn lại.
6. Với mỗi task, tạo thư mục theo format của Step 009 gồm: snapshot (commit hoặc archive kèm hash); mô tả công việc viết như một yêu cầu thật của người dùng, không lộ lời giải; test ẩn (viết mới hoặc lấy từ commit lời giải), kiểm hành vi chứ không kiểm chi tiết cài đặt; tiêu chí; nhãn (`stack`, `type`, `difficulty`, `parallelizable`, `held_out`); lời giải tham chiếu (patch); lệnh dựng môi trường và lệnh chấm chạy được trên Windows.
7. Task "câu hỏi định vị code": đáp án là file hoặc symbol, chấm theo quy tắc của Step 009.
8. Kiểm từng task bằng một script trong repo eval `[ĐỀ XUẤT]`: dựng snapshot sạch → chạy test ẩn → phải FAIL; áp lời giải → chạy test ẩn → phải PASS; lặp 3 lần để phát hiện test flaky; quét snapshot theo mẫu file bí mật ([security](../../architecture/security.md) §4.5) → không có file khớp. Lưu log (lệnh, exit code, thời gian) trong repo eval. Task không đạt thì sửa hoặc loại.
9. Chọn tập held-out (đề xuất 20–30% số task `[ĐỀ XUẤT]`, giữ phân bố loại và stack) và tập smoke 5–10 task ([strategy](../../testing/strategy.md) §3) từ phần không thuộc held-out. Ghi hai danh sách trong repo eval. Gắn version cho bộ task (tag `eval-v0` hoặc trường version trong manifest của bộ task) để báo cáo baseline tham chiếu tới.
10. Viết tài liệu mô tả: `README.md` của repo eval (chi tiết từng task, quy tắc dùng held-out, danh sách provider được phép ở Task 2); trong repo này, `docs/testing/eval-v0.md` `[ĐỀ XUẤT]` chỉ gồm số liệu tổng hợp (số task theo loại, stack, độ khó; kích thước held-out và smoke; version; cách xin quyền truy cập; yêu cầu môi trường). Thêm link từ benchmark §4 và thêm file vào cây "Cấu trúc" của [docs/README.md](../../README.md).

## 4. Technical Requirements

**Mỗi task phải:**
- Có snapshot tái tạo được tất định (hash khớp) và không chứa file khớp mẫu bí mật.
- Có test ẩn tất định: không phụ thuộc mạng, thời gian thực hay thứ tự chạy.
- Chấm xong trong thời gian giới hạn ghi ở metadata (đề xuất ≤10 phút `[ĐỀ XUẤT]`).
- Dựng và chấm được trên Windows native với toolchain ghi trong metadata.

**Bảo mật và dữ liệu:**
- Không commit code nội bộ, log chấm hay đường dẫn máy vào repo này. Diff của Step trong repo này chỉ chạm `docs/`.
- Không đưa secret hay connection string thật vào task. Task database (PL/SQL Oracle) dùng DB Oracle cục bộ trên máy chấm, schema và dữ liệu tạo từ script của task; thông tin đăng nhập lấy từ biến môi trường của máy chấm, không ghi trong task `[ĐỀ XUẤT]`.
- Chỉ chạy bộ task với provider có trong danh sách đã xác nhận ở Task 2; ghi quy tắc này trong README repo eval.

**Chống nhiễm:**
- Tập held-out không được dùng khi tinh chỉnh prompt hay skill ([Step 041](STEP_041_default_agent_prompt.md), [Step 052](STEP_052_skills_system.md), [Step 070](STEP_070_skill_library_v1.md)); ghi quy tắc trong README repo eval.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)](STEP_002_owner_decisions.md): ADR-027 (đóng OQ-05: C#/.NET, PL/SQL Oracle, Python là stack của task, Python làm trước); ADR-023 (người dùng chọn provider nhận code của task).
- [Step 009 – Nghiên cứu T2: phương pháp đánh giá và cách chạy eval trên Windows](STEP_009_research_evaluation_method.md): format task v0, quy định giữ test ẩn, phương án runner trên Windows, giao thức chạy.

**Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md).

**Quyết định cần có:** ADR-027, ADR-023 (đã có, Step 002); phương án eval trên Windows (Step 009).

**Công cụ / môi trường:** quyền đọc repo nội bộ đã duyệt; repo private do chủ dự án tạo; toolchain của từng stack trên Windows: .NET SDK, Python, Oracle client (SQL*Plus hoặc SQLcl) và DB Oracle cục bộ cho task PL/SQL và database.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Dữ liệu | Repo private eval (ngoài repo này) | 20–30 task, script kiểm, log kiểm, danh sách held-out và smoke, `README.md` (gồm danh sách provider được phép), tag version |
| Tài liệu | `docs/testing/eval-v0.md` `[ĐỀ XUẤT]` | Mô tả tổng hợp, không chứa code nội bộ |
| Tài liệu | `docs/testing/benchmark-and-metrics.md`, `docs/README.md` | Link tới mô tả eval v0 |

## 7. Acceptance Criteria

- [ ] AC1. Repo eval có 20–30 task; mỗi task có đủ thành phần ở Task 6 và metadata hợp lệ theo format của Step 009.
- [ ] AC2. Bảng phân bố thực tế trong `docs/testing/eval-v0.md` đạt mọi mục tiêu ở Task 4.
- [ ] AC3. Mỗi task có log kiểm: test ẩn FAIL trên snapshot gốc và PASS trên lời giải, ổn định 3/3 lần; quét mẫu file bí mật không có kết quả.
- [ ] AC4. Có tập held-out chiếm 20–30% số task và tập smoke 5–10 task; hai tập không giao nhau.
- [ ] AC5. Bộ task có version hoặc tag; tài liệu mô tả ghi đúng version này.
- [ ] AC6. `README.md` của repo eval có danh sách repo nguồn và danh sách provider được phép chạy bộ task, kèm ngày chủ dự án xác nhận.
- [ ] AC7. Diff của Step trong repo này chỉ chạm `docs/` và không chứa đoạn code, tên file hay đường dẫn của repo nội bộ.

## 8. Testing

- **Unit / Integration:** script kiểm trong repo eval chạy trên toàn bộ task (ví dụ `python <script kiểm> --all` `[ĐỀ XUẤT]`) → mọi task báo FAIL trước và PASS sau, 3/3 lần, không có file bí mật.
- **Lệnh:** `git status --porcelain` trong repo này → chỉ có file dưới `docs/`.
- **Kiểm tra thủ công:** một người không tham gia tạo task chọn ngẫu nhiên 2 task, làm theo `README.md` của repo eval trên một máy Windows khác và lặp lại được kết quả FAIL/PASS.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn D, khối P1 |
