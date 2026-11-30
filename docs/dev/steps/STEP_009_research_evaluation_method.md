# Step 009 – Nghiên cứu T2: phương pháp đánh giá và cách chạy eval trên Windows

> **Giai đoạn:** D — Evals · **Khối:** P1 — Research & Architecture · **Phân loại:** Core · **Ánh xạ:** P1-12, T2, ADR-018; [benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §2, §4–§6; [ISSUES I-01](../ISSUES.md#i-01), [I-02](../ISSUES.md#i-02); ADR-036
> **Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả) · **Cập nhật:** 2026-11-30

## 1. Objective

Có `docs/research/t2-evaluation-method.md` chốt ba điều: cách đo tác động của một thay đổi harness; format task eval v0 tương thích Harbor; cách chạy eval khi Shiro chỉ chạy trên Windows, gồm kết luận cho rủi ro [ISSUES I-01](../ISSUES.md#i-01) và [I-02](../ISSUES.md#i-02) và cách chạy baseline mini-swe-agent. Có đặc tả format task v0 và một task mẫu chạy tay được: test ẩn FAIL trên snapshot gốc, PASS sau khi áp lời giải.

## 2. Description

ADR-018 yêu cầu eval nội bộ từ Phase 1 và dùng mini-swe-agent làm baseline. [benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §4 đề xuất format task của Harbor để chạy được cả các agent khác. Theo hiểu biết hiện tại, Harbor và Terminal-Bench 2.0 chạy task trong container Linux, mâu thuẫn ADR-022 (I-01); mini-swe-agent chỉ dùng bash, trên Windows phải đi qua Git Bash hoặc môi trường khác (I-02). Step này phải kiểm chứng các giả định đó và chọn phương án.

Step nằm trên đường găng ([DEPENDENCIES](../DEPENDENCIES.md) §3: 009 → 011 → 012 → 013). [Step 085](STEP_085_terminal_bench.md) đang `BLOCKED` chờ kết luận của Step này hoặc một ADR mở phạm vi.

**Trong phạm vi:**
- Đọc Harbor, Terminal-Bench 2.0, SWE-bench bash-only; kiểm chứng giả định của I-01.
- Đánh giá phương án (a) runner riêng trên Windows với format task tương thích Harbor; (b) Windows container; (c) đề xuất ADR mở phạm vi Linux cho eval.
- Phương pháp đo tác động; đặc tả format task v0; cách giữ test ẩn; giao thức chạy; cách chạy baseline trên Windows; một task mẫu.

**Ngoài phạm vi:**
- Tạo bộ task eval v0: [Step 011](STEP_011_eval_v0_dataset.md). Chạy baseline: [Step 012](STEP_012_baseline_and_thresholds.md).
- Code eval runner và chỉ số từ event log: [Step 044](STEP_044_metrics_eval_runner.md). Chạy Terminal-Bench: [Step 085](STEP_085_terminal_bench.md).

## 3. Tasks

1. Đọc nguồn, ghi version và ngày: Harbor (format task, cách chạy agent, cách chấm); Terminal-Bench 2.0 (arXiv 2601.11868, 89 task, [reference-systems](../../research/reference-systems.md) §2); SWE-bench bash-only; mini-swe-agent (môi trường thực thi, cách gọi model, điều kiện kết thúc, giấy phép — [landscape](../../research/landscape.md) §2 ghi "Cần kiểm tra").
2. Kiểm chứng giả định của I-01: Harbor và Terminal-Bench có chạy task ngoài container Linux được không, có hỗ trợ môi trường Windows không. Ghi bằng chứng (đoạn tài liệu hoặc mã nguồn, version).
3. Bảng ba phương án (a), (b), (c) × tiêu chí: khả thi trên máy của team (máy dev là Windows 10 Home, không có Hyper-V), chi phí dựng, độ trung thực so với Harbor, ảnh hưởng tới Step 044 và 085. Chọn một phương án cho eval nội bộ. Nếu chọn (b) hoặc (c): soạn đề xuất ADR để chủ dự án quyết định. Step 085 giữ `BLOCKED` cho tới khi có ADR chọn (b) hoặc (c).
4. Phương pháp đo tác động của một thay đổi: so sánh cặp trên cùng task, cùng model, cùng ngân sách (benchmark §2); ≥3 lần mỗi cấu hình; báo trung bình và min–max; một quy tắc kết luận "khác biệt thật" viết thành thủ tục cụ thể `[ĐỀ XUẤT]` (ví dụ khoảng min–max không chồng nhau, hoặc bootstrap theo task với số lần lặp và mức tin cậy ghi rõ). Smoke 5–10 task cho mỗi thay đổi harness, toàn bộ eval khi đạt milestone (§6). Chỉ số chính là task success rate, kèm false completion, token, chi phí, thời gian (§5).
5. Đặc tả format task v0 tương thích Harbor, đặt ở `docs/testing/eval-task-format.md` `[ĐỀ XUẤT]`: cấu trúc thư mục (khuôn ở mục 4); file metadata (dùng định dạng của Harbor nếu tương thích; nếu không thì JSON theo ADR-031 — ghi rõ); bảng trường gồm `id`, mô tả công việc, snapshot (commit hoặc archive kèm hash), lệnh dựng môi trường trên Windows, lệnh chấm, tiêu chí, nhãn (`stack`, `type` theo 8 loại ở benchmark §4, `difficulty`, `parallelizable`), `held_out`, timeout; cách chấm loại "câu hỏi định vị code" bằng đáp án đối chiếu thay vì test.
6. Quy định cách giữ test ẩn khỏi agent (mục 4).
7. Giao thức chạy (benchmark §6): ≥3 lần mỗi cấu hình; bản ghi cấu hình gồm commit Shiro, provider (`id` trong danh sách provider, ADR-023), model và version trả về, version registry, ngân sách, chế độ tự chủ, OS, shell (PowerShell hay Git Bash, I-02), nhiệt độ hoặc seed nếu provider hỗ trợ, thời điểm chạy, version bộ task; báo cáo tách cột "tự đo" và "bên thứ ba công bố".
8. Baseline mini-swe-agent trên Windows: chạy thử trên task mẫu (Task 9) qua Git Bash hoặc phương án thay thế; ghi cấu hình cần thiết (chỉ cấu hình, không sửa mã upstream) và giới hạn gặp phải. Theo hiểu biết hiện tại mini-swe-agent gọi model qua LiteLLM — kiểm lại. Nếu đúng: cài trong venv riêng cho eval, ghim version và hash, tránh 1.82.7 và 1.82.8 ([reference-systems](../../research/reference-systems.md) §2), không thêm vào requirements của Shiro.
9. Tạo một task mẫu không chứa code nội bộ: một project Python nhỏ chỉ dùng stdlib, đặt ở `python/bench/tasks/sample_001/` `[ĐỀ XUẤT]`, đúng đặc tả Task 5 (snapshot, mô tả, test ẩn, lời giải tham chiếu, metadata). Kèm hướng dẫn chạy tay trong PowerShell: chép snapshot ra thư mục tạm → chạy test ẩn → FAIL; áp lời giải → chạy lại → PASS.
10. Viết báo cáo `docs/research/t2-evaluation-method.md`. Cập nhật I-01 và I-02 trong [ISSUES.md](../ISSUES.md) (kết luận, link báo cáo); nếu kết luận khác giả định của I-01, cập nhật lý do `BLOCKED` trong file Step 085. Nếu tạo `docs/testing/eval-task-format.md`, thêm vào cây "Cấu trúc" của [docs/README.md](../../README.md) và link từ benchmark §4.

## 4. Technical Requirements

**Khuôn cấu trúc task `[ĐỀ XUẤT]`** (tên file theo Harbor nếu tương thích — kiểm lại ở Task 1):

```
<task_id>/
├── task.<định dạng>     # metadata và nhãn
├── instruction.md       # mô tả giao cho agent
├── snapshot.<ref>       # commit hoặc archive + hash
├── environment/         # lệnh dựng môi trường trên Windows
├── tests/               # test ẩn, không giao cho agent
└── solution/            # lời giải tham chiếu (patch)
```

**Hành vi chấm:**
- Môi trường chấm sạch: snapshot gốc + thay đổi của agent + test ẩn. Exit code 0 của lệnh chấm = pass. Có timeout.
- Task "câu hỏi định vị code": so câu trả lời với đáp án theo quy tắc ghi trong đặc tả (ví dụ đúng file, hoặc đúng file và symbol).

**Giữ test ẩn:**
- Test không nằm trong snapshot giao cho agent và chỉ được chép vào sau khi agent kết thúc.
- Runner kiểm agent không sửa file test.
- Giai đoạn đầu chưa có cô lập thật (ADR-026: chỉ xin phép trước lệnh + Job Object), nên runner còn kiểm log lệnh hoặc trajectory: nếu agent truy cập đường dẫn chứa test ẩn thì run bị đánh dấu không hợp lệ.

**Windows:**
- Lệnh dựng và lệnh chấm chạy được trong `powershell.exe` 5.1 (hoặc Git Bash nếu chọn — ADR-026) trên Windows native; không phụ thuộc ổ đĩa hay đường dẫn tuyệt đối cố định.

**Bảo mật:**
- Đặc tả và task mẫu không chứa code nội bộ ([ISSUES I-12](../ISSUES.md#i-12)). Key model chỉ đọc từ biến môi trường.

## 5. Dependencies

**Step phụ thuộc:** Không có.

**Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả).

**Quyết định cần có:** Không bắt buộc. Chọn phương án (b) hoặc (c) cần ADR do chủ dự án duyệt.

**Công cụ / môi trường:** Windows; Git Bash (thử mini-swe-agent); Python; mạng; key của một provider trong danh sách dự kiến của team (ADR-023) cho vài lần chạy thử baseline trên task mẫu.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Tài liệu | `docs/research/t2-evaluation-method.md` | Kết luận I-01, I-02; bảng phương án; phương pháp đo tác động; giao thức chạy; cách chạy baseline trên Windows |
| Tài liệu | `docs/testing/eval-task-format.md` `[ĐỀ XUẤT]` | Đặc tả format task v0 và cách giữ test ẩn |
| Task mẫu | `python/bench/tasks/sample_001/` `[ĐỀ XUẤT]` | Task mẫu stdlib, chạy tay được |
| Tài liệu | `docs/dev/ISSUES.md`, `docs/dev/steps/STEP_085_terminal_bench.md`, `docs/README.md`, `docs/testing/benchmark-and-metrics.md` | Kết luận I-01/I-02, lý do BLOCKED của Step 085, link tới đặc tả |

## 7. Acceptance Criteria

- [ ] AC1. Báo cáo có kết luận về giả định của I-01, kèm bằng chứng (nguồn, version), và bảng 3 phương án (a), (b), (c); một phương án được chọn cho eval nội bộ.
- [ ] AC2. Có phương pháp đo tác động, trong đó quy tắc kết luận "khác biệt thật" được viết thành công thức hoặc thủ tục cụ thể.
- [ ] AC3. Đặc tả format task v0 có bảng trường (tên, kiểu, bắt buộc, ý nghĩa) và có quy định giữ test ẩn ở mục 4.
- [ ] AC4. Task mẫu tồn tại; làm theo hướng dẫn thì test ẩn FAIL trên snapshot gốc và PASS sau khi áp lời giải. Báo cáo ghi lệnh đã chạy và exit code của cả hai lần.
- [ ] AC5. Có kết luận cho việc chạy mini-swe-agent trên Windows: chạy được task mẫu qua Git Bash (kèm cấu hình và log rút gọn), hoặc lý do không chạy được và phương án thay thế.
- [ ] AC6. I-01 và I-02 trong ISSUES.md có kết luận và link báo cáo; trạng thái và lý do `BLOCKED` của Step 085 khớp kết luận.
- [ ] AC7. `python/` và `python/requirements*.txt` không đổi; task mẫu chỉ dùng stdlib; `ruff check bench` sạch.

## 8. Testing

- **Unit:** Không áp dụng (Step nghiên cứu).
- **Integration:** chạy task mẫu theo hướng dẫn trong PowerShell, ví dụ `python -m pytest <thư mục tạm>\tests -q` trên snapshot gốc → exit code khác 0; sau khi áp lời giải → `0`. Chạy mini-swe-agent trên task mẫu một lần với một provider trong danh sách dự kiến của team.
- **Lệnh:** `ruff check bench`; `git status --porcelain` → chỉ có file dưới `docs/` và `python/bench/tasks/`.
- **Kiểm tra thủ công:** một người không tham gia viết task mẫu làm theo hướng dẫn và lặp lại được kết quả FAIL/PASS.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn D, khối P1 |
