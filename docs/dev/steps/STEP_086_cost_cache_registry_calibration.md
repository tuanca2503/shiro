# Step 086 – Tối ưu cache, chi phí và hiệu chỉnh Model Registry

> **Giai đoạn:** E — Nâng cao · **Khối:** P7 — Benchmark & Optimization · **Phân loại:** Important · **Ánh xạ:** [roadmap](../../planning/roadmap.md) Phase 7; ADR-005; ADR-008; ADR-036
> **Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Tăng tỷ lệ cache hit và giảm chi phí mỗi task thành công trên eval v1 mà không làm giảm tỷ lệ thành công. Thử ánh xạ giao thức khám phá tool sang cơ chế native của provider, chỉ giữ nếu tốt hơn meta-tool. Ghi chỉ số eval vào dữ liệu registry; hiệu chỉnh giá trị mặc định của OQ-12. Step 089 và 091 dùng số đo của Step này.

## 2. Description

[roadmap](../../planning/roadmap.md) Phase 7: tối ưu cache và chi phí; hiệu chỉnh Model Registry. ADR-005 (Accepted, đóng OQ-02): meta-tool cố định + nhóm tool cơ bản nạp sẵn (đọc/ghi/sửa file, chạy lệnh, tìm kiếm); adapter có thể ánh xạ sang cơ chế native của provider ([model-provider](../../architecture/model-provider.md) §4.1: adapter `anthropic` có thể ánh xạ sang tool search/defer loading). Theo dõi của ADR-005: nếu model local hay lỗi ở bước khám phá, nạp thêm tool trực tiếp theo từng provider (`pinned_extra`, [contracts](../../design/contracts.md) §7). ADR-008: chọn model dựa trên dữ liệu registry, cập nhật chỉ số sau mỗi đợt eval (model-provider §10). ADR-023: registry dựng từ danh sách provider do người dùng cấu hình.

Cache hit rate = `cache_read / input`, với `input` đã gồm phần đọc từ cache ([benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §5; model-provider §4.2). OQ-12 đã có giá trị tạm từ Step 012 và được hiệu chỉnh ở đây.

Mỗi thay đổi là một thí nghiệm: đo trước, đổi đúng một yếu tố, đo sau, giữ hoặc hoàn lại.

**Trong phạm vi:**
- Baseline trên eval v1; thí nghiệm cache, chi phí, tool search native, `pinned_extra`; dữ liệu `eval` cho registry; hiệu chỉnh OQ-12; báo cáo tối ưu.

**Ngoài phạm vi:**
- Đổi provider mặc định thay người dùng (người dùng chọn provider — ADR-023).
- Quyết định viết lại lõi: [Step 089](STEP_089_core_language_decision.md).

## 3. Tasks

1. Baseline: chạy eval v1 tập chính (không dùng held-out) ≥3 lần với cấu hình hiện tại; ghi cache hit rate, cost per successful task, task success rate, tool call error rate, độ trễ (time to completion trung vị/p90 và thời gian mỗi lời gọi model) cho từng provider/model đang dùng.
2. Liệt kê ứng viên kèm giả thuyết và chỉ số kỳ vọng: vị trí cache breakpoint của adapter `anthropic` (Step 023); phần nào của L0–L3 đổi giữa các lượt hoặc các job (so byte prefix của request trong fixture); thứ tự và tính tất định của danh mục L2; ngưỡng nén và model tóm tắt (OQ-12, OQ-24); tier model theo vai trò (Step 079).
3. Mỗi ứng viên: đổi đúng một yếu tố, chạy ≥3 lần, so với baseline. Giữ khi chỉ số mục tiêu cải thiện vượt khoảng dao động và success rate không giảm quá ngưỡng tương đối của Step 012; ngược lại hoàn lại. Ghi mọi kết quả, kể cả thí nghiệm bị hoàn lại.
4. Tool search native (ADR-005): hiện thực ánh xạ meta-tool sang cơ chế tool search / defer loading của Anthropic theo tài liệu provider tại thời điểm làm, sau cờ cấu hình, chỉ trong adapter (không đổi giao thức với provider khác). So với meta-tool trên success rate, tool call error rate, cache hit rate, cost. Chỉ giữ khi tốt hơn; giữ thì viết ADR mới (số kế tiếp trong [decisions.md](../../design/decisions.md)) bổ sung ADR-005.
5. `pinned_extra` (theo dõi của ADR-005): với từng provider có tool call error rate cao ở bước khám phá (thường là model local), thử danh sách nạp thêm trong mục provider; đo như task 3; ghi danh sách khuyến nghị cho từng model vào báo cáo và tài liệu cấu hình (Step 090). Danh sách vẫn cố định trong suốt phiên.
6. Dữ liệu `eval` cho registry `[ĐỀ XUẤT · ISSUES I-23]` (registry lấy từ danh sách provider của người dùng, nên số đo không ghi thẳng vào mục provider): kết quả đo ghi vào tệp dữ liệu eval của Shiro theo tên `model` (ví dụ `python/runtime/defaults/model_eval.json`) với các trường của contracts §7 (`suite`, `success_rate`, `tool_call_error_rate`, `updated`); registry ghép vào mục provider có cùng `model`, giá trị người dùng tự khai ghi đè được. Viết script trong `python/bench/` sinh tệp này từ kết quả máy của eval runner trong `python/bench/results/`; không có `api_key` hay `base_url` trong tệp.
7. OQ-12: từ phân phối số đo eval v1 (token, chi phí, thời gian, số lượt của task thành công), đề xuất giá trị mặc định mới cho ngân sách, ngưỡng nén, ngưỡng không tiến triển; chủ dự án duyệt; ghi ADR mới thay giá trị tạm của Step 012; cập nhật cấu hình mặc định.
8. Báo cáo tối ưu: bảng trước/sau của từng thay đổi được giữ, danh sách thay đổi bị hoàn lại, cấu hình chạy đầy đủ. Chạy lại toàn bộ test (không live) sau mỗi thay đổi được giữ.

## 4. Technical Requirements

**Giao thức đo:**
- Cùng provider/model, cùng ngân sách, cùng tập task, ≥3 lần mỗi bên (benchmark §6); ghi commit, version dữ liệu registry, chế độ tự chủ, OS.
- Chỉ số tính từ event log bằng Step 044, không tính tay.

**Hành vi:**
- Mọi tối ưu giữ bất biến của ADR-005: danh sách tool gửi provider không đổi trong phiên; serialize tất định.
- Cờ cấu hình cho tool search native mặc định theo kết quả thí nghiệm (tắt nếu không giữ).

**Bảo mật:**
- Tệp dữ liệu eval và báo cáo không chứa `api_key`, `base_url` nội bộ hay code của repo nội bộ.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 023 – Adapter anthropic (P2-05)](STEP_023_adapter_anthropic.md): cache breakpoint trên prefix L0–L3, usage gộp cache; nơi hiện thực ánh xạ tool search native.
- [Step 026 – Model Registry v0 (P2-06)](STEP_026_model_registry.md): registry dựng từ danh sách provider (ADR-023), trường hồ sơ và `eval`, ghép dữ liệu.
- [Step 048 – Giao thức khám phá tool: meta-tool và tool_search (P3-02)](STEP_048_tool_discovery.md): meta-tool, nhóm tool cơ bản nạp sẵn, tool nạp thêm theo provider (`pinned_extra`).
- [Step 084 – Eval nội bộ v1](STEP_084_eval_v1.md): tập task để đo trước/sau.

**Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md).

**Quyết định cần có:** ngưỡng tương đối về success rate (Step 012); giá trị tạm của OQ-12 (Step 012); ADR-005 (Accepted); tệp dữ liệu eval theo model ([ISSUES I-23](../ISSUES.md#i-23), chốt ở contracts v1).

**Công cụ / môi trường:** Windows; model thật qua các provider người dùng đã cấu hình; ngân sách cho nhiều lượt chạy eval v1.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Báo cáo | `docs/testing/reports/p7-cost-cache-optimization.md` | Trước/sau, thay đổi giữ/hoàn lại, cấu hình |
| Kết quả máy | `python/bench/results/` | Output của eval runner cho baseline và từng thí nghiệm |
| Dữ liệu | `python/runtime/defaults/model_eval.json` | Trường `eval` theo `model` `[ĐỀ XUẤT]` |
| Script | `python/bench/` | Sinh dữ liệu `eval` từ báo cáo |
| Module | `python/plugins/provider/anthropic/`, cấu hình mặc định | Ánh xạ tool search native sau cờ; giá trị OQ-12 mới |
| ADR | `docs/design/decisions.md` | Hiệu chỉnh OQ-12; bổ sung ADR-005 nếu giữ tool search native |

## 7. Acceptance Criteria

- [ ] AC1. Báo cáo có bảng trước/sau trên eval v1 (≥3 lần mỗi bên) cho cache hit rate, cost per successful task, success rate, tool call error rate, độ trễ, theo từng provider/model; cấu hình đầy đủ.
- [ ] AC2. Mỗi thay đổi được giữ có số đo kèm khoảng dao động; success rate không giảm quá ngưỡng tương đối của Step 012.
- [ ] AC3. Thí nghiệm tool search native có kết quả so sánh 4 chỉ số. Nếu giữ: có ADR mới và cờ cấu hình mặc định khớp ADR. Nếu không: cờ mặc định tắt (hoặc code bị gỡ), báo cáo ghi lý do.
- [ ] AC4. Mọi model đã đo có `eval.success_rate`, `eval.tool_call_error_rate`, `eval.updated` khác null trong tệp dữ liệu eval; test của Step 026 pass với dữ liệu mới; quét tệp không thấy `api_key`.
- [ ] AC5. ADR hiệu chỉnh OQ-12 có trong decisions.md; cấu hình mặc định khớp ADR.
- [ ] AC6. Test cache của adapter (Step 023) vẫn pass: prefix L0–L3 giống byte giữa các lượt trong fixture; danh sách tool không đổi trong phiên (assertion của ScriptedProvider).
- [ ] AC7. `python -m pytest python -q` (không live) pass; `ruff check .` và `ruff format --check .` sạch.

## 8. Testing

- **Đo:** eval runner (Step 044) trên eval v1 tập chính, ≥3 lần mỗi cấu hình.
- **Hồi quy:** toàn bộ test không live sau mỗi thay đổi được giữ; test byte prefix của adapter.
- **Lệnh:** `python -m pytest python -q`; `ruff check .`; `ruff format --check .`; lệnh eval runner ghi trong báo cáo.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P7 |
