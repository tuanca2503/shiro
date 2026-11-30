# Step 084 – Eval nội bộ v1

> **Giai đoạn:** E — Nâng cao · **Khối:** P7 — Benchmark & Optimization · **Phân loại:** Important · **Ánh xạ:** [roadmap](../../planning/roadmap.md) Phase 7; [benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §4; ADR-036
> **Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Eval nội bộ v1 có từ 50 task trở lên ở tập chính, cộng một tập held-out tách riêng, cùng format với eval v0 để eval runner của Step 044 chạy được mà không phải sửa. Các task bổ sung lấp đúng những loại mà báo cáo M2–M6 cho thấy còn thiếu. Step 085, 086, 088, 089 và 091 dùng bộ này.

## 2. Description

[benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §4: v1 ≥50 task (Phase 7); nguồn là bug, feature, refactor thật từ repo nội bộ; mỗi task gồm snapshot, mô tả, test ẩn, tiêu chí, nhãn (stack, loại, độ khó, song song hoá được); phân loại gồm sửa bug, feature nhỏ, refactor, viết test, nhiều file, tác vụ dài, database, câu hỏi định vị code; chống nhiễm dữ liệu bằng repo không công khai và tập held-out.

Stack đã chốt ở ADR-027 (đóng OQ-05): C#/.NET, PL/SQL Oracle, Python; hoãn PostgreSQL, React/React Native, C++. Danh sách eval và danh sách skill dùng chung ở MVP; đổi stack cần ADR mới. Task database chỉ gồm PL/SQL Oracle.

Lưu trữ theo [ISSUES I-12](../ISSUES.md#i-12): task nằm ở repo riêng private; repo Shiro chỉ chứa runner, đặc tả format và báo cáo tổng hợp không chứa code nội bộ.

**Trong phạm vi:**
- Chọn loại task cần bổ sung; tạo và kiểm từng task; tập held-out; cập nhật mô tả bộ task; tương thích runner.

**Ngoài phạm vi:**
- Chạy eval để tối ưu: [Step 086](STEP_086_cost_cache_registry_calibration.md); báo cáo M7: [Step 091](STEP_091_release_v1_m7.md).
- Terminal-Bench: [Step 085](STEP_085_terminal_bench.md).

## 3. Tasks

1. Tổng hợp từ báo cáo M2–M6: loại task, stack, độ khó còn thiếu hoặc quá ít; nhóm lỗi hay gặp cần task kiểm tra; nhu cầu của Step 086 (task dài để đo cache), 088 (task lặp lại giữa các phiên), 089 (task đo overhead), M6 (task song song hoá được). Ghi bảng "loại → số task v0 → số task v1 dự kiến → nguồn/lý do" vào mô tả bộ task.
2. Chốt kích thước và cách chọn tập held-out theo phương pháp của Step 009; nếu Step 009 chưa quy định, chủ dự án chốt trước khi tạo task. Held-out không dùng để chỉnh prompt, skill hay cấu hình; chỉ dùng cho báo cáo milestone (M7).
3. Tạo task theo đúng format v0 (Step 009/011): snapshot, mô tả, test ẩn, tiêu chí, lời giải tham chiếu, nhãn. Task chỉ thuộc ba stack của ADR-027.
4. Kiểm từng task bằng script của Step 011 (hoặc script mới trong `python/bench/`) chạy trên Windows: test ẩn fail trên snapshot gốc và pass sau khi áp lời giải tham chiếu. Task không đạt bị loại, ghi lý do.
5. Kiểm trùng lặp và rò lời giải: không task nào trùng snapshot + mô tả với v0 (trừ khi giữ lại có chủ đích, ghi rõ); mô tả task không chứa lời giải; snapshot không chứa file bí mật (danh sách mẫu của security §4.5).
6. Cập nhật mô tả bộ task (trong repo eval) và benchmark §4 nếu quy mô hoặc phân loại khác tài liệu.
7. Tương thích runner: chạy eval runner (Step 044) ở chế độ smoke trên 5 task v1 và kiểm format toàn bộ; nếu phải đổi format thì tăng version format và giữ runner đọc được v0. Kết quả máy của lần chạy smoke lưu ở `python/bench/results/`; tóm tắt cho người đọc (nếu có) ở `docs/testing/reports/` theo quy ước của [docs/dev/README.md](../README.md) §7, không chứa code nội bộ.
8. Bảo mật: không đưa code nội bộ vào repo Shiro; repo Shiro chỉ nhận số liệu tổng hợp (I-12).

## 4. Technical Requirements

**Format và nhãn:**
- Mỗi task có `id`, `stack`, `category` (theo benchmark §4), `difficulty`, `parallelizable`, `split` (`main` | `heldout`), version format.
- Script kiểm task xuất kết quả máy đọc được (mỗi task: fail trên gốc, pass với lời giải, thời gian) và lưu cùng commit của repo eval.

**Bảo mật:**
- Snapshot đã quét file bí mật và secret trước khi đưa vào repo eval; Redactor (Step 017) chạy trên mô tả task.

**Giới hạn và hiệu năng:**
- Thời gian chạy test ẩn của từng task được ghi lại để eval runner đặt timeout; task có test ẩn quá lâu hoặc flaky (khác kết quả giữa 2 lần chạy) bị loại.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 011 – Xây eval v0: bộ task nội bộ (P1-08)](STEP_011_eval_v0_dataset.md): format task, script kiểm task, repo eval, mô tả bộ task v0.
- [Step 044 – Chỉ số từ event log và eval runner](STEP_044_metrics_eval_runner.md): eval runner phải chạy được v1; chỉ số dùng để chọn loại task cần bổ sung.

**Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md).

**Quyết định cần có:** ADR-027 (Accepted: stack MVP C#/.NET, PL/SQL Oracle, Python); kích thước held-out (Step 009 hoặc chủ dự án); nơi lưu task ([ISSUES I-12](../ISSUES.md#i-12)).

**Công cụ / môi trường:** Windows; SDK/công cụ build của các stack đã chốt; quyền truy cập repo nội bộ và repo eval private.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Dữ liệu | Repo eval private (Step 011) | ≥50 task tập chính + tập held-out |
| Tài liệu | Mô tả bộ task trong repo eval | Bảng loại → số task, nguồn bổ sung, cách chọn held-out |
| Script | `python/bench/` (nếu script của Step 011 phải sửa) | Kiểm task: fail trên gốc, pass với lời giải |
| Tài liệu | `docs/testing/benchmark-and-metrics.md` | §4 nếu quy mô/phân loại khác |

## 7. Acceptance Criteria

- [ ] AC1. Repo eval có ≥50 task ở tập chính và một tập held-out tách riêng (`split: heldout`), kích thước theo quyết định ở task 2.
- [ ] AC2. Log của script kiểm task: 100% task (chính + held-out) fail trên snapshot gốc và pass với lời giải tham chiếu; log lưu kèm commit của repo eval.
- [ ] AC3. Mỗi loại trong benchmark §4 có ít nhất một task, trừ loại chủ dự án loại trừ có ghi lý do; mỗi task có đủ nhãn `stack`, `category`, `difficulty`, `parallelizable`; mọi giá trị `stack` thuộc {C#/.NET, PL/SQL Oracle, Python} (ADR-027) và ba stack đều có task.
- [ ] AC4. Mô tả bộ task có bảng loại → số task v0/v1 và nguồn (báo cáo M2–M6) cho từng bổ sung.
- [ ] AC5. Eval runner chạy smoke 5 task v1 mà không sửa code runner, hoặc chỉ với thay đổi đã tăng version format và vẫn đọc được v0: `python -m pytest python/tests/integration/bench -q` pass.
- [ ] AC6. `git ls-files` của repo Shiro không có file nào của task nội bộ; chỉ có runner, đặc tả format và báo cáo tổng hợp.

## 8. Testing

- **Kiểm task:** script kiểm chạy trên toàn bộ task (chính + held-out), hai lần để phát hiện flaky.
- **Runner:** `python -m pytest python/tests/integration/bench -q`; smoke eval 5 task với model thật (ghi cấu hình).
- **Lệnh:** `python -m pytest python/tests/integration/bench -q`; `ruff check .` (nếu sửa `python/bench/`).
- **Kiểm tra thủ công:** người thứ hai đọc ngẫu nhiên 10 mô tả task, xác nhận không lộ lời giải và đủ rõ để làm.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P7 |
