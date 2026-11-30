# Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)

> **Giai đoạn:** E — Nâng cao · **Khối:** P4 — Coding Workflow · **Phân loại:** Core · **Ánh xạ:** M4; [roadmap](../../planning/roadmap.md) Phase 4; [benchmark](../../testing/benchmark-and-metrics.md) §4–§6; ADR-036
> **Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có báo cáo M4 chứng minh bằng số đo: Shiro cải thiện trên nhóm task nhiều file và task dài so với M2, và không mất mục tiêu sau khi nén context (kiểm bằng các task dài trong eval). Mỗi điều kiện của khối P4 có bằng chứng; đạt hết thì cổng khối P5 mở.

## 2. Description

Roadmap Phase 4 đặt đầu ra "cải thiện đo được trên nhóm task nhiều file và task dài" và điều kiện chuyển phase "không mất mục tiêu sau khi nén context". Ngưỡng cụ thể theo dạng tương đối đặt ở Step 012 ([ISSUES I-13](../ISSUES.md#i-13)); Step này không tự đặt ngưỡng. So sánh với M2 phải cùng model, cùng ngân sách, cùng tập task, mỗi cấu hình ≥3 lần (benchmark §2, §6).

**Trong phạm vi:** bổ sung task cho hai nhóm nếu thiếu; chạy toàn bộ eval; phân tích riêng hai nhóm; kiểm giữ mục tiêu sau nén; báo cáo M4; cập nhật tài liệu tiến độ.

**Ngoài phạm vi:** sửa tính năng khi điều kiện không đạt — mở lại Step liên quan (058–063) và ghi lý do.

## 3. Tasks

1. Xác nhận Step 058–063 đều `COMPLETED` và có bằng chứng; Step nào chưa xong thì dừng ở đây.
2. Kiểm số task nhãn "thay đổi nhiều file" và "tác vụ dài" trong eval v0 so với số tối thiểu đặt ở Step 012. Thiếu thì bổ sung task ở repo eval (snapshot, mô tả, test ẩn, nhãn), ghi lại ở repo eval ([ISSUES I-12](../ISSUES.md#i-12)), chạy lại cấu hình M2 trên các task mới để có số đối chứng cùng điều kiện.
3. Chạy toàn bộ eval bằng eval runner (Step 044) với cấu hình M4: workflow `small_task`, nén context bật theo ADR OQ-24, định dạng edit theo ADR OQ-06, `code_intel` theo ADR OQ-07. Cùng model, ngân sách, chế độ tự chủ như M2; mỗi cấu hình ≥3 lần; ghi commit Shiro, version registry, provider đang dùng.
4. Tính chỉ số (benchmark §5) cho toàn eval và riêng hai nhóm: task success rate, false completion rate, regression rate, token, chi phí mỗi task thành công, thời gian (trung vị, p90), tỷ lệ `context_exhausted`.
5. Kiểm giữ mục tiêu sau nén, trên các task dài có ít nhất một `context_compacted`:
   - Cấu trúc: trong event log, mọi request sau nén có L3 giống từng byte L3 trước nén (dùng kiểm tra của Step 060 trên log thật).
   - Kết quả: success rate của các lần chạy có nén so với cùng task chạy với ngưỡng nén cao (không nén) hoặc với M2; false completion = 0.
   - Đọc tay 5 bản tóm tắt ngẫu nhiên: mục tiêu và tiêu chí không bị diễn giải sai; ghi nhận xét vào báo cáo.
6. Giữ lại event log đã redact của mọi lần chạy M4 (theo quy ước lưu của Step 044, không chứa code nội bộ trong repo này). Step 071 dùng chúng để tính repeated-fix rate và regression rate của Phase 4 bằng chữ ký lỗi của Step 066.
7. Điền bảng điều kiện ở mục 7 vào báo cáo M4; mỗi dòng có số liệu và đường dẫn bằng chứng.
8. Đạt hết: cập nhật roadmap.md (Phase 4 đã xong), PROGRESS.md, DEVELOPMENT_PLAN.md §2. Không đạt: ghi điều kiện trượt, nguyên nhân, Step cần mở lại; giữ Step này `IN_PROGRESS`.

## 4. Technical Requirements

- Báo cáo tách cột "tự đo" và "bên thứ ba công bố" (benchmark §6); mọi số tự đo có trung bình và khoảng dao động.
- Phép so sánh "cải thiện" chỉ được kết luận khi chênh lệch vượt khoảng dao động và đạt ngưỡng tương đối của Step 012.
- Không chép code nội bộ vào báo cáo trong repo này; chỉ số tổng hợp và id task.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 044 – Chỉ số từ event log và eval runner](STEP_044_metrics_eval_runner.md): eval runner, chỉ số, session report.
- [Step 059 – Workflow engine và workflow small_task](STEP_059_workflow_engine_small_task.md): job gốc chạy qua `small_task`.
- [Step 060 – Nén context và handoff; chốt OQ-24](STEP_060_context_compaction.md): nén, `context_compacted`, kiểm L3 sau nén.
- [Step 061 – Thử nghiệm và chốt định dạng edit (OQ-06)](STEP_061_edit_format_final.md): định dạng edit đã chốt.
- [Step 062 – Tool group code_intel (OQ-07)](STEP_062_code_intel.md): `code_intel` theo phương án đã chốt.
- [Step 063 – Hoàn tác qua checkpoint và chính sách commit/push (OQ-22)](STEP_063_undo_and_commit_policy.md): hoàn tác qua checkpoint, chính sách commit/push.

**Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md).

**Quyết định cần có:** ngưỡng tương đối cho P4 (Step 012); ADR đóng OQ-06, OQ-07, OQ-22, OQ-24.

**Công cụ / môi trường:** Windows; model thật cùng cấu hình M2; ngân sách cho toàn eval × ≥3 lần.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Báo cáo | Báo cáo M4 (theo quy ước báo cáo của Step 044) | Số liệu, bảng điều kiện, phân tích hai nhóm task |
| Dữ liệu | Event log đã redact của các lần chạy M4 (nơi lưu theo Step 044) | Đầu vào cho Step 071 |
| Task eval | Repo eval (nếu bổ sung) | Task nhiều file / task dài mới |
| Tài liệu | `docs/planning/roadmap.md`, `docs/dev/PROGRESS.md`, `docs/dev/DEVELOPMENT_PLAN.md` | Cập nhật khi đạt |

## 7. Acceptance Criteria

| Điều kiện (roadmap Phase 4) | Cách đo | Bằng chứng |
|---|---|---|
| Tính năng Phase 4 đã có: artifact, `small_task`, edit đã chốt, `code_intel`, nén context, hoàn tác | Step 058–063 `COMPLETED` | Dòng trạng thái của từng Step |
| Cải thiện đo được trên nhóm task nhiều file | Success rate M4 so với M2, cùng model/ngân sách, ≥3 lần | Bảng trong báo cáo M4 |
| Cải thiện đo được trên nhóm task dài | Như trên, nhóm task dài | Bảng trong báo cáo M4 |
| Không mất mục tiêu sau khi nén context | Task 5: L3 giống byte sau nén; success rate có nén không thấp hơn không nén quá ngưỡng; false completion = 0 | Mục giữ mục tiêu trong báo cáo M4 |

- [ ] AC1. Báo cáo M4 có đủ các dòng của bảng trên, mỗi dòng có số liệu (trung bình, khoảng dao động, số lần chạy) và đường dẫn bằng chứng.
- [ ] AC2. Hai nhóm task có ít nhất số task tối thiểu đặt ở Step 012; danh sách id task ghi trong báo cáo.
- [ ] AC3. Success rate của mỗi nhóm cải thiện so với M2 vượt khoảng dao động và đạt ngưỡng tương đối của Step 012.
- [ ] AC4. Trong mọi lần chạy có nén: 0 request có L3 khác L3 trước nén; false completion rate = 0 trên toàn eval.
- [ ] AC5. Event log đã redact của các lần chạy M4 được lưu và đường dẫn ghi trong báo cáo.
- [ ] AC6. Đạt AC1–AC5 thì roadmap.md, PROGRESS.md và DEVELOPMENT_PLAN.md ghi Phase 4 hoàn thành, kèm đường dẫn báo cáo.

## 8. Testing

- **Eval:** toàn bộ eval theo giao thức benchmark §6 qua eval runner của Step 044.
- **Phân tích:** script tính chỉ số theo nhóm nhãn và kiểm L3 sau nén chạy trên event log thật; chạy lại hai lần cho cùng kết quả.
- **Lệnh:** theo hướng dẫn của eval runner Step 044; `python -m pytest python -q` pass trên commit dùng để đo.
- **Kiểm tra thủ công:** đọc 5 bản tóm tắt ngẫu nhiên (Task 5) và 5 lần chạy thất bại của mỗi nhóm.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P4; đổi tên Step |
