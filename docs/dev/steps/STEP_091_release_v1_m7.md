# Step 091 – Báo cáo M7 và phát hành v1.0

> **Giai đoạn:** E — Nâng cao · **Khối:** P7 — Benchmark & Optimization · **Phân loại:** Important · **Ánh xạ:** M7; [roadmap](../../planning/roadmap.md) Phase 7; ADR-036
> **Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có báo cáo M7 (benchmark và tối ưu) đủ bằng chứng, và Shiro v1.0 được phát hành nội bộ: `shiro_api` 1.0; chính sách semver cho `shiro_api` và event schema (có migration khi đổi); gói wheel nội bộ cài được trên Windows sạch theo tài liệu của Step 090; `CHANGELOG.md`; quy trình và checklist phát hành; tag `v1.0.0`. Đây là Step cuối của kế hoạch.

## 2. Description

[roadmap](../../planning/roadmap.md) Phase 7 và milestone M7 "Báo cáo benchmark và tối ưu". [contracts](../../design/contracts.md): `shiro_api: "0.1"`; trước 1.0 mọi thay đổi không tương thích tăng version minor. Ở 1.0 chốt semver: thay đổi không tương thích tăng major. Event schema có version ([agent-runtime](../../architecture/agent-runtime.md) §10); đổi schema phải có migration để replay được log cũ (Step 019 đã từ chối schema mới hơn bằng `UnsupportedSchemaError`).

