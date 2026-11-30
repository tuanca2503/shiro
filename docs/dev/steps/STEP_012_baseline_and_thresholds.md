# Step 012 – Baseline mini-swe-agent, ngưỡng chuyển phase và giá trị mặc định (P1-09, P1-11)

> **Giai đoạn:** D — Evals · **Khối:** P1 — Research & Architecture · **Phân loại:** Core · **Ánh xạ:** P1-09, P1-11, OQ-12, ADR-018; [roadmap](../../planning/roadmap.md); [benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §2, §5, §6; [ISSUES I-13](../ISSUES.md#i-13); ADR-036
> **Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có báo cáo baseline v0: mini-swe-agent chạy với 2 model, ≥3 lần mỗi model trên eval v0, theo phương án runner đã chốt ở [Step 009](STEP_009_research_evaluation_method.md), đủ các chỉ số. Từ số đo này: [roadmap](../../planning/roadmap.md) có ngưỡng định lượng cho điều kiện chuyển phase P2–P3 (P4 trở đi ở dạng tương đối so với phase trước), và có ADR đóng OQ-12 với giá trị mặc định tạm, ghi rõ "tạm, hiệu chỉnh ở Step 086".

## 2. Description

Roadmap cố ý chưa đặt ngưỡng cho tới khi có baseline ([ISSUES I-13](../ISSUES.md#i-13)), nên nhiều tiêu chí nghiệm thu của các Step kết thúc phase đang tham chiếu "ngưỡng đặt ở Step 012". ADR-018 chọn mini-swe-agent làm baseline. [Step 045](STEP_045_phase2_exit_m2.md) sẽ so Shiro với baseline này "khi dùng cùng model" và cùng ngân sách (benchmark §2), nên model và ngân sách chọn ở đây phải dùng lại được ở Step 045.

Hai lưu ý từ Step 009: phương án runner trên Windows ([ISSUES I-01](../ISSUES.md#i-01)); mini-swe-agent chạy lệnh bash qua Git Bash, nên khi so với Shiro dùng PowerShell phải ghi rõ cấu hình shell ([ISSUES I-02](../ISSUES.md#i-02)). Theo ADR-023, hai model lấy từ danh sách provider dự kiến của team, nên gồm một model local nếu team dùng.

Giá trị OQ-12 được [Step 027](STEP_027_budget_manager.md) (ngân sách), [Step 041](STEP_041_default_agent_prompt.md) (AgentSpec mặc định), [Step 060](STEP_060_context_compaction.md) (ngưỡng nén) và [Step 066](STEP_066_failure_memory_no_progress.md) (ngưỡng không tiến triển) dùng.

**Trong phạm vi:**
- Chọn 2 model; duyệt ngân sách; chạy baseline ≥3 lần mỗi model; tính chỉ số; báo cáo.
- Đề xuất và ghi ngưỡng chuyển phase vào roadmap.md; ADR đóng OQ-12 (giá trị tạm).

**Ngoài phạm vi:**
- Chạy Shiro trên eval v0 và so với baseline: [Step 045](STEP_045_phase2_exit_m2.md).
- Hiệu chỉnh OQ-12 từ số liệu của Shiro: [Step 086](STEP_086_cost_cache_registry_calibration.md).

## 3. Tasks

1. Đọc kết luận của Step 009 (runner, giao thức chạy, cách chạy mini-swe-agent trên Windows), [Step 008](STEP_008_research_provider_tool_calling.md) (danh sách provider dự kiến, hồ sơ và giá model, khuyến nghị 2 model baseline, số đo chọn tool và khám phá tool), [Step 011](STEP_011_eval_v0_dataset.md) (version bộ task, held-out, smoke, danh sách provider được phép chạy bộ task), ADR-023 ([Step 002](STEP_002_owner_decisions.md)).
2. Cùng chủ dự án chọn 2 model từ danh sách provider dự kiến của team, gồm một model local nếu team dùng: provider phải có trong danh sách được phép chạy bộ task (README repo eval, Step 011); là model Shiro sẽ dùng ở Step 045 (có adapter trong Phase 2). Ghi `id` provider, `model` và lý do chọn.
3. Ước tính chi phí: số task × số lần × token trung bình (từ lần chạy thử ở Step 009) × giá (Step 008). **Chủ dự án duyệt ngân sách.** Đặt và ghi ngân sách mỗi task cho baseline (giới hạn bước, chi phí, thời gian); Step 045 áp cùng ngân sách cho Shiro.
4. Cài mini-swe-agent theo Step 009 (venv riêng, version ghim). Ghi version, cấu hình, prompt mặc định và shell (Git Bash).
5. Chạy toàn bộ eval v0 với mỗi model ≥3 lần theo giao thức của Step 009; ghi cấu hình mỗi run theo mục 4. Lưu trajectory và log chấm trong repo eval (có code nội bộ), không lưu trong repo này.
6. Tính chỉ số ([benchmark](../../testing/benchmark-and-metrics.md) §5): task success rate (chỉ số chính), false completion rate, token input/output/cache, chi phí, cost per successful task, thời gian (trung vị, p90). Tách theo loại task, theo stack, theo tập dev và held-out; báo trung bình và min–max giữa các lần.
7. Viết báo cáo baseline v0 trong repo này, chỉ có số liệu tổng hợp, ở `docs/testing/reports/baseline-v0.md`: cột "tự đo" tách với "bên thứ ba công bố" (benchmark §6); ghi giới hạn (shell Git Bash, chưa có sandbox, phương án runner).
8. Đề xuất ngưỡng chuyển phase theo khuôn ở mục 4: P2 dùng baseline cùng model và quy tắc kết luận khác biệt của Step 009; P3 dùng số đo chọn tool của Step 008 cho độ chính xác chọn tool, và "cache hit không giảm" khi bật khám phá tool; P4–P6 dạng tương đối so với phase trước. Mỗi ngưỡng dẫn số liệu nguồn.
9. Đề xuất giá trị mặc định OQ-12 từ phân bố của các run thành công, kèm công thức (ví dụ p90 × hệ số `[ĐỀ XUẤT]`): `max_turns`, `max_tokens`, `max_cost_usd`, `timeout_s`, ngưỡng nén (tỷ lệ context window, [context-and-memory](../../architecture/context-and-memory.md) §4.3), ngưỡng `no_progress` (số lần lặp chữ ký lỗi, [evaluation-engine](../../architecture/evaluation-engine.md) §4.4). Nếu số liệu cho phép, thêm ngưỡng số lần output sai định dạng liên tiếp ([agent-core](../../architecture/agent-core.md) §4.3).
10. **Chủ dự án duyệt ngưỡng và giá trị mặc định.** Sau đó:
    - Cập nhật roadmap.md: điều kiện chuyển phase có số; bỏ câu "Ngưỡng định lượng sẽ được đặt sau khi có số liệu baseline (P1-09); không đặt trước."
    - Viết ADR mới (số kế tiếp trong decisions.md) đóng OQ-12: bảng giá trị, công thức, câu "tạm, hiệu chỉnh ở Step 086". Đổi ô "Cách quyết định / khuyến nghị" của OQ-12 trong [open-questions.md](../../open-questions.md) thành `**Đã chốt** (ADR-xxx): …`.
    - Nơi docs ghi "giá trị thật theo OQ-12" ([contracts](../../design/contracts.md) §4, §5) trỏ tới ADR mới.

## 4. Technical Requirements

**Cấu hình phải ghi cho mỗi run** (benchmark §6 và I-02): version mini-swe-agent; `id` provider, model và version trả về; ngân sách; chế độ chạy; OS và build; shell; version bộ task; thời điểm; nhiệt độ hoặc seed nếu provider hỗ trợ.

**Định nghĩa chỉ số cho baseline:**
- False completion: run kết thúc bằng lệnh submit của agent nhưng test ẩn fail. Run dừng vì hết ngân sách hoặc hết bước không tính là false completion.
- Task "câu hỏi định vị code" chấm theo đáp án (quy tắc của Step 009).
- Run hỏng do môi trường (không do agent) đánh dấu `inconclusive`, chạy lại, ghi số lần và lý do.

**Khuôn bảng ngưỡng:**

| Phase | Điều kiện (roadmap) | Ngưỡng đề xuất | Số liệu nguồn | Duyệt |
|---|---|---|---|---|
| P2 | Tỷ lệ thành công không thấp hơn baseline cùng model | … | baseline v0, model … | chủ dự án, ngày … |

**Bảo mật và dữ liệu:**
- Key chỉ đọc từ biến môi trường. Chỉ dùng provider có trong danh sách được phép chạy bộ task (README repo eval, Step 011).
- Báo cáo trong repo này không chứa code, tên file nội bộ hay trajectory.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)](STEP_002_owner_decisions.md): ADR-023 (OQ-01 đã chốt: danh sách provider, model local là một provider, người dùng chọn provider nhận code).
- [Step 008 – Nghiên cứu T7: khả năng gọi tool của các model dự kiến](STEP_008_research_provider_tool_calling.md): danh sách provider dự kiến, hồ sơ và giá model, khuyến nghị 2 model baseline, số đo chọn tool cho ngưỡng P3.
- [Step 009 – Nghiên cứu T2: phương pháp đánh giá và cách chạy eval trên Windows](STEP_009_research_evaluation_method.md): runner, giao thức chạy, quy tắc kết luận khác biệt, cách chạy mini-swe-agent trên Windows.
- [Step 011 – Xây eval v0: bộ task nội bộ (P1-08)](STEP_011_eval_v0_dataset.md): bộ task eval v0 đã kiểm, version, held-out, smoke, danh sách provider được phép chạy bộ task.

**Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md).

**Quyết định cần có:** ADR-023 (đã có); phương án runner (Step 009). Step này chốt OQ-12 (giá trị tạm).

**Công cụ / môi trường:** Windows và Git Bash; mạng; key của 2 provider đã chọn (qua biến môi trường); endpoint model local nếu chọn; ngân sách đã duyệt; quyền ghi vào repo eval.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Báo cáo | `docs/testing/reports/baseline-v0.md` | Số liệu tổng hợp baseline v0, cấu hình, giới hạn |
| Dữ liệu | Repo private eval | Trajectory, log chấm, bản ghi cấu hình từng run |
| Tài liệu | `docs/planning/roadmap.md` | Ngưỡng định lượng P2–P3, ngưỡng tương đối P4–P6 |
| ADR | `docs/design/decisions.md` | ADR mới đóng OQ-12 (giá trị tạm) |
| Tài liệu | `docs/open-questions.md`, `docs/design/contracts.md` | OQ-12 "**Đã chốt**"; trỏ ví dụ `limits` tới ADR |

## 7. Acceptance Criteria

- [ ] AC1. Báo cáo baseline v0 có kết quả 2 model × ≥3 lần trên toàn bộ eval v0 (ghi version bộ task), đủ chỉ số ở Task 6, tách dev và held-out, kèm min–max giữa các lần.
- [ ] AC2. Mỗi run có bản ghi cấu hình đủ các mục ở mục 4; số run `inconclusive` và lý do được ghi.
- [ ] AC3. Báo cáo ghi ngân sách đã duyệt và tổng chi phí thực tế; chi phí thực tế ≤ ngân sách.
- [ ] AC4. roadmap.md: điều kiện chuyển phase P2 và P3 có ngưỡng định lượng, P4–P6 có ngưỡng tương đối; mỗi ngưỡng dẫn số liệu nguồn; câu "Ngưỡng định lượng sẽ được đặt sau khi có số liệu baseline" không còn.
- [ ] AC5. ADR đóng OQ-12 ở trạng thái `Accepted`, có bảng giá trị cho 6 tham số (`max_turns`, `max_tokens`, `max_cost_usd`, `timeout_s`, ngưỡng nén, ngưỡng `no_progress`), công thức dẫn ra từng giá trị và câu "tạm, hiệu chỉnh ở Step 086"; dòng OQ-12 trong open-questions.md có "**Đã chốt**" và ID ADR.
- [ ] AC6. Diff của Step trong repo này chỉ chạm `docs/`; không chứa trajectory, đoạn code hay tên file nội bộ.

## 8. Testing

- **Unit / Integration:** Không áp dụng (Step đo lường).
- **Lệnh:** chạy lại script tính chỉ số (của runner Step 009, trong repo eval) trên log đã lưu → ra đúng số trong báo cáo; `git grep -n -E "^\| OQ-12 .*\*\*Đã chốt" -- docs/open-questions.md` → 1 dòng.
- **Kiểm tra thủ công:** chọn ngẫu nhiên 3 run, đối chiếu kết quả chấm trong log với bảng tổng hợp; kiểm một run được đánh false completion thật sự kết thúc bằng lệnh submit.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn D, khối P1 |
