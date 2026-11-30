# Step 066 – Chữ ký lỗi, failure memory và phát hiện không tiến triển

> **Giai đoạn:** E — Nâng cao · **Khối:** P5 — Testing & Self-Correction · **Phân loại:** Core · **Ánh xạ:** [evaluation-engine](../../architecture/evaluation-engine.md) §4.4, §5; [context-and-memory](../../architecture/context-and-memory.md) §4.5; ADR-017; OQ-12; ADR-036
> **Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Mỗi lỗi kiểm chứng được chuẩn hoá thành một chữ ký ổn định: cùng lỗi thì cùng chữ ký dù số dòng, thời gian hay đường dẫn tạm khác nhau; lỗi khác thì khác chữ ký. Mỗi lần thử sửa được ghi bằng `attempt_recorded` và hiển thị trong L4 dưới dạng failure memory, để agent không lặp lại cách sửa đã thất bại. Cùng chữ ký lặp lại tới ngưỡng (OQ-12) → `no_progress`, Agent Core dừng job ở `escalated: no_progress`. Failure memory được tái dựng từ event khi resume.

## 2. Description

[evaluation-engine.md](../../architecture/evaluation-engine.md) §4.4: chữ ký chuẩn hoá loại lỗi, vị trí và id test, loại bỏ số dòng, thời gian, đường dẫn tạm; một chữ ký lặp lại ≥2 lần trong cùng job → `no_progress`, ngưỡng theo OQ-12. [context-and-memory.md](../../architecture/context-and-memory.md) §4.5: failure memory nằm ở L4, nguồn từ Evaluation Engine, sống trong một job; mỗi mục gồm chữ ký lỗi, cách sửa đã thử, kết quả. Điều kiện dừng `escalated: no_progress` đã có trong bảng của Agent Core (agent-core §4.3); Step này cung cấp tín hiệu.

Chữ ký chỉ dựa trên các thành phần có cấu trúc (loại lỗi, vị trí không kèm số dòng, id test), không dựa trên toàn văn thông báo, để thay đổi giá trị trong assertion không tạo chữ ký mới. Lỗi mang nhãn quy trách nhiệm `pre_existing` hoặc `flaky` của [Step 065](STEP_065_baseline_regression_gates.md) không được tính, vì không phải hậu quả của cách sửa. Thành phần chữ ký và ngưỡng dừng lấy căn cứ từ nghiên cứu T5 ở Task 1; T5 không có Step riêng.

**Trong phạm vi:** nghiên cứu T5; `signature(failure)`; chuẩn hoá theo stack; `record_attempt` và `attempt_recorded`; mục failure memory trong L4; quy tắc `no_progress`; tái dựng khi resume; số liệu cho repeated-fix rate.

**Ngoài phạm vi:**
- Dừng giữa các vòng của workflow nhiều stage: [Step 078](STEP_078_workflow_large_project.md) dùng chữ ký của Step này.
- Báo cáo escalate gửi người: [Step 068](STEP_068_escalation_flow.md).
- Memory dài hạn qua nhiều job: [Step 088](STEP_088_long_term_memory.md).

## 3. Tasks

