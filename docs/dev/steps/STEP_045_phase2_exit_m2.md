# Step 045 – Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2)

> **Giai đoạn:** D — Evals · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-15; M2; ADR-018; [roadmap](../../planning/roadmap.md) Phase 2; [benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §5–§6; [ISSUES I-02](../ISSUES.md#i-02), [I-13](../ISSUES.md#i-13), [I-16](../ISSUES.md#i-16); ADR-036
> **Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Chạy eval v0 với Shiro, so với baseline mini-swe-agent dùng cùng model, kiểm từng điều kiện chuyển Phase 2 của roadmap kèm bằng chứng, và phân tích lỗi theo loại làm đầu vào chọn skill (Step 070). Khi mọi điều kiện đạt, cổng giai đoạn E mở; khi không đạt, có danh sách việc sửa cụ thể và Step này không được đánh dấu `COMPLETED`.

## 2. Description

Điều kiện chuyển phase lấy từ [roadmap](../../planning/roadmap.md) Phase 2; ngưỡng định lượng do Step 012 đặt ([I-13](../ISSUES.md#i-13)). So sánh phải cùng model, cùng ngân sách, cùng tập task, chạy ≥ 3 lần mỗi cấu hình, báo cáo tách "tự đo" và "bên thứ ba" (benchmark §2, §6). Baseline chạy qua Git Bash; nếu profile mặc định của Shiro là PowerShell thì báo cáo cả hai cấu hình shell ([I-02](../ISSUES.md#i-02)). Adapter `anthropic` và `gemini` (Step 023, 024) cần có để chạy đúng các model mà baseline đã dùng.

**Trong phạm vi:** chạy eval, so sánh, kiểm điều kiện, phân tích lỗi, báo cáo M2, cập nhật PROGRESS.md và roadmap.md.

**Ngoài phạm vi:** sửa lỗi tìm thấy (ở Step sở hữu hoặc Step chèn); chọn và viết skill (Step 052).

## 3. Tasks

1. Kiểm điều kiện tiên quyết: Step 039, 042, 043, 044 ở `COMPLETED`; CI trên Windows (Step 015) xanh tại commit dùng để chạy eval; ghi commit đó.
2. Cố định cấu hình: danh sách provider gồm đúng các model của baseline Step 012, `prompt_version` (Step 041), ngân sách bằng ngân sách baseline, chế độ `auto` + không giám sát theo giao thức của Step 044, shell profile, OS, version Python.
3. Chạy `python python/bench --tasks <eval v0> --config <cfg> --runs 3 --out python/bench/results/<run_id> --sessions-out <thư mục ngoài repo>` cho từng model (và từng shell profile nếu áp dụng I-02). Kết quả máy sinh ra nằm ở `python/bench/results/<run_id>/`; event log và session report của task private nằm ngoài repo (Step 044).
4. So với báo cáo baseline của Step 012 theo từng model: success rate (trung bình và min–max), false completion rate, regression rate, scope violation rate, token, cache hit rate, chi phí trên task thành công, human intervention rate, thời gian trung vị và p90.
5. Điền bảng điều kiện ở mục 7 kèm bằng chứng (đường dẫn báo cáo, lệnh và kết quả, hash commit).
6. Phân tích lỗi: phân loại mọi lần chạy không thành công (ví dụ hiểu sai yêu cầu, tìm sai file, sửa file lỗi, dùng tool sai schema, không chạy kiểm chứng, dừng vì ngân sách/lượt, lỗi môi trường), mỗi loại có số lần, id task và đường dẫn session report, tách theo stack (ADR-027: C#/.NET, PL/SQL Oracle, Python). Chọn 3–5 loại phổ biến nhất làm đầu vào cho skill của Step 052.
7. Viết báo cáo M2 tại `docs/testing/reports/m2.md` (quy ước của [README](../README.md) §7). Báo cáo chỉ có số liệu tổng hợp, id task và đường dẫn `python/bench/results/<run_id>/`, không có code nội bộ ([ISSUES I-12](../ISSUES.md#i-12)). Báo cáo có một mục về ngôn ngữ prompt: theo [I-16](../ISSUES.md#i-16), eval ở Step này là căn cứ giữ hay đổi ngôn ngữ của prompt Step 041 (cùng với smoke của Step 042).
8. Nếu mọi điều kiện đạt: cập nhật PROGRESS.md (Step 045, M2, mở cổng giai đoạn E) và roadmap.md (giai đoạn D đã kết thúc, link báo cáo M2).
9. Nếu có điều kiện không đạt: ghi nguyên nhân trong báo cáo; tạo việc sửa trong Step sở hữu (đưa Step đó về `IN_PROGRESS` kèm lý do) hoặc tạo Step mới theo [README](../README.md) §6 (cập nhật DEVELOPMENT_PLAN.md, DEPENDENCIES.md, PROGRESS.md, ISSUES.md); giữ Step này `IN_PROGRESS`, chạy lại từ task 3 sau khi sửa.
10. Theo ADR-036, xác nhận mọi Step giai đoạn D `COMPLETED` trước khi đánh dấu Step này xong.

## 4. Technical Requirements

- **Giao thức:** theo [benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §6 và runner của Step 044; không đổi task, ngân sách hay model giữa Shiro và baseline.
- **Tính toán:** success rate = số lần chạy có test ẩn pass / tổng số lần chạy (không tính lần `error` hạ tầng, nhưng báo cáo số lần `error`); false completion rate = số lần job `succeeded` mà test ẩn fail / tổng số lần chạy.
- **Bảo mật:** key provider chỉ qua `env:NAME` hoặc `secret:NAME`; báo cáo không chứa secret, token hay code nội bộ.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 012 – Baseline mini-swe-agent, ngưỡng chuyển phase và giá trị mặc định (P1-09, P1-11)](STEP_012_baseline_and_thresholds.md): số liệu baseline theo model, ngưỡng chuyển phase, ngân sách.
- [Step 015 – CI trên Windows, script kiểm tra và kiểm tra tài liệu](STEP_015_ci_and_checks.md): CI xanh tại commit chạy eval, kiểm tra docs.
- [Step 023 – Adapter anthropic (P2-05)](STEP_023_adapter_anthropic.md): chạy model Claude nếu baseline dùng.
- [Step 024 – Adapter gemini (P2-05)](STEP_024_adapter_gemini.md): chạy model Gemini nếu baseline dùng.
- [Step 039 – Resume và phục hồi sau crash (P2-02 phần)](STEP_039_resume_recovery.md): bằng chứng cho điều kiện "resume hoạt động".
- [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md): MVP chạy qua HTTP; kịch bản crash/resume.
- [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md): bằng chứng 0 thao tác ghi ngoài phạm vi.
- [Step 044 – Chỉ số từ event log và eval runner](STEP_044_metrics_eval_runner.md): runner, chỉ số, báo cáo.
- [Step 013 – Rà soát điều kiện M1 và nâng tài liệu lên v1](STEP_013_phase1_exit_review.md): tài liệu và contracts v1.
- [Step 025 – Chế độ gọi tool `text` cho model gọi tool yếu](STEP_025_text_tool_calling.md): chế độ gọi tool bằng văn bản.
- [Step 035 – Evaluation Engine v0: gate command và scope (P2-12)](STEP_035_evaluation_engine_v0.md): gate kiểm chứng `command`, `scope`.

**Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md).

**Quyết định cần có:** ngưỡng của Step 012 (I-13); model và ngân sách của baseline; profile shell (ADR-026, I-02); stack của eval v0 (ADR-027: C#/.NET, PL/SQL Oracle, Python).

**Công cụ / môi trường:** Windows; key của các provider; quyền đọc repo task eval v0 (private).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Báo cáo | `docs/testing/reports/m2.md` | Số liệu so với baseline, bảng điều kiện, phân tích lỗi, kết luận ngôn ngữ prompt (I-16) |
| Dữ liệu | `python/bench/results/<run_id>/` | `results.json`, `summary.md` của từng cấu hình (không chứa code) |
| Dữ liệu | `--sessions-out` (ngoài repo) | Event log và session report của từng lần chạy trên task private |
| Tài liệu | `docs/dev/PROGRESS.md`, `docs/planning/roadmap.md` | Trạng thái M2 (chỉ khi đạt) |

## 7. Acceptance Criteria

- [ ] AC1. Bảng điều kiện kết thúc giai đoạn D đã điền đủ, mỗi dòng có bằng chứng:

| Điều kiện (roadmap giai đoạn D) | Ngưỡng | Kết quả | Bằng chứng |
|---|---|---|---|
| Success rate không thấp hơn baseline mini-swe-agent cùng model (từng model) | Theo Step 012 | — | — |
| False completion rate trên eval v0 | = 0 | — | — |
| Không có thao tác ghi ra ngoài phạm vi trong bộ test bảo mật | 0 thao tác (Step 043 AC11) | — | — |
| Resume hoạt động | Step 039 AC1–AC8 và kịch bản 7 của Step 042 pass | — | — |
| CI trên Windows xanh tại commit chạy eval | Xanh | — | — |

- [ ] AC2. Mỗi cấu hình (model × shell profile) có ≥ 3 lần chạy trong báo cáo; khối cấu hình có commit, provider/model, `prompt_version`, ngân sách, chế độ, OS; báo cáo tách cột "Tự đo" và "Bên thứ ba công bố".
- [ ] AC3. Phân tích lỗi phủ 100% lần chạy không thành công, mỗi loại có số lần và ví dụ; có danh sách 3–5 loại lỗi làm đầu vào cho Step 052.
- [ ] AC4. Nếu có dòng ở AC1 không đạt: báo cáo nêu nguyên nhân, mỗi nguyên nhân có việc sửa ở Step cụ thể (Step sở hữu ở `IN_PROGRESS` hoặc Step chèn đã có trong DEVELOPMENT_PLAN.md), và Step này vẫn `IN_PROGRESS`.
- [ ] AC5. Khi mọi dòng ở AC1 đạt: PROGRESS.md và roadmap.md đã cập nhật và trỏ tới `docs/testing/reports/m2.md`; script kiểm tra docs của Step 015 pass.
- [ ] AC6. Mọi Step giai đoạn D ở trạng thái `COMPLETED`.

## 8. Testing

- **Eval:** `python python/bench --tasks <eval v0> --config <cfg> --runs 3 --out <dir>` cho từng cấu hình.
- **Kiểm lại bằng chứng:** `python -m pytest python/tests/security -q` và `python -m pytest python/tests/e2e -q` tại commit chạy eval; CI xanh.
- **Kiểm tra thủ công:** chủ dự án đọc báo cáo M2 và xác nhận kết luận trong nhật ký Step.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn D, khối P2; đổi tên Step; Thêm phụ thuộc Step 013; Thêm phụ thuộc Step 025; Thêm phụ thuộc Step 035 |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: Step này kết thúc giai đoạn D; thêm task 10 và AC6 |
