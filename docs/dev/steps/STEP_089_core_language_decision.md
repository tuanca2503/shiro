# Step 089 – Quyết định ngôn ngữ dài hạn của lõi (OQ-20)

> **Giai đoạn:** E — Nâng cao · **Khối:** P7 — Benchmark & Optimization · **Phân loại:** Important · **Ánh xạ:** OQ-20; ADR-003; ADR-036
> **Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md) · **Cập nhật:** 2026-11-30

## 1. Objective

OQ-20 (ngôn ngữ dài hạn của lõi) được chốt bằng ADR dựa trên số đo: overhead của harness so với thời gian gọi model, bộ nhớ, thời gian khởi động, tỷ lệ lỗi hệ thống và chi phí bảo trì. Dù kết luận là giữ Python hay viết lại, hợp đồng plugin trung lập ngôn ngữ giữ nguyên, nên plugin không phải viết lại (ADR-003). Step 091 đưa quyết định này vào báo cáo M7.

## 2. Description

ADR-003: Python cho giai đoạn dựng khung (Accepted); hợp đồng plugin trung lập ngôn ngữ (manifest JSON Schema, plugin ngoài process qua MCP — Proposed) để nếu viết lại lõi thì không viết lại plugin. [roadmap](../../planning/roadmap.md) Phase 7: quyết định OQ-20. Kế hoạch đặt Step này sau eval v1 (Step 084) và sau tối ưu (Step 086), để số đo phản ánh harness đã tối ưu. [open-questions](../../open-questions.md) ghi OQ-20 "quyết định sau Phase 3"; [ISSUES I-24](../ISSUES.md#i-24) ghi nhận hai cách ghi không mâu thuẫn và giữ Phase 7 làm mặc định. Nếu chủ dự án muốn quyết định sớm (ngay sau M3, với số đo của eval v0), phải đổi phụ thuộc của Step này (bỏ Step 084, 086) theo quy trình ở [docs/dev/README.md](../README.md) §6 và ghi vào nhật ký.

Lưu ý: plugin `runtime: python` chạy trong process của lõi. Nếu lõi được viết bằng ngôn ngữ khác, các plugin này cần một cách chạy khác (ví dụ bọc qua MCP) thì mới giữ được cam kết "không viết lại plugin". ADR phải trả lời điểm này nếu chọn viết lại.

**Trong phạm vi:**
- Tiêu chí quyết định; đo 5 nhóm chỉ số; phân tích phương án; ADR.

**Ngoài phạm vi:**
- Viết lại lõi: nếu được chọn, lập Step mới (hậu tố chữ hoặc sau Step 091).

## 3. Tasks

1. Trước khi đo, chủ dự án đặt tiêu chí quyết định (ví dụ overhead harness tối đa bao nhiêu phần trăm thời gian job thì giữ Python) và commit vào báo cáo, để số đo không bị diễn giải theo kết luận có sẵn.
2. Overhead harness: từ event log của eval v1 (Step 044, sau tối ưu của Step 086), tách thời gian trong lời gọi model (`model_called`), trong tool/process, và phần còn lại (harness); báo cáo tỷ lệ theo trung vị và p90.
3. Bộ nhớ: RSS đỉnh của process Shiro khi chạy một job cấp 0 và một job cấp 2 có nhiều worker; đo bằng API của platform, không thêm dependency.
4. Thời gian khởi động: từ lúc chạy server HTTP tới khi sẵn sàng; `start_session` tới event đầu tiên; replay 10 000 event (so với số đo của Step 004).
5. Tỷ lệ lỗi hệ thống: `failed: system_error`, crash, lỗi không phục hồi trên mỗi 100 job; phân loại nguyên nhân có liên quan tới ngôn ngữ/runtime (GIL, asyncio, Win32 API qua `ctypes`, encoding) hay không.
6. Chi phí bảo trì: số dòng code lõi, số dependency lúc chạy, số lỗi của lõi theo thời gian, thời gian chạy CI.
7. Phương án: (a) giữ Python; (b) viết lại toàn bộ lõi bằng ngôn ngữ khác; (c) giữ Python, chuyển phần nóng thành module/process riêng. Với (b) và (c): ước lượng công sức, rủi ro, cách giữ nguyên manifest, MCP và plugin `runtime: python`.
8. Chủ dự án quyết định; ADR mới (số kế tiếp trong [decisions.md](../../design/decisions.md)) đóng OQ-20; cập nhật [open-questions](../../open-questions.md) và overview §3 nếu cần. Chọn (b) hoặc (c) → thêm Step triển khai mới vào DEVELOPMENT_PLAN.md, không làm trong Step này.

## 4. Technical Requirements

**Giao thức đo:**
- Thời gian đo ≥3 lần trên cùng máy Windows, ghi cấu hình (commit, version Python, provider/model, OS, phần cứng).
- Số đo tính bằng script đặt trong `python/bench/` hoặc `python/scripts/`, chạy lại được, đọc dữ liệu từ event log đã lưu (không gọi model khi tính lại).

**Bảo mật:**
- Báo cáo không chứa code của repo nội bộ hay giá trị secret.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 084 – Eval nội bộ v1](STEP_084_eval_v1.md): tập task để thu event log đo overhead và lỗi hệ thống.
- [Step 086 – Tối ưu cache, chi phí và hiệu chỉnh Model Registry](STEP_086_cost_cache_registry_calibration.md): cấu hình đã tối ưu làm điểm đo; số liệu độ trễ theo provider.

**Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md).

**Quyết định cần có:** tiêu chí quyết định của chủ dự án (task 1); OQ-20 (chốt trong Step này).

**Công cụ / môi trường:** Windows; event log của các lượt chạy eval v1; không cần thêm dependency.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Báo cáo | `docs/testing/reports/oq20-core-language.md` | 5 nhóm chỉ số, tiêu chí, phân tích phương án |
| Kết quả máy | `python/bench/results/` | Số đo thô do script sinh ra |
| Script | `python/bench/` hoặc `python/scripts/` | Script tính overhead, bộ nhớ, khởi động, lỗi hệ thống |
| ADR | `docs/design/decisions.md`, `docs/open-questions.md` | ADR đóng OQ-20 |

## 7. Acceptance Criteria

- [ ] AC1. Báo cáo có đủ 5 nhóm số đo (overhead, bộ nhớ, khởi động, lỗi hệ thống, bảo trì); mỗi số đo có cách đo, lệnh/script, dữ liệu nguồn; số đo thời gian có ≥3 lần.
- [ ] AC2. Tiêu chí quyết định được commit trước số đo (commit chứa tiêu chí có trước commit chứa số đo trong lịch sử git).
- [ ] AC3. ADR đóng OQ-20 có trong decisions.md, nêu phương án, số đo dùng để quyết, và cam kết giữ hợp đồng plugin; open-questions.md trỏ tới ADR.
- [ ] AC4. Nếu chọn (b) hoặc (c): ADR nêu cách chạy plugin `runtime: python` mà không viết lại plugin; DEVELOPMENT_PLAN.md có Step triển khai mới.
- [ ] AC5. Chạy lại script tính số đo trên dữ liệu đã lưu cho cùng kết quả như báo cáo; `ruff check .` và `ruff format --check .` sạch cho script mới.

## 8. Testing

- **Đo:** eval runner trên eval v1 (dữ liệu từ Step 086 nếu đủ); đo khởi động và bộ nhớ bằng script riêng.
- **Kiểm tra lại:** chạy lại script trên event log đã lưu, so với báo cáo.
- **Lệnh:** lệnh script ghi trong báo cáo; `ruff check .`; `ruff format --check .`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P7 |