1. Nghiên cứu T5 (research/landscape.md §3: bằng chứng, chống lặp, khi nào dừng; đối tượng chính là phân loại lỗi của Terminal-Bench, Continue, Copilot), vì T5 không có Step riêng (DEPENDENCIES.md §6). Câu hỏi: các hệ thống phân loại lỗi và nhận diện "cùng một lỗi" thế nào, ghi lại cách đã thử ra sao, dùng tín hiệu gì để dừng hoặc hỏi người, ngưỡng lặp bao nhiêu thì dừng. Ghi kết quả vào `docs/research/t5-verification.md` kèm nguồn, đề xuất thành phần của chữ ký lỗi và giá trị ngưỡng `no_progress` (đầu vào cho OQ-12, so với giá trị tạm của Step 012). Các Task sau dùng báo cáo này làm căn cứ; chỗ khác evaluation-engine §4.4 ghi `[ĐỀ XUẤT]`.
2. Đọc cấu trúc `failures[]` của Verdict (Step 035), parser kết quả test (Step 053), nhãn quy trách nhiệm và hàm chuẩn hoá id test của Step 065. Định nghĩa `Failure{gate, kind, error_type, location, test_id, message}` với `kind ∈ {test_failure, build_error, lint_error, command_exit, timeout}`.
3. Trong `python/evaluation/signatures.py`, hiện thực `signature(failure, *, workspace_root) -> str`:
   - Thành phần: `kind`, `error_type` (tên exception, mã lỗi compiler như `CS0103`, mã lỗi Oracle như `PLS-00201`, `ORA-06550`, mã rule lint), `location` (file tương đối + tên hàm/lớp, không có số dòng hay cột), `test_id` chuẩn hoá bằng hàm của Step 065. Danh sách thành phần chốt theo báo cáo T5 (Task 1); thêm hay bớt thành phần so với evaluation-engine §4.4 thì ghi `[ĐỀ XUẤT]` và cập nhật tài liệu ở Task 11.
   - Chuẩn hoá: bỏ số dòng và cột; bỏ timestamp, thời lượng; thay đường dẫn tạm (`%TEMP%`, `C:\Users\<user>\AppData\Local\Temp\…`, thư mục `pytest-of-<user>\pytest-<n>`) bằng token cố định; đổi đường dẫn tuyệt đối trong workspace thành tương đối, phân cách `/`, so sánh không phân biệt hoa thường; bỏ địa chỉ bộ nhớ (`0x7ffd…`), PID, GUID, mã màu ANSI.
   - Kết quả: `sig_` + 16 ký tự hex đầu của SHA-256 trên dạng serialize tất định của các thành phần.
   - `message` không thuộc chữ ký; chỉ giữ dòng đầu đã chuẩn hoá để hiển thị trong failure memory.
4. Bộ test chữ ký: ≥30 output lỗi thật của ba stack MVP theo ADR-027 (pytest; `dotnet build`/`dotnet test`; lỗi biên dịch và chạy test PL/SQL Oracle với mã `PLS-`/`ORA-`), dùng parser đã có ở Step 053 (stack JS như jest chỉ thêm khi có ADR mới đưa vào); mỗi output có ít nhất một biến thể khác số dòng, đường dẫn tạm, thời gian hoặc địa chỉ bộ nhớ → cùng chữ ký; và ≥10 cặp lỗi khác nhau thật sự (khác test, khác loại lỗi, khác file) → khác chữ ký. Output lấy từ lần chạy thật trên dự án mẫu `python/tests/fixtures/projects/<stack>/`, đã redact.
5. Trong `python/evaluation/attempts.py`, hiện thực `record_attempt(job, signature, approach, outcome)`, gọi sau mỗi lần `verify` (Step 035) cho từng chữ ký của lỗi tính cho agent: bỏ gate `inconclusive` và lỗi mang nhãn `pre_existing` hoặc `flaky` của Step 065; tính lỗi mang nhãn `regression`, `new_failure`, `missing` và lỗi không phải test (build, lint, lệnh). `approach` gồm: `summary` của lời gọi `finish` (cắt theo giới hạn cấu hình), danh sách file đã đổi kể từ lần thử trước, và `diff_hash` của thay đổi đó. Phát `attempt_recorded{job, attempt, signature, outcome, approach, verdict_seq}`. Lần `verify` pass ghi một attempt `outcome = pass` cho các chữ ký đã thấy, để báo cáo biết lỗi nào đã được sửa.
6. Reducer `AttemptLog` từ `attempt_recorded`, đăng ký vào registry replay (Step 019). Cung cấp `count(job, signature)`, `memory(job, limit)`, `no_progress(job, threshold)`.
7. Quy tắc `no_progress`: một chữ ký có số lần thử `fail` ≥ ngưỡng (cấu hình; mặc định theo ADR đóng OQ-12, evaluation-engine §4.4 lấy ví dụ 2) → trả `NoProgress{signature, attempts}`. Báo cáo T5 đề xuất giá trị ngưỡng; nếu khác giá trị tạm của Step 012 thì ghi đề xuất điều chỉnh vào báo cáo và ADR OQ-12 (cập nhật bằng ADR mới hoặc ở Step 086), không tự đổi mặc định trong code. Kết quả này đi kèm Verdict về Agent Core; Core dừng job ở `escalated`, `reason = no_progress`, theo bảng điều kiện dừng của Step 037.
8. Tích hợp L4 trong `python/context/`: mục "failure memory" của L4 liệt kê mỗi chữ ký đang mở (mô tả ngắn: loại lỗi, vị trí, test), các cách sửa đã thử và kết quả, mới nhất trước; giới hạn số mục và token (cấu hình). L0–L3 không đổi khi failure memory đổi. Nén context (Step 060) giữ mục này; nội dung luôn dựng lại từ `attempt_recorded`, không lấy từ bản tóm tắt.
9. Resume (Step 039): `AttemptLog` và mục L4 dựng lại từ event; bộ đếm `no_progress` không bị đặt lại.
10. Mở rộng `python/runtime/metrics.py` (Step 044): repeated-fix rate = số attempt `fail` có cùng `(signature, diff_hash)` với một attempt `fail` trước đó trong cùng job, chia cho tổng số attempt `fail`; và số lần dừng `no_progress` theo job. Ghi định nghĩa vào docstring và vào benchmark-and-metrics.md §5 nếu cách tính cần làm rõ.
11. Cập nhật evaluation-engine.md §4.4 và context-and-memory.md §4.5 nếu thành phần chữ ký hoặc định dạng mục khác tài liệu.
12. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class Failure:
    gate: str
    kind: Literal["test_failure", "build_error", "lint_error", "command_exit", "timeout"]
    error_type: str | None
    location: str | None
    test_id: str | None
    message: str

