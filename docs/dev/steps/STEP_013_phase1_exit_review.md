# Step 013 – Rà soát điều kiện M1 và nâng tài liệu lên v1

> **Giai đoạn:** D — Evals · **Khối:** P1 — Research & Architecture · **Phân loại:** Core · **Ánh xạ:** M1; [roadmap.md](../../planning/roadmap.md) Phase 1, Milestones; [task-breakdown](../../planning/task-breakdown.md) Phase 2; [ISSUES I-04](../ISSUES.md#i-04), [I-13](../ISSUES.md#i-13); ADR-036
> **Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Mỗi điều kiện chuyển Phase 1 được đối chiếu với bằng chứng kiểm chứng được, ghi trong bảng điều kiện M1. Tài liệu đã chốt có header v1. roadmap.md và [PROGRESS.md](../PROGRESS.md) phản ánh M1. Theo ADR-036, Step này không còn là cổng của giai đoạn nào; nếu thiếu điều kiện, điều kiện thiếu và Step chịu trách nhiệm được ghi rõ.

## 2. Description

**Theo ADR-036:** Step 006 (nghiên cứu context và repo lớn) ở giai đoạn E; điều kiện M1 không cần kết quả T4.

Trước ADR-036, Step này là cổng của mọi Step P2; nay các Step đó thuộc giai đoạn A–C và làm trước. Step này rà lại điều kiện M1 sau khi đã có nghiên cứu và baseline ở giai đoạn D. Điều kiện chuyển phase lấy từ [roadmap](../../planning/roadmap.md) Phase 1: OQ-01..05 đã đóng; ADR-005 và ADR-010 có trạng thái cuối; có số baseline trên eval v0; OQ-08, OQ-09 và OQ-25 đã đóng. Đầu ra của Phase 1 theo roadmap: tài liệu v1, contracts.md v1, eval v0, báo cáo baseline.

Hiện trạng ngày 2026-11-28: OQ-01..05, 11, 18, 25 đã đóng (ADR-005, 010, 023, 024, 026, 027, 028, 029); ADR-005 và ADR-010 `Accepted`. OQ-09 đã đóng bằng ADR-031 (2026-11-28). Còn thiếu: OQ-08 ([Step 004](STEP_004_research_agent_loop_state.md)), baseline ([Step 012](STEP_012_baseline_and_thresholds.md)); OQ-12 (Step 012) và ADR stack HTTP ([Step 003](STEP_003_http_api_design.md)) là tiền đề bổ sung. Step 001 và Step 002 đã `COMPLETED`. [ISSUES I-21](../ISSUES.md#i-21) đã xử lý bằng token (ADR-024); I-19, I-20, I-22 đã chốt trong ADR-023; I-26 không còn cần nhờ ADR-025. Cột "Hiện trạng" của bảng M1 (mục 4) ghi lại điểm xuất phát này; khi làm Step, điền cột bằng chứng theo thực tế lúc kiểm.

Kế hoạch bổ sung các điều kiện mà các Step P2 cần trực tiếp: OQ-11, OQ-12, OQ-18 đã đóng (OQ-11 và OQ-18 đã đạt ngày 2026-11-28; còn OQ-12 ở Step 012); roadmap có ngưỡng định lượng (I-13); stack HTTP đã chọn bằng ADR của Step 003. Chủ dự án có thể miễn từng điều kiện bổ sung, có ghi lý do (Task 4). Step này chỉ kiểm, đổi header và cập nhật trạng thái. Nó không làm thay phần việc còn thiếu của Step khác và không sửa nội dung quyết định.

**Trong phạm vi:**
- Bảng điều kiện M1 có bằng chứng; xác nhận 12 Step phụ thuộc đã `COMPLETED`.
- Nâng header tài liệu đã chốt lên v1; cập nhật roadmap.md, PROGRESS.md, cột "Phụ thuộc" P2 của task-breakdown (I-04), trạng thái các mục ISSUES đã xử lý trong Phase 1.

**Ngoài phạm vi:**
- Hoàn thành phần còn thiếu của Step 001–012: Step đó tự làm.
- Viết ADR mới hoặc đổi quyết định: thuộc Step sở hữu OQ tương ứng.

## 3. Tasks

1. Xác nhận 12 Step phụ thuộc (001–012) đều `COMPLETED`, có bằng chứng ở mục 9 của từng file Step và khớp với PROGRESS.md. Step nào chưa đạt thì ghi vào bảng điều kiện, không tự làm thay.
2. Điền cột "Bằng chứng" và "Kết quả" của bảng điều kiện M1 (mục 4) cho từng dòng: ID ADR và trạng thái, hash commit, đường dẫn báo cáo, lệnh đã chạy và kết quả; kết quả đạt / không đạt.
3. Kiểm điều kiện của roadmap bằng lệnh:
   - `git grep -n -E "^\| OQ-(0[1-5]|08|09|25) .*\*\*Đã chốt" -- docs/open-questions.md` → đủ 8 dòng, mỗi dòng có ID ADR.
   - Bảng đầu [decisions.md](../../design/decisions.md): ADR-005 và ADR-010 không còn `Proposed`.
   - Báo cáo baseline v0 tồn tại, có số cho cả 2 model trên version bộ task eval v0.
   - `docs/design/http-api.md` của Step 003 khớp ADR-024: mọi endpoint bắt buộc token, có cách sinh và phân phối token, có mục "Giới hạn đã biết" (I-21).
4. Kiểm điều kiện bổ sung của kế hoạch: OQ-12 có "**Đã chốt**" và xác nhận lại dòng OQ-11 (ADR-028), OQ-18 (ADR-029) vẫn có "**Đã chốt**"; roadmap.md có ngưỡng định lượng P2–P3 và ngưỡng tương đối P4–P6; contracts.md có header v1 và nhật ký Step 010 ghi chủ dự án đã duyệt; decisions.md có ADR `Accepted` chọn stack HTTP (Step 003). Thiếu điều kiện bổ sung thì ghi lại; **chủ dự án** quyết định có đóng M1 hay không, và quyết định đó được ghi vào nhật ký mục 9 kèm lý do.
5. Nếu có điều kiện chưa đạt: ghi điều kiện thiếu, Step chịu trách nhiệm và việc cần làm. Để Step này ở `IN_PROGRESS` nếu điều kiện thiếu thuộc một Step đang làm; ở `BLOCKED` nếu trở ngại nằm ngoài đồ thị phụ thuộc (ví dụ quyết định của chủ dự án bị treo), ghi lý do và điều kiện gỡ ([README](../README.md) §3). Không đánh dấu M1 đạt.
6. Nâng tài liệu lên v1 theo tiêu chí ở mục 4: tài liệu đạt tiêu chí đổi header từ "Draft 0.1 · …" thành "v1 · <ngày>"; [docs/README.md](../../README.md) đổi "Phiên bản 0.1 (draft)" và "Giai đoạn: Phase 1 — Research & Architecture" cho đúng. Tài liệu chưa đạt giữ version cũ; ghi lý do trong bảng tài liệu ở mục 9.
7. Liệt kê các ADR còn `Proposed` mà Phase 2 dựa vào (ví dụ ADR-007, ADR-008, ADR-015, ADR-017 phần cơ chế, ADR-019) để chủ dự án chọn: chấp nhận cùng M1, hoặc giữ `Proposed` kèm Step sẽ chốt `[ĐỀ XUẤT]`. Ghi kết quả vào nhật ký.
8. Cập nhật task-breakdown.md: cột "Phụ thuộc" của bảng Phase 2 khớp [DEPENDENCIES](../DEPENDENCIES.md) §6 (I-04), hoặc thay bằng một dòng dẫn tới DEPENDENCIES.md nếu không chép lại.
9. Cập nhật roadmap.md: bảng Milestones ghi ngày đạt M1 kèm link tới file Step này.
10. Cập nhật PROGRESS.md: trạng thái Step 013 và bằng chứng; nhật ký §6. Cập nhật cột "Trạng thái" trong [ISSUES.md](../ISSUES.md) cho các mục xử lý trong Phase 1 (I-01, I-02, I-04, I-09, I-12, I-13, I-15, I-23), theo kết quả thật của Step tương ứng; xác nhận I-19, I-20, I-21, I-22, I-26 vẫn khớp ADR-023, ADR-024, ADR-025.

## 4. Technical Requirements

**Bảng điều kiện M1** (cột "Bằng chứng" và "Kết quả" điền khi làm; bản đã điền ghi vào mục 9):

| # | Điều kiện | Nguồn | Hiện trạng 2026-11-28 | Bằng chứng cần có | Step chịu trách nhiệm |
|---|---|---|---|---|---|
| 1 | OQ-01..OQ-05 đã đóng | roadmap P1 | Cả 5 đã chốt (ADR-023, ADR-005, ADR-010, ADR-026, ADR-027) | 5 dòng OQ có "**Đã chốt**"; ADR `Accepted` (OQ-04: ADR-022 + ADR-026) | 002 |
| 2 | ADR-005, ADR-010 có trạng thái cuối | roadmap P1 | Cả hai `Accepted` | `Accepted` hoặc `Superseded bởi …` ở bảng đầu và tiêu đề mục chi tiết | 002 |
| 3 | Có eval v0 | roadmap P1 (đầu ra) | Chưa có | 20–30 task, version, held-out; `docs/testing/eval-v0.md` | 011 |
| 4 | Có số baseline trên eval v0 | roadmap P1 | Chưa có | Báo cáo baseline v0: 2 model × ≥3 lần, version bộ task | 012 |
| 5 | OQ-08, OQ-09, OQ-25 đã đóng | roadmap P1 | OQ-08 mở; OQ-09 đã chốt (ADR-031); OQ-25 đã chốt (ADR-024; I-21 đã xử lý bằng token) | "**Đã chốt**" + ADR `Accepted` cho OQ-08 (OQ-09 đã có ADR-031); ADR-024 cho OQ-25 (đã có) | 004, 010 |
| 6 | contracts.md v1 đã duyệt | roadmap P1 (đầu ra) | Draft 0.1 (§7 đã sửa theo ADR-023) | Header v1; nhật ký Step 010 có ngày duyệt | 010 |
| 7 | OQ-11, OQ-12, OQ-18 đã đóng | kế hoạch (bổ sung, chủ dự án có thể miễn) | OQ-11 đã chốt (ADR-028); OQ-18 đã chốt (ADR-025, ADR-029); OQ-12 mở | "**Đã chốt**" + ADR `Accepted` | 002 (xong), 012 |
| 8 | Ngưỡng P2–P3 định lượng, P4–P6 tương đối | [I-13](../ISSUES.md#i-13) (bổ sung, chủ dự án có thể miễn) | Chưa có | roadmap.md, mỗi ngưỡng dẫn số liệu nguồn | 012 |
| 9 | Stack HTTP đã chọn; đặc tả HTTP khớp ADR-024 | kế hoạch (bổ sung, chủ dự án có thể miễn) | Chưa chọn; chưa có `http-api.md` | ADR `Accepted` có danh sách gói kéo theo; `docs/design/http-api.md` | 003 |
| 10 | Step 001–012 `COMPLETED` | [DEPENDENCIES](../DEPENDENCIES.md) §7 | 001, 002 `COMPLETED`; còn lại `NOT_STARTED` | Mục 9 của từng file Step; PROGRESS.md khớp | 001–012 |

**Tiêu chí "đã chốt" để một tài liệu lên v1:**
- Không còn nhãn `[CHƯA QUYẾT · OQ-xx]` hay `[ĐỀ XUẤT · OQ-xx]` của các OQ chặn Phase 2: OQ-01..05, 08, 09, 11, 12, 18, 25.
- Mọi `[ĐỀ XUẤT]` còn lại hoặc không chặn Phase 2, hoặc có OQ hay Step xử lý được ghi kèm.
- Ví dụ cấu hình và manifest viết bằng JSON (ADR-031).

**Quy tắc:**
- Điều kiện chỉ được đánh "đạt" khi có bằng chứng kiểm chứng được ([README](../README.md) §3). Cột "Hiện trạng" không phải bằng chứng.
- Không sửa nội dung quyết định; chỉ đổi header, trạng thái và các bảng theo dõi.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 001 – Rà soát nhất quán bộ tài liệu planning (P1-01)](STEP_001_docs_reconciliation.md): bộ tài liệu planning đã rà soát nhất quán, mâu thuẫn đã sửa, phần chưa rõ đã thành OQ hoặc mục ISSUES (`COMPLETED`, commit f9d5576) (điều kiện 10).
- [Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)](STEP_002_owner_decisions.md): ADR đóng OQ-01..05, 11, 18 (ADR-023, 005, 010, 026, 027, 028, 029) và trạng thái cuối ADR-005, ADR-010 — đã `COMPLETED` (điều kiện 1, 2, 7, 10).
- [Step 003 – Thiết kế HTTP API v0 và chọn stack HTTP](STEP_003_http_api_design.md): đặc tả HTTP API theo ADR-024 (token bắt buộc, cách phân phối token), ADR chọn stack HTTP (điều kiện 9).
- [Step 004 – Nghiên cứu T1: vòng lặp agent và state; chốt OQ-08](STEP_004_research_agent_loop_state.md): ADR đóng OQ-08 (điều kiện 5).
- [Step 005 – Nghiên cứu T3: giao diện tool và định dạng edit](STEP_005_research_tool_interface_edit.md): báo cáo T3 và đề xuất OQ-06 (điều kiện 10).
- [Step 007 – Nghiên cứu T6: bảo mật và sandbox trên Windows](STEP_007_research_security_windows.md): báo cáo T6, security.md cập nhật (điều kiện 10).
- [Step 008 – Nghiên cứu T7: khả năng gọi tool của các model dự kiến](STEP_008_research_provider_tool_calling.md): báo cáo T7 và dữ liệu hồ sơ provider (điều kiện 10).
- [Step 009 – Nghiên cứu T2: phương pháp đánh giá và cách chạy eval trên Windows](STEP_009_research_evaluation_method.md): phương pháp eval, format task, kết luận I-01/I-02 (điều kiện 3, 4, 10).
- [Step 010 – Contracts v1 và schema cấu hình (P1-10)](STEP_010_contracts_v1_config_format.md): contracts.md v1 đã duyệt (điều kiện 6); OQ-09 đã đóng bằng ADR-031 (điều kiện 5).
- [Step 011 – Xây eval v0: bộ task nội bộ (P1-08)](STEP_011_eval_v0_dataset.md): bộ task eval v0 và tài liệu mô tả (điều kiện 3).
- [Step 012 – Baseline mini-swe-agent, ngưỡng chuyển phase và giá trị mặc định (P1-09, P1-11)](STEP_012_baseline_and_thresholds.md): báo cáo baseline, ngưỡng trong roadmap, ADR đóng OQ-12 (điều kiện 4, 7, 8).

**Phụ thuộc đã cắt (ADR-036):** Step 006: Step 006 (nghiên cứu context và repo lớn) ở giai đoạn E; điều kiện M1 không cần kết quả T4.

**Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md).

