# Step 085 – Chạy Terminal-Bench 2.0 qua Harbor (tham khảo)

> **Giai đoạn:** E — Nâng cao · **Khối:** P7 — Benchmark & Optimization · **Phân loại:** Advanced · **Ánh xạ:** [roadmap](../../planning/roadmap.md) Phase 7; [benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §3; ADR-036
> **Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có số tham khảo của Shiro trên Terminal-Bench 2.0 chạy qua Harbor để so với agent khác, trong báo cáo tách cột "tự đo" và "bên thứ ba công bố". Step đang `BLOCKED` cho tới khi phạm vi cho phép chạy được.

## 2. Description

[benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §3: Terminal-Bench 2.0 gồm 89 tác vụ terminal thực tế, chạy qua Harbor, có hỗ trợ sẵn nhiều agent, dùng ở Phase 7. §2: eval nội bộ là thước đo chính; benchmark công khai chỉ để tham khảo; không suy diễn số liệu, tách số tự đo với số bên thứ ba.

**Vì sao BLOCKED:** theo hiểu biết hiện tại, Terminal-Bench/Harbor chạy task trong môi trường Linux (container), trong khi ADR-022 giới hạn Shiro ở Windows native ([ISSUES I-01](../ISSUES.md#i-01)). Phương án của I-01: (a) runner riêng trên Windows với format tương thích Harbor — không chạy được Terminal-Bench; (b) Windows container; (c) ADR mới mở phạm vi Linux chỉ cho mục đích eval.

**Điều kiện gỡ:** có ADR mở phạm vi (ví dụ cho phép chạy Shiro trong môi trường Linux chỉ cho eval — phương án (c) — hoặc chọn (b)), hoặc Step 009 kết luận có cách chạy khác. Khi gỡ, thêm dòng nhật ký chuyển về `NOT_STARTED` kèm số ADR hoặc kết luận của Step 009.

**Trong phạm vi (khi đã gỡ):**
- Adapter cho Harbor gọi Shiro; chạy toàn bộ task; báo cáo.

**Ngoài phạm vi:**
- Sửa lõi để chạy trên Linux ngoài đúng phạm vi ADR gỡ chặn cho phép.
- Dùng kết quả Terminal-Bench làm điều kiện chuyển phase.

## 3. Tasks

1. Kiểm điều kiện gỡ: có ADR mở phạm vi hoặc kết luận của Step 009. Chưa có → giữ `BLOCKED`, không làm các task sau.
2. Đọc tài liệu Harbor và Terminal-Bench 2.0 tại thời điểm làm (version, cách đăng ký agent, cách chấm); ghi version ghim vào báo cáo; kiểm lại các giả định của I-01.
3. Dựng môi trường đúng phạm vi ADR (ví dụ máy hoặc VM Linux chỉ dùng cho eval). Không thêm code vào `python/platforms/posix/` hay `python/interfaces/cli/` trừ khi ADR mở lại tường minh (hai thư mục này chỉ có `README.md`, kiểm bằng `git ls-files`).
4. Viết adapter trong `python/bench/terminal_bench/` `[ĐỀ XUẤT]`: Harbor gọi Shiro qua HTTP API (không qua CLI, ADR-022), chuyển mô tả task thành request, thu kết quả; cấu hình (provider và model theo ADR-023, ngân sách, chế độ tự chủ) ghi đầy đủ.
5. Chạy toàn bộ task ≥3 lần (benchmark §6) với cùng model của một agent tham chiếu có số công bố (nếu có); ghi đủ cấu hình.
6. Báo cáo `docs/testing/reports/terminal-bench.md` (quy ước của [docs/dev/README.md](../README.md) §7): bảng tách cột "tự đo" và "bên thứ ba công bố" (nguồn, ngày); phân loại lỗi. Kết quả máy của Harbor ở `python/bench/results/`.

## 4. Technical Requirements

**Hành vi:**
- Adapter chỉ dùng thao tác công khai của Runtime qua HTTP API; không có lối riêng vào lõi.
- Mỗi lần chạy ghi: commit Shiro, version Harbor và Terminal-Bench, provider/model, ngân sách, chế độ tự chủ, môi trường chạy.

**Bảo mật:**
- Chỉ gửi code và dữ liệu của task benchmark công khai tới provider; không dùng repo nội bộ trong môi trường này.
- Môi trường eval tách khỏi máy dev. Adapter là client của HTTP API nên dùng token như mọi client (ADR-024, [ISSUES I-21](../ISSUES.md#i-21)); token không nằm trong môi trường hay thư mục của task benchmark.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 009 – Nghiên cứu T2: phương pháp đánh giá và cách chạy eval trên Windows](STEP_009_research_evaluation_method.md): kết luận về cách chạy Harbor/Terminal-Bench khi Shiro chỉ chạy trên Windows; format task tương thích Harbor.
- [Step 084 – Eval nội bộ v1](STEP_084_eval_v1.md): eval runner và giao thức đo đã ổn định trên eval v1 để so sánh cùng cấu hình.

**Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md).

**Quyết định cần có:** ADR mở phạm vi cho eval (phương án (b) hoặc (c) của [ISSUES I-01](../ISSUES.md#i-01)), hoặc kết luận khác của Step 009.

**Công cụ / môi trường:** môi trường theo ADR gỡ chặn (Linux hoặc Windows container); Harbor và Terminal-Bench 2.0 ghim version; provider có model thật; ngân sách cho 89 task × ≥3 lần.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Code | `python/bench/terminal_bench/` | Adapter Harbor → HTTP API của Shiro (chỉ khi đã gỡ chặn) |
| Báo cáo | `docs/testing/reports/terminal-bench.md` | Cột tự đo / bên thứ ba, cấu hình, phân loại lỗi |
| Kết quả máy | `python/bench/results/` | Output của Harbor cho từng lần chạy |

## 7. Acceptance Criteria

- [ ] AC1. Nhật ký Step có dòng chuyển trạng thái dẫn chiếu ADR hoặc kết luận của Step 009 đã gỡ chặn.
- [ ] AC2. Adapter gọi Shiro chỉ qua HTTP API; `git ls-files python/interfaces/cli python/platforms/posix` chỉ có `README.md` (thư mục dự trù không có code mới) trừ khi ADR mở lại tường minh.
- [ ] AC3. Báo cáo có kết quả toàn bộ task × ≥3 lần, trung bình kèm khoảng dao động, cấu hình đầy đủ theo mục 4.
- [ ] AC4. Báo cáo tách cột tự đo và bên thứ ba; mỗi số bên thứ ba có nguồn và ngày công bố.
- [ ] AC5. Code adapter qua `ruff check .` và `ruff format --check .`; test của adapter (`python -m pytest python/tests/unit/bench -q`) pass, không gọi model thật.

## 8. Testing

- **Unit:** chuyển mô tả task Harbor thành request; thu kết quả; xử lý timeout — với HTTP API giả.
- **Chạy thật:** toàn bộ task trong môi trường theo ADR, ≥3 lần.
- **Lệnh:** `python -m pytest python/tests/unit/bench -q`; `ruff check .`; lệnh Harbor ghi trong báo cáo.

## 9. Status

**Trạng thái:** BLOCKED

**Bằng chứng:** Bị chặn bởi phạm vi ADR-022 (chỉ Windows native) — Terminal-Bench/Harbor chạy task trong môi trường Linux (container) ([ISSUES I-01](../ISSUES.md#i-01)). Điều kiện gỡ: ADR mở phạm vi (ví dụ chạy Shiro trong môi trường Linux chỉ cho eval) hoặc Step 009 kết luận có cách chạy khác.

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-28 | BLOCKED | Bị chặn bởi ADR-022 (chỉ Windows); Terminal-Bench/Harbor cần môi trường Linux ([ISSUES I-01](../ISSUES.md#i-01)). Điều kiện gỡ: ADR mở phạm vi hoặc kết luận khác từ Step 009 |
| 2026-11-30 | BLOCKED | Theo ADR-036: giai đoạn E, khối P7 |
