# Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)

> **Giai đoạn:** E — Nâng cao · **Khối:** P3 — Tool System & Skills · **Phân loại:** Core · **Ánh xạ:** P3-05; M3; [roadmap](../../planning/roadmap.md) Phase 3; [testing/strategy](../../testing/strategy.md) §5 mục 5; [benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §5–§6; ADR-005; ADR-036
> **Cổng giai đoạn:** [Step 045 – Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2)](STEP_045_phase2_exit_m2.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có bộ test chọn tool 20–30 yêu cầu cho mỗi tool group, chạy với model thật ít nhất 3 lần, đo tool selection accuracy và cache hit rate khi bật khám phá tool. Đối chiếu từng điều kiện của khối P3 với bằng chứng, chốt `pinned_extra` theo provider (phần theo dõi của ADR-005), ghi báo cáo M3 và mở cổng khối P4.

## 2. Description

Roadmap Phase 3 có hai điều kiện chuyển phase và một đầu ra bắt buộc (bảng dưới). Ngưỡng độ chính xác lấy từ Step 012 ([ISSUES I-13](../ISSUES.md#i-13)); cache hit rate = `cache_read / input` theo benchmark §5, tính bằng metrics của Step 044. Giao thức chạy theo benchmark §6: cùng model, cùng ngân sách, cùng tập task, ≥3 lần, ghi đủ cấu hình, tách cột "tự đo" và "bên thứ ba".

Bench chọn tool chỉ cần biết model chọn tool nào, không cần tool chạy thật. Harness dùng một hook Python `pre_tool_call` (Step 051) đặt trong `python/bench/tool_selection/`: ghi lại tool thật đầu tiên (không phải meta-tool) mà model gọi, rồi chặn mọi lời gọi đó để không có hiệu ứng `[ĐỀ XUẤT]`. Cách này chỉ dùng bề mặt sẵn có của sản phẩm, không thêm chế độ đặc biệt vào lõi. Runner là công cụ dev trong `python/bench/`, không phải CLI sản phẩm ([ISSUES I-10](../ISSUES.md#i-10)).

| Điều kiện (roadmap Phase 3) | Cách kiểm | Tiêu chí | Bằng chứng |
|---|---|---|---|
| Độ chính xác chọn tool đạt ngưỡng đặt sau baseline | `python/bench/tool_selection/`, model thật, ≥3 lần mỗi provider dùng cho M3 | Trung bình ≥ ngưỡng của Step 012 | — |
| Tỷ lệ cache hit không giảm khi bật khám phá tool | Eval v0 cùng model và tập task với M2, cấu hình Phase 3 (mọi group đăng ký, meta-tool bật), ≥3 lần | Trung bình ≥ trung bình M2 trừ biên dao động đặt ở Step 012 (nếu Step 012 không đặt biên: trừ một độ lệch chuẩn của các lần chạy M2 `[ĐỀ XUẤT]`) | — |
| Đầu ra: ít nhất một tool group phát triển ngoài repo lõi được nạp mà không sửa lõi | [Step 056](STEP_056_external_plugin_sample_guide.md) | Step 056 `COMPLETED`, output kiểm diff rỗng | — |

**Trong phạm vi:**
- Bộ dữ liệu và runner chọn tool; chạy đo với model thật.
- So sánh cache hit với M2; kiểm conformance của mọi group; chốt `pinned_extra`.
- Báo cáo M3; cập nhật PROGRESS.md và roadmap.md.

**Ngoài phạm vi:**
- Tối ưu cache và ánh xạ khám phá sang cơ chế native của provider: [Step 086](STEP_086_cost_cache_registry_calibration.md).
- Sửa lỗi phát hiện được: đưa vào Step liên quan hoặc Step chèn.

## 3. Tasks

1. Tạo `python/bench/tool_selection/data/<group>.json` cho `operating_system`, `search`, `shell`, `git`, `build_test`, `package` và group ngoài `dotnet_inspect`: mỗi group 20–30 yêu cầu bằng ngôn ngữ tự nhiên (tiếng Việt có dấu, không dấu và tiếng Anh), mỗi yêu cầu có `expected` (tên `group.tool`) và tuỳ chọn `accepted` (tool thay thế chấp nhận được, kèm lý do). Workspace là repo tổng hợp `python/bench/tool_selection/workspace/` (C#/.NET, PL/SQL Oracle, Python theo ADR-027), không chứa code nội bộ ([ISSUES I-12](../ISSUES.md#i-12)).
2. Viết script kiểm dữ liệu: mọi `expected`/`accepted` tồn tại trong registry của cấu hình M3; không yêu cầu trùng lặp; số yêu cầu mỗi group trong khoảng 20–30.
3. Viết `python/bench/tool_selection/runner.py`: mỗi yêu cầu chạy một job mới trên bản sao workspace; hook ghi nhận ở mục 2; dừng job khi đã ghi nhận hoặc sau 6 lượt; kết quả đúng khi tool ghi nhận thuộc `expected ∪ accepted`. Ghi theo từng yêu cầu: tool chọn, số lượt khám phá, lỗi khám phá (chỉ số của Step 048).
4. Chạy runner với mỗi provider dùng cho M3, ≥3 lần. Báo cáo accuracy theo group và theo provider (trung bình, min–max), số lượt khám phá trung bình, `discovery_error_rate`.
5. Chạy eval v0 bằng runner của Step 044 với cấu hình Phase 3, cùng model và tập task như M2, ≥3 lần. Tính cache hit rate và đặt cạnh số M2; ghi kèm success rate và chi phí để thấy tác động phụ.
6. Chốt `pinned_extra`: từ số đo Task 4 và đề xuất tạm của Step 048, quyết định cho từng provider (cần hay không, tool nào); cập nhật hồ sơ provider trong defaults config; nếu đổi `pinned_extra` thì chạy lại Task 4 cho provider đó.
7. Chạy `python -m shiro.tools.conformance` cho mọi tool group (4 group cơ bản, `build_test`, `package`, `dotnet_inspect`); lưu báo cáo JSON.
8. Kiểm tính năng Phase 3 của roadmap: plugin loader (047), giao thức khám phá (048), runtime MCP (049), conformance (050), Hook Bus (051), skills + 3–5 skill (052), `build_test` (053); và Step 054, 055 đã `COMPLETED`.
9. Viết báo cáo M3 tại `docs/testing/reports/m3.md` (quy ước [README](../README.md) §7; cùng định dạng với báo cáo M2 của Step 045), kết quả máy sinh ra tại `python/bench/results/`: cấu hình đầy đủ theo benchmark §6, bảng điều kiện ở mục 2 có cột bằng chứng đã điền, phân tích các yêu cầu chọn sai (theo group, theo provider) làm đầu vào cho Phase 4.
10. Không đạt điều kiện nào: ghi nguyên nhân, tạo việc sửa trong Step liên quan hoặc Step mới (quy tắc [README](../README.md) §6), giữ Step này ở `IN_PROGRESS`. Đạt hết: cập nhật PROGRESS.md (mở cổng khối P4) và trạng thái M3 trong roadmap.md.

## 4. Technical Requirements

- **Dữ liệu:** JSON UTF-8, mỗi mục `{id, request, expected, accepted?, note?}`; id ổn định để so giữa các lần chạy.
- **Hook bench:** plugin `kind: hook` nằm trong `python/bench/`, nạp bằng cấu hình phía agent của máy chạy bench (thêm thư mục vào `plugins.dirs` qua `~/.shiro/` hoặc lớp biến môi trường của Step 018; repo đích không thêm được, ADR-025); chỉ chặn và ghi nhận, không gửi dữ liệu ra ngoài.
- **Chế độ chạy:** `auto` trong workspace bản sao, `network` deny (như eval của Step 044); không gọi tool có hiệu ứng thật vì hook chặn.
- **Kết quả:** JSON của runner trong `python/bench/results/`; báo cáo Markdown cho người đọc trong `docs/testing/reports/`; event log của từng lần chạy được giữ (đã redact) để debug.
- **Phân lớp:** code trong `python/bench/` dùng API công khai của Runtime, không import module nội bộ ngoài API đó.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 044 – Chỉ số từ event log và eval runner](STEP_044_metrics_eval_runner.md): metrics cache hit, runner eval v0, định dạng báo cáo.
- [Step 048 – Giao thức khám phá tool: meta-tool và tool_search (P3-02)](STEP_048_tool_discovery.md): meta-tool, `pinned_extra`, chỉ số lỗi khám phá theo provider.
- [Step 050 – Bộ conformance cho plugin (P3-04)](STEP_050_plugin_conformance.md): kiểm conformance mọi group.
- [Step 051 – Hook Bus (P3-07)](STEP_051_hook_bus.md): hook `pre_tool_call` cho harness chọn tool.
- [Step 052 – Skills loader và bộ skill đầu tiên (P3-06)](STEP_052_skills_system.md): tính năng skill của Phase 3.
- [Step 053 – Tool group build_test (P3-08)](STEP_053_tools_build_test.md): group `build_test` trong bộ test chọn tool.
- [Step 054 – Quản lý process nền](STEP_054_background_processes.md): tool nền của group `shell`.
- [Step 055 – Tool group package](STEP_055_tools_package.md): group `package` trong bộ test chọn tool.
- [Step 056 – Tool group mẫu ngoài repo lõi (C# qua MCP) và hướng dẫn viết plugin (P3-09)](STEP_056_external_plugin_sample_guide.md): bằng chứng cho đầu ra Phase 3, group `dotnet_inspect`.

**Cổng giai đoạn:** [Step 045 – Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2)](STEP_045_phase2_exit_m2.md).

**Quyết định cần có:** ngưỡng tool selection accuracy và biên dao động cache hit (Step 012); số M2 (Step 045).

**Công cụ / môi trường:** Windows; model thật của các provider dùng cho M3 (có chi phí); .NET SDK (group `dotnet_inspect`).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Dữ liệu | `python/bench/tool_selection/data/`, `python/bench/tool_selection/workspace/` | 20–30 yêu cầu mỗi group, repo tổng hợp |
| Code dev | `python/bench/tool_selection/runner.py`, `python/bench/tool_selection/hooks/` | Runner và hook ghi nhận/chặn |
| Báo cáo | `docs/testing/reports/m3.md` | Bảng điều kiện có bằng chứng, accuracy, cache hit, `pinned_extra`, phân tích lỗi |
| Kết quả | `python/bench/results/` | Kết quả máy sinh ra của runner chọn tool và eval v0 |
| Cấu hình | Hồ sơ provider trong defaults config | `pinned_extra` đã chốt |
| Tài liệu | `docs/dev/PROGRESS.md`, `docs/planning/roadmap.md` | Trạng thái M3, cổng khối P4 |

## 7. Acceptance Criteria

- [ ] AC1. Mỗi group trong Task 1 có 20–30 yêu cầu; script kiểm dữ liệu pass (mọi `expected` tồn tại, không trùng).
- [ ] AC2. Tool selection accuracy trung bình ≥3 lần của mỗi provider dùng cho M3 ≥ ngưỡng Step 012; báo cáo có bảng theo group và theo provider (trung bình, min–max).
- [ ] AC3. Cache hit rate trung bình ≥3 lần với cấu hình Phase 3 ≥ trung bình M2 trừ biên ở mục 2; hai số đặt cạnh nhau trong báo cáo kèm cấu hình chạy.
- [ ] AC4. Step 056 ở trạng thái `COMPLETED`, nhật ký có output kiểm diff rỗng của repo lõi.
- [ ] AC5. Conformance của 7 group ở Task 7 đều exit code 0; báo cáo JSON được lưu.
- [ ] AC6. Quyết định `pinned_extra` cho từng provider (kể cả "không cần") ghi trong báo cáo và có trong defaults config.
- [ ] AC7. Báo cáo M3 có bảng điều kiện ở mục 2 với cột bằng chứng đã điền; Step 046–056 đều `COMPLETED`; PROGRESS.md và roadmap.md đã cập nhật.
- [ ] AC8. `python -m pytest python/tests -q` pass (không tính test `live`); `ruff check .` và `ruff format --check .` sạch (kể cả `python/bench/`); test phân lớp của Step 016 pass.

## 8. Testing

- **Kiểm dữ liệu:** script ở Task 2.
- **Runner:** chạy thử với ScriptedProvider trên 3 yêu cầu (tất định) trước khi chạy model thật; kiểm hook chặn mọi tool thật (workspace bản sao không đổi sau khi chạy).
- **Đo với model thật:** Task 4 và Task 5, ≥3 lần mỗi cấu hình; ghi chi phí.
- **Lệnh:** `python -m pytest python/tests -q`; `python -m shiro.tools.conformance <group dir>`; `ruff check .`; `ruff format --check .`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P3; đổi tên Step |