**Quyết định cần có:** Toàn bộ quyết định ở bảng điều kiện M1; chủ dự án quyết định về các ADR `Proposed` còn lại (Task 7) và về việc mở cổng nếu thiếu điều kiện bổ sung (Task 4).

**Công cụ / môi trường:** git; quyền đọc repo eval private để xác nhận bộ task và log baseline tồn tại.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Tài liệu | `docs/dev/steps/STEP_013_phase1_exit_review.md` | Mục 9: bảng điều kiện M1 đã điền, bảng tài liệu và version |
| Tài liệu | Các file trong `docs/` (trừ `docs/dev/`) | Header v1 cho tài liệu đạt tiêu chí |
| Tài liệu | `docs/planning/roadmap.md`, `docs/planning/task-breakdown.md` | M1 đạt; cột "Phụ thuộc" P2 |
| Tài liệu | `docs/dev/PROGRESS.md`, `docs/dev/ISSUES.md` | Trạng thái Step 013, Step P2 sẵn sàng, trạng thái các mục ISSUES của Phase 1 |

## 7. Acceptance Criteria

- [ ] AC1. Bảng điều kiện M1 có đủ 10 dòng, mỗi dòng có bằng chứng kiểm chứng được và kết quả; bản đã điền nằm ở mục 9 của file này.
- [ ] AC2. Cả 10 điều kiện đạt (hoặc chủ dự án quyết định đóng M1 khi thiếu điều kiện bổ sung 7–9, có dòng nhật ký ghi quyết định và lý do).
- [ ] AC3. `git grep -n -E "^\| OQ-(0[1-5]|08|09|11|12|18|25) .*\*\*Đã chốt" -- docs/open-questions.md` → đủ 11 dòng: OQ-01, 02, 03, 04, 05, 08, 09, 11, 12, 18, 25.
- [ ] AC4. Bảng đầu decisions.md: ADR-005 và ADR-010 không ở trạng thái `Proposed`, ADR-024 `Accepted`; `docs/design/http-api.md` khớp ADR-024 (token mọi endpoint, cách phân phối token, mục "Giới hạn đã biết").
- [ ] AC5. Mục 9 có bảng liệt kê mọi tài liệu trong `docs/` (trừ `docs/dev/`) với version sau Step này; tài liệu giữ version cũ có lý do; tài liệu lên v1 đạt tiêu chí ở mục 4.
- [ ] AC6. roadmap.md ghi M1 đạt (ngày, link file Step này); task-breakdown.md P2 khớp DEPENDENCIES.md §6; các mục ISSUES liệt kê ở Task 10 có trạng thái mới đúng thực tế.
- [ ] AC7. PROGRESS.md: Step 013 `COMPLETED` với bằng chứng; bảng §5 khớp mục 9 của các file Step 001–013.

## 8. Testing

- **Unit / Integration:** Không áp dụng (Step kiểm tra milestone).
- **Lệnh:** lệnh `git grep` ở AC3; `git grep -n -E "OQ-(0[1-5]|08|09|11|12|18|25)( \(c\))?\]" -- docs/architecture docs/design docs/planning docs/testing` → rỗng; `git grep -n "Draft 0.1" -- docs/README.md docs/open-questions.md docs/architecture docs/design docs/planning docs/research docs/testing` → chỉ còn ở tài liệu được ghi lý do giữ version cũ. Nếu script `python/scripts/check_docs.py` của Step 015 đã có, chạy và ghi kết quả.
- **Kiểm tra thủ công:** đọc dòng "Quyết định cần có" của Step 016, 018, 019, 028, 030, 040 và xác nhận mỗi quyết định được nêu đã có ADR `Accepted`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn D, khối P1; đổi tên Step; Bỏ phụ thuộc Step 006 |