def signature(failure: Failure, *, workspace_root: Path) -> str: ...

@dataclass(frozen=True)
class Approach:
    summary: str
    files: tuple[str, ...]
    diff_hash: str

class AttemptLog:  # reducer, tái dựng từ attempt_recorded
    def record_attempt(self, job: str, signature: str, approach: Approach,
                       outcome: Literal["fail", "pass"]) -> Event: ...
    def count(self, job: str, signature: str) -> int: ...
    def memory(self, job: str, limit: int) -> list[FailureMemoryEntry]: ...
    def no_progress(self, job: str, threshold: int) -> NoProgress | None: ...
```

**Hành vi:**
- `signature` thuần và tất định, không phụ thuộc máy, người dùng hay thời điểm chạy.
- Failure memory chỉ trong phạm vi một job (context-and-memory §4.5); job khác trong session không thấy.
- Mỗi lần `verify` fail ghi đúng một `attempt_recorded` cho mỗi chữ ký tính cho agent.

**Xử lý lỗi:**
- Lỗi không parse được thành phần nào → chữ ký dựa trên `gate` + `kind` + dòng lỗi đầu đã chuẩn hoá, đánh dấu `coarse` trong event để báo cáo biết `[ĐỀ XUẤT]`.
- Không ghi được event → lỗi của Step 019; không cập nhật L4.

**Bảo mật:**
- `approach.summary` và `message` do model hoặc tool sinh, đi qua redaction trước khi ghi; trong L4 được đóng khung là dữ liệu.

**Giới hạn và hiệu năng:**
- `signature` < 1 ms mỗi lỗi; mục L4 tối đa số mục và token theo cấu hình (mặc định đề xuất: 10 chữ ký, 3 cách thử mỗi chữ ký).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 035 – Evaluation Engine v0: gate command và scope (P2-12)](STEP_035_evaluation_engine_v0.md): `verify`, cấu trúc `failures[]` trong Verdict, evidence.
- [Step 036 – Context Manager v0 (P2-08)](STEP_036_context_manager_v0.md): tầng L4, đóng khung dữ liệu, giới hạn token.
- [Step 037 – Agent Core v0 (P2-07)](STEP_037_agent_core_v0.md): điều kiện dừng `escalated: no_progress`, luồng `finish` → `verify` → phản hồi.
- [Step 065 – Baseline gate, regression gate và test flaky](STEP_065_baseline_regression_gates.md): nhãn quy trách nhiệm (`pre_existing`, `flaky`, `regression`, `new_failure`, `missing`), hàm chuẩn hoá id test.

**Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md).

**Quyết định cần có:** OQ-12 (ngưỡng không tiến triển, giá trị tạm ở Step 012; báo cáo T5 của Task 1 là đầu vào để hiệu chỉnh).

**Công cụ / môi trường:** Windows (đường dẫn tạm và hoa thường đặc thù); output lỗi thật của các stack ưu tiên; truy cập tài liệu công khai cho T5; không cần model thật.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Báo cáo | `docs/research/t5-verification.md` | Nghiên cứu T5, căn cứ cho chữ ký lỗi và ngưỡng `no_progress` |
| Module | `python/evaluation/signatures.py` | `Failure`, `signature`, bộ chuẩn hoá |
| Module | `python/evaluation/attempts.py` | `AttemptLog`, `record_attempt`, `no_progress` |
| Module | `python/context/` (cập nhật) | Mục failure memory trong L4 |
| Module | `python/runtime/metrics.py` (cập nhật) | Repeated-fix rate, số lần dừng `no_progress` |
| Test | `python/tests/unit/evaluation/test_signatures.py`, `test_attempts.py`; `python/tests/unit/context/test_failure_memory.py` | Unit test |
| Fixture | `python/tests/fixtures/failures/<tool>/<case>/` | Output lỗi thật, biến thể, chữ ký kỳ vọng |

## 7. Acceptance Criteria

- [ ] AC1. `docs/research/t5-verification.md` tồn tại, có nguồn cho từng đối tượng (phân loại lỗi của Terminal-Bench, Continue, Copilot), đề xuất thành phần chữ ký lỗi và giá trị ngưỡng `no_progress` kèm lý do; thành phần chữ ký trong `signatures.py` khớp đề xuất này hoặc ghi rõ chỗ khác và lý do.
- [ ] AC2. `python -m pytest python/tests/unit/evaluation/test_signatures.py -q` pass với ≥30 fixture biến thể cho cùng chữ ký (chia cho Python, C#/.NET và PL/SQL Oracle) và ≥10 cặp lỗi khác nhau cho khác chữ ký; không có va chạm trong toàn bộ tập fixture.
- [ ] AC3. Bảng chuẩn hoá: số dòng và cột, đường dẫn Temp của Windows, thư mục `pytest-of-<user>`, timestamp, thời lượng, `0x…`, PID, GUID, mã ANSI đều không làm đổi chữ ký; `C:\Repo\Src\A.cs` và `c:/repo/src/a.cs` trong cùng workspace cho cùng vị trí.
- [ ] AC4. Kịch bản scripted: `verify` fail lần đầu → một `attempt_recorded` cho mỗi chữ ký tính cho agent; gate `inconclusive` và lỗi mang nhãn `pre_existing` hoặc `flaky` (từ Step 065) không có attempt; lỗi `regression`, `new_failure`, `missing` có attempt.
- [ ] AC5. Request của lượt ngay sau lần thử thất bại đầu tiên có mục failure memory trong L4 với chữ ký, cách thử và kết quả; phần L0–L3 giống từng byte request trước đó.
- [ ] AC6. Với ngưỡng 2 trong cấu hình test: cùng chữ ký fail ở lần thử thứ 2 → job kết thúc `escalated`, `reason = no_progress`, đúng ở lần thử đó; mỗi lần thử ra chữ ký khác → không dừng vì `no_progress`.
- [ ] AC7. Resume sau lần thử thứ nhất: `AttemptLog` và mục L4 giống lúc trước khi dừng; lần fail kế tiếp cùng chữ ký vẫn kích hoạt `no_progress` (bộ đếm không bị đặt lại).
- [ ] AC8. Repeated-fix rate tính trên event log fixture bằng giá trị kỳ vọng ghi trong fixture.
- [ ] AC9. `python -m pytest python/tests/unit/evaluation python/tests/unit/context -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** chữ ký trên bộ fixture; bảng chuẩn hoá; `record_attempt` và reducer; quy tắc ngưỡng; định dạng và giới hạn mục L4; repeated-fix rate.
- **Scripted-agent:** ScriptedProvider lặp cùng cách sửa sai hai lần → dừng `no_progress`; đổi cách sửa → không dừng; kiểm assertion L0–L3.
- **Lệnh:** `python -m pytest python/tests/unit/evaluation python/tests/unit/context -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc mục failure memory trong request của một kịch bản dài; xác nhận ngắn gọn và đủ để nhận ra cách sửa đã thử.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P5 |
