# Step 094 – Kết thúc giai đoạn B: demo plugin và nhóm công việc

> **Giai đoạn:** B — Plugin hoá và nhóm công việc · **Khối:** P3 — Tool System & Skills · **Phân loại:** Core · **Ánh xạ:** ADR-035, ADR-036; [roadmap](../../planning/roadmap.md) giai đoạn B
> **Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có bằng chứng cho các điều kiện kết thúc giai đoạn B của roadmap: bật, tắt team và tool group bằng cấu hình mà không sửa code; nạp một tool group viết ở thư mục riêng mà không sửa lõi; bộ conformance pass cho mọi plugin đi kèm. Ghi báo cáo và mở cổng giai đoạn C.

## 2. Description

ADR-035 đặt mục tiêu "gần như mọi thứ là plugin": nhóm công việc và tool bật, tắt, thêm mới được, phát triển độc lập với lõi. Step này kiểm mục tiêu đó bằng demo thật, không thêm tính năng mới.

| Điều kiện (roadmap giai đoạn B) | Cách kiểm | Bằng chứng |
|---|---|---|
| Tắt team hay tool group bằng cấu hình | Tắt `team:analysis` và `tool-group:git` trong `~/.shiro/config.json`, mở session mới | — |
| Nạp tool group ở thư mục riêng | Tool group mẫu ngoài `python/`, chỉ import `shiro.contracts` | — |
| Conformance pass | Chạy bộ conformance của Step 050 cho mọi plugin đi kèm | — |

**Trong phạm vi:** demo, báo cáo, cập nhật PROGRESS.md và roadmap.md.

**Ngoài phạm vi:** sửa lỗi phát hiện được: đưa vào Step liên quan hoặc Step mới.

## 3. Tasks

1. Viết tool group mẫu trong một thư mục tạm ngoài `python/` (fixture `python/tests/fixtures/external_plugin/` được chép ra thư mục tạm khi test): một tool đọc, có `manifest.json`, chỉ import `shiro.contracts`. Khai thư mục đó trong `plugins.dirs`, mở session, xác nhận tool xuất hiện và gọi được; `git diff --stat -- python` rỗng.
2. Tắt `team:analysis` và `tool-group:git` trong cấu hình, mở session mới: team không còn trong mô tả `delegate`, tool `git` không còn trong registry; bật lại thì xuất hiện lại.
3. Chạy bộ conformance của Step 050 cho mọi plugin đi kèm (tool group, team, skill, provider) và lưu báo cáo JSON.
4. Demo với model thật: người dùng gửi việc từ client qua HTTP API; agent gốc giao một việc cho team `code` rồi team `test` bằng `delegate` (Step 093), ghi event log đã redact.
5. Kiểm mọi Step của giai đoạn B đã `COMPLETED`.
6. Viết báo cáo `docs/testing/reports/stage-b.md` với bảng điều kiện ở mục 2 có cột bằng chứng; cập nhật PROGRESS.md (mở cổng giai đoạn C) và roadmap.md.

## 4. Technical Requirements

- Tool group mẫu không được import module nào ngoài `shiro.contracts` và thư viện chuẩn (test AST).
- Demo với model thật dùng provider do chủ dự án chọn (ADR-023); event log trong báo cáo đã qua Redactor.
- Kết quả máy sinh ra đặt ở `python/bench/results/`; báo cáo cho người đọc ở `docs/testing/reports/` (README §7).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 023 – Adapter anthropic (P2-05)](STEP_023_adapter_anthropic.md): provider dạng plugin.
- [Step 024 – Adapter gemini (P2-05)](STEP_024_adapter_gemini.md): provider dạng plugin.
- [Step 046 – Nghiên cứu T9: ranh giới mở rộng và tin cậy plugin; chốt OQ-15](STEP_046_research_extension_trust.md): quy tắc tin cậy thư mục plugin.
- [Step 047 – Plugin loader và validate manifest (P3-01)](STEP_047_plugin_loader.md): nạp, bật, tắt plugin.
- [Step 048 – Giao thức khám phá tool: meta-tool và tool_search (P3-02)](STEP_048_tool_discovery.md): tool của plugin mới được khám phá.
- [Step 050 – Bộ conformance cho plugin (P3-04)](STEP_050_plugin_conformance.md): bộ conformance.
- [Step 051 – Hook Bus (P3-07)](STEP_051_hook_bus.md): plugin loại `hook`.
- [Step 052 – Skills loader và bộ skill đầu tiên (P3-06)](STEP_052_skills_system.md): plugin loại `skill`.
- [Step 053 – Tool group build_test (P3-08)](STEP_053_tools_build_test.md): tool cho team `test`.
- [Step 054 – Quản lý process nền](STEP_054_background_processes.md): tool nền của group `shell`.
- [Step 076 – Team Registry và team plugin (P6b)](STEP_076_team_registry_plugins.md): team `code`, `test`, `analysis`.
- [Step 093 – Delegate một cấp, chạy tuần tự](STEP_093_delegate_single_level.md): giao việc cho team.

**Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md).

**Quyết định cần có:** ADR-035, ADR-036; ADR đóng OQ-15 (Step 046).

**Công cụ / môi trường:** Windows; một provider thật cho demo (có chi phí).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Fixture | `python/tests/fixtures/external_plugin/` | Tool group mẫu ngoài lõi |
| Test | `python/tests/e2e/test_stage_b.py` | Bật/tắt plugin, plugin ngoài lõi |
| Báo cáo | `docs/testing/reports/stage-b.md` | Bảng điều kiện có bằng chứng |
| Tài liệu | `docs/dev/PROGRESS.md`, `docs/planning/roadmap.md` | Mở cổng giai đoạn C |

## 7. Acceptance Criteria

- [ ] AC1. Tool group ở thư mục ngoài `python/` được nạp và gọi được; `git diff --stat -- python` rỗng; test AST xác nhận nó chỉ import `shiro.contracts` và thư viện chuẩn.
- [ ] AC2. Tắt `team:analysis` và `tool-group:git` bằng cấu hình → session mới không có team và tool đó; bật lại → có lại; không sửa dòng code nào.
- [ ] AC3. Bộ conformance exit code 0 cho mọi plugin đi kèm; báo cáo JSON được lưu.
- [ ] AC4. Demo với model thật: agent gốc `delegate` tới team `code` rồi `test`, việc gửi từ client qua HTTP API; event log (đã redact) có trong báo cáo.
- [ ] AC5. Mọi Step của giai đoạn B ở trạng thái `COMPLETED`; báo cáo `stage-b.md` có bảng điều kiện với cột bằng chứng đã điền; PROGRESS.md ghi cổng giai đoạn C đã mở.

## 8. Testing

- **E2E:** `python -m pytest python/tests/e2e/test_stage_b.py -q` (provider giả); demo với model thật chạy tay, ghi vào báo cáo.
- **Lệnh:** `python -m shiro.tools.conformance <plugin dir>` cho từng plugin đi kèm.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-30 | NOT_STARTED | Tạo Step theo ADR-036 |
