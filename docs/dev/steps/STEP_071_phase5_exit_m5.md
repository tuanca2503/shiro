# Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)

> **Giai đoạn:** E — Nâng cao · **Khối:** P5 — Testing & Self-Correction · **Phân loại:** Core · **Ánh xạ:** M5; [roadmap](../../planning/roadmap.md) Phase 5; [benchmark](../../testing/benchmark-and-metrics.md) §5–§6; ADR-036
> **Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có báo cáo M5 chứng minh bằng số đo: regression rate và repeated-fix rate (tỷ lệ lặp lại cách sửa đã thất bại) giảm so với Phase 4, và no-progress stop accuracy đã được đo. Mỗi điều kiện của khối P5 có bằng chứng; đạt hết thì cổng khối P6 mở.

## 2. Description

Roadmap Phase 5: mục tiêu "tự sửa lỗi hiệu quả và biết lúc dừng"; điều kiện chuyển phase là regression rate và tỷ lệ lặp lại cách sửa đã thất bại giảm so với Phase 4. Định nghĩa chỉ số ở benchmark §5; ngưỡng dạng tương đối đặt ở Step 012 ([ISSUES I-13](../ISSUES.md#i-13)).

Phase 4 chưa ghi `attempt_recorded` (có từ Step 066), nên repeated-fix rate của Phase 4 phải tính lại: áp hàm chữ ký của Step 066 lên `failures[]` trong `verdict_recorded` của event log M4 đã giữ lại ở Step 064, với `diff_hash` tính từ diff giữa các lần verify. Nếu event log M4 không đủ, chạy lại cấu hình M4 trên commit hiện tại với các tính năng Phase 5 tắt bằng cấu hình (baseline/regression gate, failure memory, no-progress, `tests_selected`, review).

**Trong phạm vi:** chạy eval cấu hình M5; tính lại chỉ số Phase 4; đo no-progress stop accuracy; bảng điều kiện; báo cáo M5; cập nhật tài liệu tiến độ.

**Ngoài phạm vi:** sửa tính năng khi không đạt — mở lại Step 065–070 liên quan và ghi lý do.

## 3. Tasks

1. Xác nhận Step 065–070 đều `COMPLETED` và có bằng chứng.
2. Chạy toàn bộ eval bằng eval runner (Step 044) với cấu hình M5 (mọi tính năng Phase 5 bật theo mặc định đã chốt; review theo cấu hình mặc định của Step 069). Cùng model, ngân sách, chế độ tự chủ như M4; mỗi cấu hình ≥3 lần; ghi commit, version registry, provider đang dùng.
3. Tính cho M5 và cho Phase 4 (Task 4): regression rate (tỷ lệ task làm hỏng test vốn pass, đo bằng test ẩn), repeated-fix rate (định nghĩa của Step 066), task success rate, false completion rate, human intervention rate, thời gian và chi phí mỗi task thành công.
4. Phase 4: tính lại từ event log M4 theo §2; ghi rõ cách tính (từ log hay chạy lại) và giới hạn của nó trong báo cáo.
5. No-progress stop accuracy `[ĐỀ XUẤT]`: với mỗi lần dừng `no_progress` trong các lần chạy M5 (hoặc mẫu ngẫu nhiên có seed nếu quá nhiều), chạy lại cùng task từ cùng event log với phát hiện no-progress tắt, giới hạn bằng ngân sách còn lại của lần chạy gốc. Lần dừng là đúng nếu lần chạy tiếp không đạt test ẩn; sai nếu đạt. Accuracy = số lần dừng đúng / số lần dừng được kiểm. Báo cáo cả số lần dừng và số mẫu.
6. Ghi thêm số liệu phụ của Phase 5: thời gian tiết kiệm và tỷ lệ bỏ sót của `tests_selected` (Step 067), tỷ lệ phát hiện đúng / báo nhầm của review (Step 069), số skill được giữ và gỡ (Step 070), số lần escalate và số job `blocked` được phản hồi rồi hoàn thành (Step 068).
7. Điền bảng điều kiện ở mục 7 vào báo cáo M5, mỗi dòng có số liệu và đường dẫn bằng chứng.
8. Đạt hết: cập nhật roadmap.md (Phase 5 đã xong), PROGRESS.md, DEVELOPMENT_PLAN.md §2. Không đạt: ghi điều kiện trượt, nguyên nhân, Step cần mở lại; giữ Step này `IN_PROGRESS`.

## 4. Technical Requirements

- Báo cáo tách cột "tự đo" và "bên thứ ba công bố" (benchmark §6); mọi số tự đo có trung bình, khoảng dao động và số lần chạy.
- Kết luận "giảm" chỉ khi chênh lệch vượt khoảng dao động và đạt ngưỡng tương đối của Step 012.
- So sánh với Phase 4 dùng cùng tập task, model và ngân sách; task được thêm sau M4 chỉ tính khi có số đối chứng của cấu hình Phase 4.
- Không chép code nội bộ vào báo cáo trong repo này ([ISSUES I-12](../ISSUES.md#i-12)).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 044 – Chỉ số từ event log và eval runner](STEP_044_metrics_eval_runner.md): eval runner, chỉ số, session report.
- [Step 065 – Baseline gate, regression gate và test flaky](STEP_065_baseline_regression_gates.md): baseline, gate `regression`, xử lý flaky.
- [Step 066 – Chữ ký lỗi, failure memory và phát hiện không tiến triển](STEP_066_failure_memory_no_progress.md): chữ ký lỗi, `attempt_recorded`, repeated-fix rate, dừng `no_progress`.
- [Step 067 – Gate tests_selected: chọn test liên quan](STEP_067_test_selection.md): chọn test và số đo thời gian/bỏ sót.
- [Step 068 – Luồng escalate và phản hồi của người](STEP_068_escalation_flow.md): báo cáo escalate, phản hồi cho job `blocked`.
- [Step 069 – Gate review tư vấn (needs_attention)](STEP_069_review_gate.md): gate review và số đo phát hiện đúng/báo nhầm.
- [Step 070 – Thư viện skill v1 theo lỗi eval](STEP_070_skill_library_v1.md): thư viện skill đã đo trước/sau.

**Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md).

**Quyết định cần có:** ngưỡng tương đối cho P5 (Step 012); chấp nhận cách đo no-progress stop accuracy ở Task 5 `[ĐỀ XUẤT]`.

**Công cụ / môi trường:** Windows; model thật cùng cấu hình M4; event log M4 đã giữ lại (Step 064); ngân sách cho eval × ≥3 lần và các lần chạy kiểm ở Task 5.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Báo cáo | Báo cáo M5 (theo quy ước báo cáo của Step 044) | Số liệu, bảng điều kiện, cách tính lại Phase 4, no-progress stop accuracy |
| Script | Script tính lại chỉ số Phase 4 từ event log (trong `python/bench/`) | Chạy lại được, cho cùng kết quả |
| Tài liệu | `docs/planning/roadmap.md`, `docs/dev/PROGRESS.md`, `docs/dev/DEVELOPMENT_PLAN.md` | Cập nhật khi đạt |

## 7. Acceptance Criteria

| Điều kiện (roadmap Phase 5) | Cách đo | Bằng chứng |
|---|---|---|
| Tính năng Phase 5 đã có: baseline và regression gate, failure memory, phát hiện không tiến triển, chọn test liên quan, xử lý test flaky, luồng escalate | Step 065–068 `COMPLETED` (cùng Step 069, 070) | Dòng trạng thái của từng Step |
| Regression rate giảm so với Phase 4 | Task 3–4, cùng tập task, model, ngân sách, ≥3 lần | Bảng trong báo cáo M5 |
| Repeated-fix rate giảm so với Phase 4 | Định nghĩa Step 066; Phase 4 tính lại từ event log M4 | Bảng trong báo cáo M5 kèm cách tính |
| No-progress stop accuracy được đo (benchmark §5) | Task 5 | Mục riêng trong báo cáo M5 |

- [ ] AC1. Báo cáo M5 có đủ các dòng của bảng trên, mỗi dòng có số liệu (trung bình, khoảng dao động, số lần chạy) và đường dẫn bằng chứng.
- [ ] AC2. Regression rate của M5 thấp hơn Phase 4 vượt khoảng dao động và đạt ngưỡng tương đối của Step 012.
- [ ] AC3. Repeated-fix rate của M5 thấp hơn Phase 4 vượt khoảng dao động và đạt ngưỡng tương đối của Step 012; script tính lại Phase 4 chạy hai lần cho cùng kết quả.
- [ ] AC4. No-progress stop accuracy có giá trị, số lần dừng, số mẫu được kiểm và mô tả cách đo.
- [ ] AC5. False completion rate = 0 trên toàn eval M5.
- [ ] AC6. Đạt AC1–AC5 thì roadmap.md, PROGRESS.md và DEVELOPMENT_PLAN.md ghi Phase 5 hoàn thành, kèm đường dẫn báo cáo.

## 8. Testing

- **Eval:** toàn bộ eval theo giao thức benchmark §6 qua eval runner của Step 044; các lần chạy kiểm của Task 5.
- **Phân tích:** script tính lại Phase 4 và tính accuracy chạy trên event log thật; có unit test nhỏ với event log fixture (`python -m pytest python/tests/integration/bench -q`).
- **Lệnh:** theo hướng dẫn của eval runner Step 044; `python -m pytest python -q` pass trên commit dùng để đo.
- **Kiểm tra thủ công:** đọc 5 lần dừng `no_progress` bị đánh giá là sai, ghi nguyên nhân vào báo cáo.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P5; đổi tên Step |
