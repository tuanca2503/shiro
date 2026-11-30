# Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)

> **Giai đoạn:** E — Nâng cao · **Khối:** P6 — Multi-Agent & Advanced Capabilities · **Phân loại:** Advanced · **Ánh xạ:** M6; [roadmap](../../planning/roadmap.md) Phase 6; [benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §7; OQ-23; ADR-036
> **Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có số đo cấp 0, 1 và 2 trên cùng tập task song song hoá được; kết luận từng điều kiện của khối P6 bằng bằng chứng; quyết định có bật đa tác nhân làm mặc định hay không; chốt OQ-23 bằng ADR. Khi mọi điều kiện đạt, cổng khối P7 mở cho Step 084–091.

## 2. Description

[roadmap](../../planning/roadmap.md) Phase 6, điều kiện chuyển phase: (1) trên nhóm task song song hoá được, cấp 1 hoặc 2 thắng cấp 0 về tỷ lệ thành công hoặc thời gian, với chi phí chấp nhận được; (2) không có conflict nào không được xử lý. [benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §7: chạy ba cấp trên cùng tập task, so tỷ lệ thành công, chi phí, thời gian; kết quả là căn cứ bật đa tác nhân làm mặc định. Giao thức (§6): mỗi cấu hình ≥3 lần, cùng model, cùng ngân sách, ghi đủ cấu hình, tách cột "tự đo" và "bên thứ ba". [multi-agent](../../architecture/multi-agent.md) §4.3 nêu lý do thận trọng: token nhiều hơn khoảng 15 lần, ít phần song song hoá được, quyết định ngầm mâu thuẫn giữa agent con.

Đa tác nhân là yêu cầu đã thống nhất (ADR-009); M6 không quyết định có giữ năng lực này hay không, chỉ quyết định nó có là **mặc định** hay không. Tool group nâng cao (Step 080–082) không thuộc điều kiện chuyển phase; trạng thái của chúng chỉ ghi để tham khảo.

Ngưỡng "thắng" và "chi phí chấp nhận được" dùng dạng tương đối đặt ở Step 012 ([ISSUES I-13](../ISSUES.md#i-13)); Step này không đặt ngưỡng mới.

**Trong phạm vi:**
- Tập task; chạy ba cấp; đếm conflict và cách kết thúc; phân tích lỗi; quyết định mặc định; ADR đóng OQ-23; báo cáo M6; cập nhật PROGRESS.md và roadmap.md.

**Ngoài phạm vi:**
- Mở rộng eval lên v1: [Step 084](STEP_084_eval_v1.md).
- Tối ưu chi phí và cache: [Step 086](STEP_086_cost_cache_registry_calibration.md).

## 3. Tasks

1. Kiểm trước khi chạy: Step 072–079 COMPLETED; ngưỡng tương đối cho P6 có trong roadmap (Step 012); ghi trạng thái của Step 080–082 (không chặn).
2. Tập task: các task eval có nhãn "song song hoá được" (benchmark §4). Nếu số task không đủ theo giao thức của Step 009, bổ sung task có nhãn này theo đúng format (test ẩn fail trên gốc, pass với lời giải tham chiếu) và ghi vào báo cáo. Ghi danh sách id task.
3. Cấu hình chạy: cấp 0 = `orchestration.mode: 0`; cấp 1 = `mode: 1`; cấp 2 = `mode: 2` (Step 077). Cùng provider và model cho từng vai trò (ghi rõ, phân giải theo Step 079 với `session.provider`, `session.fallback_providers`, `session.allowed_providers` cố định cho mọi lần chạy), cùng ngân sách tổng cho job gốc, cùng chế độ tự chủ, cùng commit Shiro; ≥3 lần mỗi cấu hình; chạy bằng eval runner (Step 044).
4. Chỉ số từ event log (Step 044): task success rate, false completion rate, time to completion (trung vị, p90), token và cost per successful task, cache hit rate, human intervention rate, số job con, số merge, số conflict và cách kết thúc (manager giải được / escalate), số integration gate fail.
5. Đếm "conflict không được xử lý": conflict (Step 075) kết thúc không phải "merge sau khi giải" hay "escalate kèm danh sách file và bằng chứng", cộng các trường hợp nhánh tích hợp còn ở trạng thái merge dở sau phiên. Điều kiện yêu cầu bằng 0.
6. Phân tích lỗi của cấp 1–2: phân loại mỗi task fail (chia việc sai, xung đột ngữ nghĩa, mất thông tin qua tầng, quyết định ngầm mâu thuẫn, vượt ngân sách, chạm giới hạn của multi-agent §4.8, lỗi hạ tầng). Đếm riêng các trường hợp mà một kênh nhắn tin trực tiếp giữa agent có thể đã tránh được lỗi (đầu vào cho OQ-23).
7. Quyết định mặc định: dựa trên số đo, chủ dự án chọn mặc định của `orchestration.mode` (`0` hoặc `auto`); ghi bằng ADR mới (số kế tiếp trong [decisions.md](../../design/decisions.md)); cập nhật cấu hình mặc định, planning-engine §4.2 và multi-agent §10 trong cùng thay đổi.
8. OQ-23: phương án (a) chỉ job + artifact như hiện tại (khuyến nghị trong [open-questions](../../open-questions.md)); (b) kênh hạn chế (ví dụ ghi chú chung dạng artifact do manager phát cho các worker); (c) nhắn tin tự do giữa agent. Dữ liệu cần: số trường hợp ở task 6, chi phí token ước tính của mỗi phương án, và phần OQ-23 của nghiên cứu T10 ([landscape](../../research/landscape.md) §3) — T10 được gộp vào quyết định này và OQ-14 ở Step 074, không có Step riêng ([DEPENDENCIES.md](../DEPENDENCIES.md) §6). Người quyết định: chủ dự án. Kết quả: ADR mới đóng OQ-23; nếu chọn (b) hoặc (c) thì thêm Step mới (hậu tố chữ), không làm trong Step này.
9. Báo cáo M6 ở `docs/testing/reports/m6.md` (quy ước của [docs/dev/README.md](../README.md) §7); kết quả máy của eval runner ở `python/bench/results/`. Báo cáo tách cột "tự đo" và "bên thứ ba" (benchmark §6), không chứa code nội bộ ([ISSUES I-12](../ISSUES.md#i-12)).
10. Điền bảng ở mục 4; cập nhật PROGRESS.md và roadmap.md (trạng thái Phase 6). Điều kiện không đạt → ghi Step phải làm lại, Phase 7 chưa mở.

## 4. Technical Requirements

**Bảng điều kiện M6** (điền cột bằng chứng khi làm):

| # | Điều kiện / nội dung | Cách đo | Ngưỡng | Bằng chứng |
|---|---|---|---|---|
| 1 | Trên nhóm task song song hoá được, cấp 1 hoặc 2 thắng cấp 0 về tỷ lệ thành công **hoặc** thời gian (roadmap Phase 6) | Success rate; time to completion trung vị; ≥3 lần mỗi cấp | Dạng tương đối đặt ở Step 012 | — |
| 2 | ...với chi phí chấp nhận được (roadmap Phase 6) | Cost per successful task cấp 1/2 so với cấp 0 | Dạng tương đối đặt ở Step 012 | — |
| 3 | Không có conflict nào không được xử lý (roadmap Phase 6) | Task 5 | = 0 | — |
| 4 | M6 "Đa tác nhân": cấp 1–2 chạy được đầu–cuối qua HTTP API | E2E của Step 075, 078 pass trên commit đo | Pass | — |
| 5 | Quyết định bật đa tác nhân làm mặc định | ADR (task 7) | Có ADR | — |
| 6 | OQ-23 đóng | ADR (task 8) | Có ADR | — |

**Giao thức đo:**
- Cấu hình ghi đủ: commit Shiro, provider và model từng vai trò, version dữ liệu registry, ngân sách, chế độ tự chủ, OS, `max_depth`/`max_children`/`max_active_jobs`, giới hạn song song (OQ-14).
- Báo cáo trung bình kèm khoảng dao động; không suy diễn số liệu; mọi số "bên thứ ba" có nguồn.

**Bảo mật:**
- Event log dùng cho báo cáo đã redact (Step 017); báo cáo không chứa code của repo nội bộ.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 044 – Chỉ số từ event log và eval runner](STEP_044_metrics_eval_runner.md): eval runner theo giao thức, chỉ số từ event log, session report.
- [Step 075 – Merge kết quả worker và integration gate; chốt OQ-21 (P6a)](STEP_075_merge_integration_gate.md): event merge, conflict và integration gate để đếm conflict chưa xử lý.
- [Step 078 – Workflow large_project và workflow plugin (P6b)](STEP_078_workflow_large_project.md): chạy cấp 2 đầu–cuối.
- [Step 079 – Chọn model theo vai trò từ registry; chốt OQ-16 (P6b)](STEP_079_model_routing.md): cấu hình model theo vai trò cố định và ghi rõ cho từng lần chạy.

**Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md).

**Quyết định cần có:** ngưỡng tương đối cho P6 (Step 012, [ISSUES I-13](../ISSUES.md#i-13)); OQ-23 (chốt trong Step này); quyết định mặc định của `orchestration.mode` (trong Step này).

**Công cụ / môi trường:** Windows; model thật qua provider người dùng đã cấu hình (ADR-023); ngân sách chi phí cho ≥9 lượt chạy toàn tập task (3 cấp × 3 lần).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Báo cáo | `docs/testing/reports/m6.md` | Số liệu 3 cấp, conflict, phân tích lỗi, bảng điều kiện |
| Kết quả máy | `python/bench/results/` | Output của eval runner cho 3 cấp × ≥3 lần |
| ADR | `docs/design/decisions.md`, `docs/open-questions.md` | ADR mặc định đa tác nhân; ADR đóng OQ-23 |
| Cấu hình | `python/runtime/defaults/config.json` | Mặc định `orchestration.mode` theo ADR |
| Tài liệu | `docs/planning/roadmap.md`, `docs/dev/PROGRESS.md`, `docs/architecture/planning-engine.md`, `docs/architecture/multi-agent.md` | Trạng thái Phase 6, mặc định đã chốt |

## 7. Acceptance Criteria

- [ ] AC1. Bảng điều kiện M6 ở mục 4 có bằng chứng cho cả 6 dòng (đường dẫn báo cáo, lệnh chạy, commit).
- [ ] AC2. Báo cáo M6 có số liệu cấp 0/1/2 trên cùng danh sách id task, ≥3 lần mỗi cấp, trung bình kèm khoảng dao động, đủ cấu hình theo giao thức ở mục 4.
- [ ] AC3. Điều kiện 1 và 2 được kết luận đạt/không đạt bằng số cụ thể so với ngưỡng của Step 012.
- [ ] AC4. Báo cáo liệt kê mọi conflict và cách kết thúc; số conflict không được xử lý = 0.
- [ ] AC5. ADR về mặc định `orchestration.mode` có trong decisions.md; cấu hình mặc định khớp ADR.
- [ ] AC6. ADR đóng OQ-23 có trong decisions.md, dẫn số liệu của task 6; open-questions.md trỏ tới ADR.
- [ ] AC7. PROGRESS.md và roadmap.md cập nhật; nếu có điều kiện không đạt thì ghi Step phải làm lại và Phase 7 chưa mở.
- [ ] AC8. Trên commit dùng để đo: `python -m pytest python -q` (không gồm test `live`) pass; `ruff check .` và `ruff format --check .` sạch.

## 8. Testing

- **Đo:** eval runner (Step 044) chạy tập task song song hoá được ở 3 cấp × ≥3 lần; chỉ số tính lại được từ event log đã lưu.
- **Kiểm tra lại:** chạy lại tính chỉ số từ event log (không gọi model) cho cùng kết quả như báo cáo.
- **Lệnh:** `python -m pytest python -q`; `ruff check .`; `ruff format --check .`; lệnh chạy eval runner ghi trong báo cáo.
- **Kiểm tra thủ công:** chủ dự án đọc phân tích lỗi của cấp 1–2 trước khi quyết định mặc định và OQ-23.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P6; đổi tên Step |