Phát hành nội bộ (ADR-002); không publish lên kho gói công khai `[ĐỀ XUẤT]`. Phạm vi v1.0 vẫn là Windows native + HTTP API (ADR-022). Push tag cần phê duyệt của chủ dự án (OQ-22). `CHANGELOG.md` ghi rõ các giới hạn bảo mật đã biết mà Step 090 tài liệu hoá: rủi ro còn lại của token HTTP API (ADR-024, [ISSUES I-21](../ISSUES.md#i-21)), sandbox giai đoạn đầu (ADR-026), lệnh shell đọc file bí mật ([ISSUES I-22](../ISSUES.md#i-22)).

**Trong phạm vi:**
- Báo cáo M7; nâng contracts lên 1.0; ADR chính sách version; migration event; đóng gói wheel; cài trên Windows sạch; CHANGELOG; quy trình phát hành; tag.

**Ngoài phạm vi:**
- CLI, đa nền tảng (ADR-022).
- Terminal-Bench nếu Step 085 còn `BLOCKED`: chỉ ghi trạng thái và lý do.

## 3. Tasks

1. Kiểm trước: Step 084, 086, 089, 090 COMPLETED; ghi trạng thái Step 085, 087, 088 vào báo cáo (không chặn phát hành, nhưng mỗi mục phải có trạng thái và lý do).
2. Báo cáo M7: eval v1 tập chính và tập held-out (lần đầu dùng held-out), ≥3 lần, so với baseline mini-swe-agent cùng model (Step 012) và với M2–M6; kết quả tối ưu (Step 086); quyết định OQ-20 (Step 089); Terminal-Bench (Step 085) ở cột tự đo/bên thứ ba, hoặc ghi `BLOCKED` kèm [ISSUES I-01](../ISSUES.md#i-01). Báo cáo ở `docs/testing/reports/m7.md` (quy ước của [docs/dev/README.md](../README.md) §7), kết quả máy của eval runner ở `python/bench/results/`; tách cột "tự đo" và "bên thứ ba"; không chứa code nội bộ.
3. Contracts 1.0: rà contracts.md và schema trong `python/contracts/`; đổi `shiro_api` thành `"1.0"`. Cách xử lý manifest `0.x` (chấp nhận kèm cảnh báo hay từ chối) ghi trong ADR ở task 4 và áp trong plugin loader (Step 047).
4. ADR mới (số kế tiếp trong [decisions.md](../../design/decisions.md)) về chính sách version: `shiro_api` theo semver (MAJOR không tương thích, MINOR thêm tương thích, PATCH sửa lỗi); event schema là số nguyên tăng dần, mỗi lần tăng có hàm migration từ version trước, replay log cũ qua migration, log mới hơn bản hỗ trợ → `UnsupportedSchemaError`; version gói Python.
5. Migration event: `python/runtime/migrations.py` `[ĐỀ XUẤT]` — registry migration theo version, gọi trước reducer khi replay; fixture event schema cũ trong `python/tests/fixtures/events/`.
6. Đóng gói: build wheel không thêm dependency mới nếu được (`pip wheel . --no-deps`); nếu phải thêm công cụ build thì ghim version + hash và ghi lý do (ADR-019). Version gói `1.0.0` trong `python/pyproject.toml`; wheel không chứa `python/tests/`; thư mục dự trù chỉ có README.
7. Cài trên Windows sạch theo `docs/guides/installation.md` (Step 090) từ wheel; smoke: server khởi động, client lấy token theo `operations.md`, request không token bị từ chối, `start_session` với một provider giả (ScriptedProvider qua cấu hình test), một job cấp 0 qua HTTP, `status()` hiện provider đang dùng (ADR-023), dừng server.
8. `CHANGELOG.md` ở gốc repo: mục `1.0.0` liệt kê năng lực theo phase, thay đổi không tương thích so với `0.x`, giới hạn đã biết (chỉ Windows và HTTP API; HTTP API dùng token nhưng process cùng user cố ý đọc file token hoặc bộ nhớ server vẫn là rủi ro còn lại nếu Step 087 chưa xong; sandbox giai đoạn đầu không phải cô lập thật; lệnh shell vẫn có thể đọc file bí mật dù Gate hỏi lại và output được che; Terminal-Bench chưa chạy nếu còn BLOCKED; các OQ còn mở).
9. Quy trình phát hành `docs/dev/RELEASE.md` `[ĐỀ XUẤT]`: checklist (test, ruff, `check_docs`, bộ test bảo mật, smoke eval, CHANGELOG, version, build wheel, cài sạch, tag, phê duyệt push); thêm file vào bảng thành phần của `docs/dev/README.md` §1.
10. Tạo tag annotated `v1.0.0` trên commit phát hành; push tag chỉ sau khi chủ dự án duyệt; ghi hash commit vào nhật ký Step.
11. Cập nhật PROGRESS.md, roadmap.md (M7) và DEVELOPMENT_PLAN.md §2.

## 4. Technical Requirements

**Bảng nội dung M7 và phát hành** (điền cột bằng chứng khi làm):

| # | Hạng mục (roadmap Phase 7 / M7) | Step | Bằng chứng |
|---|---|---|---|
| 1 | Chạy Terminal-Bench 2.0 qua Harbor (tham khảo) | 085 | Báo cáo Terminal-Bench, hoặc trạng thái `BLOCKED` kèm I-01 |
| 2 | Mở rộng eval nội bộ lên v1 | 084 | — |
| 3 | Tối ưu cache và chi phí | 086 | — |
| 4 | Hiệu chỉnh Model Registry (dữ liệu `eval`, OQ-12) | 086 | — |
| 5 | Quyết định OQ-20 | 089 | — |
| 6 | Báo cáo benchmark và tối ưu (M7), gồm held-out | 091 | — |
| 7 | Tài liệu người dùng, vận hành, plugin, giới hạn bảo mật | 090 | — |
| 8 | `shiro_api` 1.0, ADR chính sách version, migration event | 091 | — |
| 9 | Wheel cài được trên Windows sạch, CHANGELOG, tag `v1.0.0` | 091 | — |

**Hành vi:**
- Replay một event log schema cũ: migration chạy theo thứ tự version, rồi tới reducer; kết quả bằng state mong đợi của fixture.
- Plugin loader áp đúng chính sách cho manifest `0.x` theo ADR.

**Bảo mật:**
- Wheel và CHANGELOG không chứa secret, cấu hình provider thật hay code nội bộ (quét trước khi tag).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 084 – Eval nội bộ v1](STEP_084_eval_v1.md): tập chính và held-out cho báo cáo M7.
- [Step 086 – Tối ưu cache, chi phí và hiệu chỉnh Model Registry](STEP_086_cost_cache_registry_calibration.md): kết quả tối ưu, dữ liệu `eval` của registry, giá trị OQ-12 đã hiệu chỉnh.
- [Step 089 – Quyết định ngôn ngữ dài hạn của lõi (OQ-20)](STEP_089_core_language_decision.md): ADR đóng OQ-20 cho báo cáo M7.
- [Step 090 – Tài liệu người dùng, vận hành và phát triển plugin](STEP_090_documentation.md): `installation.md` để cài sạch; mục giới hạn bảo mật cho CHANGELOG.

**Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md).

**Quyết định cần có:** chính sách version (ADR trong Step này); phê duyệt push tag của chủ dự án (OQ-22).

**Công cụ / môi trường:** Windows sạch (VM hoặc user profile mới); model thật cho báo cáo M7; quyền tạo tag trong repo.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Báo cáo | `docs/testing/reports/m7.md` | Eval v1 + held-out, tối ưu, OQ-20, Terminal-Bench |
| Kết quả máy | `python/bench/results/` | Output của eval runner cho tập chính và held-out |
| Contracts | `docs/design/contracts.md`, `python/contracts/` | `shiro_api: "1.0"` |
| Module | `python/runtime/migrations.py` | Migration event schema |
| Gói | `dist/shiro-1.0.0-*.whl` (không commit) | Wheel nội bộ |
| Tài liệu | `CHANGELOG.md`, `docs/dev/RELEASE.md`, `docs/dev/README.md` | Changelog, quy trình và checklist phát hành |
| ADR | `docs/design/decisions.md` | Chính sách version `shiro_api` và event schema |
| Git | tag `v1.0.0` | Tag annotated trên commit phát hành |

## 7. Acceptance Criteria

- [ ] AC1. Bảng ở mục 4 có bằng chứng cho cả 9 dòng (dòng 1 được phép là `BLOCKED` kèm lý do và I-01).
- [ ] AC2. Báo cáo M7 có kết quả tập chính và held-out, ≥3 lần, cấu hình đầy đủ, tách cột tự đo/bên thứ ba, so với baseline Step 012 và M2–M6.
- [ ] AC3. contracts.md và schema có `shiro_api: "1.0"`; test contract pass; manifest `0.x` được xử lý đúng ADR (test của plugin loader).
- [ ] AC4. ADR chính sách version có trong decisions.md. Test migration: replay fixture event schema cũ ra state mong đợi; event schema mới hơn → `UnsupportedSchemaError`.
- [ ] AC5. Wheel `shiro-1.0.0-*.whl` build được; cài trên Windows sạch theo `installation.md`; log smoke qua HTTP (server, request không token bị từ chối, session, job cấp 0, `status()` có provider, dừng) được lưu và dẫn trong nhật ký; log không chứa giá trị token.
- [ ] AC6. `CHANGELOG.md` có mục `1.0.0` với phần giới hạn đã biết; `docs/dev/RELEASE.md` có checklist và mọi mục đã đánh dấu cho bản 1.0.
- [ ] AC7. `git cat-file -t v1.0.0` trả `tag` (tag annotated) trên commit phát hành; nhật ký ghi hash commit và phê duyệt push của chủ dự án.
- [ ] AC8. Trên commit phát hành: `python -m pytest python -q` (không gồm `live`) pass; `ruff check .` và `ruff format --check .` sạch; `python python/scripts/check_docs.py` sạch; test phân lớp của Step 016 và thư mục dự trù chỉ có `README.md`.

## 8. Testing

- **Unit / contract:** migration event với fixture; plugin loader với manifest `0.x` và `1.0`.
- **Cài sạch:** cài wheel trên Windows sạch, chạy smoke qua HTTP.
- **Đo:** eval runner trên eval v1 tập chính và held-out, ≥3 lần.
- **Lệnh:** `python -m pytest python -q`; `ruff check .`; `ruff format --check .`; `python python/scripts/check_docs.py`; `python -m pip wheel python --no-deps -w python/dist`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P7 |
