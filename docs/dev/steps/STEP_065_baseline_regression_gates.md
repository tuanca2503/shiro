# Step 065 – Baseline gate, regression gate và test flaky

> **Giai đoạn:** E — Nâng cao · **Khối:** P5 — Testing & Self-Correction · **Phân loại:** Core · **Ánh xạ:** [evaluation-engine](../../architecture/evaluation-engine.md) §4.2, §4.5, §8; [contracts](../../design/contracts.md) §9 (`baseline_recorded`); ADR-036
> **Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Job ghi có baseline: gate test được chạy một lần trước thay đổi đầu tiên, kết quả từng test được ghi bằng event `baseline_recorded`. Gate `regression` so kết quả hiện tại với baseline: test vốn pass mà giờ fail → `fail{regression}`; test vốn đã fail không bị quy là lỗi của agent. Test cho kết quả khác nhau được chạy lại một lần; vẫn khác thì bị đánh dấu flaky và nhận `inconclusive` cho riêng test đó.

## 2. Description

[evaluation-engine.md](../../architecture/evaluation-engine.md) §4.5: trước khi job ghi bắt đầu, chạy gate một lần để biết test nào vốn đã fail, không quy lỗi sai và đo được regression. §4.2 có gate `regression`; §8 quy định test flaky được chạy lại một lần. Step 035 chỉ có gate `command` và `scope` dựa trên exit code. Step này cần kết quả theo từng test, lấy từ parser có cấu trúc của `build_test` (Step 053) cho các stack ưu tiên.

Ngữ nghĩa của gate `command` giữ nguyên (exit code); gate chấp nhận cụ thể (ví dụ test cho bug cần sửa) vẫn phải pass. Baseline bổ sung hai việc: gate `regression` cho bộ test chung, và nhãn quy trách nhiệm (`pre_existing`, `regression`, `fixed`, `new_failure`, `missing`, `flaky`) trên mọi lỗi test, dùng cho phản hồi tới agent, cho failure memory (Step 066) và cho chỉ số regression rate (Step 071).

**Trong phạm vi:** `baseline(job, workspace, gates)`; event `baseline_recorded`; gate `regression`; phân loại kết quả theo test; chạy lại và đánh dấu flaky; tái dựng baseline khi resume.

**Ngoài phạm vi:**
- Chỉ chạy test liên quan: [Step 067](STEP_067_test_selection.md).
- Chữ ký lỗi và no-progress: [Step 066](STEP_066_failure_memory_no_progress.md).

## 3. Tasks

1. Đọc API parser kết quả test của Step 053 và cách gộp verdict của Step 035. Định nghĩa id test chuẩn hoá theo stack MVP của ADR-027: pytest node id (Python), tên đầy đủ của test `dotnet test` (C#/.NET), `package.procedure` của test PL/SQL Oracle khi Step 053 có parser cho runner PL/SQL (ví dụ utPLSQL `[ĐỀ XUẤT]`); đường dẫn tương đối với `workspace_root`, phân cách `/`. Stack nào chưa có parser ở Step 053 thì gate `regression` của stack đó là `inconclusive{reason: "unparseable"}`.
2. Trong `python/evaluation/baseline.py`, hiện thực `baseline(job, workspace, gates) -> BaselineRecord`:
   - Chạy với job có quyền ghi và có ít nhất một gate thực thi được (`command` chạy test, hoặc `regression`), khi job bắt đầu chạy, trước lời gọi model đầu tiên, nên workspace chắc chắn chưa bị sửa. Job chỉ đọc không chạy baseline. Có cấu hình tắt.
   - Gate chạy qua Permission Gate như mọi lệnh gate (evaluation-engine §9); bị từ chối hoặc lỗi môi trường → baseline `unavailable` kèm lý do.
   - Kết quả đầy đủ theo test lưu thành artifact JSON; event `baseline_recorded{job, gates[{gate, run, exit, duration_s, parsed, counts, output_ref, results_ref}], checkpoint}` chỉ chứa số đếm và tham chiếu. `checkpoint` là ref checkpoint của trạng thái được đo (Step 029).
3. Trong `python/evaluation/regression.py`, hiện thực phân loại so với baseline cho từng test:

   | Baseline | Hiện tại | Nhãn | Tính là lỗi của agent |
   |---|---|---|---|
   | pass | pass | — | Không |
   | pass | fail / error | `regression` (sau khi chạy lại, Task 5) | Có |
   | fail / error | fail / error | `pre_existing` | Không |
   | fail / error | pass | `fixed` | Không |
   | không có | fail / error | `new_failure` | Có |
   | pass | không còn trong kết quả | `missing` | Có (test bị xoá hoặc bị bỏ qua) |
4. Gate `regression` (`{type: regression, run?}`; lệnh mặc định lấy theo thứ tự: thiết lập của người dùng trong `~/.shiro/` (ADR-025) → `AGENTS.md` (đọc như dữ liệu, lệnh vẫn qua Permission Gate) → `detect_commands` của Step 053, evaluation-engine §10; không bao giờ đọc cấu hình từ repo đích): pass khi không có test mang nhãn `regression`, `new_failure` hoặc `missing`, kể cả khi exit code khác 0 do lỗi `pre_existing`. Không có baseline → `inconclusive{reason: "no_baseline"}`. Không parse được kết quả → `inconclusive{reason: "unparseable"}`. Không bao giờ ra `pass` khi thiếu bằng chứng.
5. Flaky: test đổi pass → fail so với baseline được chạy lại đúng một lần ở cùng trạng thái code (chỉ chạy các test đó nếu runner hỗ trợ chọn test; nếu không thì chạy lại cả gate). Lần chạy lại cho pass, tức hai lần chạy liên tiếp khác nhau → nhãn `flaky`, test đó `inconclusive`, không tính regression. Vẫn fail → `regression`. Gate chỉ có khác biệt do flaky → `inconclusive{reason: "flaky", tests: [...]}`.
6. Danh sách test flaky của session là hàm của event (`verdict_recorded`); các lần verify sau vẫn chạy test đó nhưng báo trong evidence là "đã từng flaky" `[ĐỀ XUẤT]`.
7. Gắn nhãn quy trách nhiệm vào `failures[]` của mọi gate chạy test (cả `command`), để phản hồi tới agent ghi rõ "test này vốn fail trước thay đổi". Gate `command` vẫn quyết định theo exit code. Nếu một gate `command` đã fail ngay ở baseline, `baseline_recorded` có cảnh báo và báo cáo job đề xuất dùng `regression` cho gate đó `[ĐỀ XUẤT]`.
8. Resume (Step 039): baseline dựng lại từ `baseline_recorded` và artifact; không chạy lại baseline.
9. Cập nhật evaluation-engine.md (§4.2, §4.5) với định nghĩa nhãn và ngữ nghĩa gate `regression` trong cùng thay đổi.
10. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class TestOutcome:
    id: str
    status: Literal["passed", "failed", "error", "skipped"]

@dataclass(frozen=True)
class TestRun:
    tests: Mapping[str, TestOutcome]
    exit_code: int
    parsed: bool
    output_ref: ArtifactRef

@dataclass(frozen=True)
class Classification:
    regression: frozenset[str]; pre_existing: frozenset[str]; fixed: frozenset[str]
    new_failure: frozenset[str]; missing: frozenset[str]; flaky: frozenset[str]

def baseline(job: JobSpec, workspace: Workspace, gates: Sequence[GateSpec]) -> BaselineRecord: ...
def classify(base: BaselineRecord, current: TestRun,
             rerun: Callable[[Sequence[str]], TestRun]) -> Classification: ...
def regression_gate(base: BaselineRecord | None, current: TestRun,
                    rerun: Callable[[Sequence[str]], TestRun]) -> GateResult: ...
```

**Hành vi:**
- `classify` tất định với cùng đầu vào; `rerun` được gọi nhiều nhất một lần mỗi lần verify.
- Test `skipped` không đổi nhãn; test bị đổi từ pass sang skipped được báo trong evidence.
- Baseline được ghi đúng một lần cho mỗi job.

**Xử lý lỗi:**
- Gate timeout hoặc không chạy được → `inconclusive`, không tính là lỗi code (evaluation-engine §8).
- Parser báo kết quả một phần → dùng phần đã parse, đánh dấu `parsed: partial` và không kết luận `pass` cho gate `regression`.

**Bảo mật:**
- Lệnh baseline và lệnh chạy lại đi qua Permission Gate; agent không sửa được định nghĩa gate hay baseline.
- Output lưu thành artifact sau redaction (Step 019).

**Giới hạn và hiệu năng:**
- Baseline thêm đúng một lần chạy bộ test vào đầu job; thời gian được ghi trong event để Step 071 đo chi phí.
- Phân loại 10 000 test < 200 ms.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 035 – Evaluation Engine v0: gate command và scope (P2-12)](STEP_035_evaluation_engine_v0.md): `verify`, `GateSpec`, `Verdict`, evidence, chạy lệnh gate qua Permission Gate, bất biến không `pass` khi thiếu evidence.
- [Step 053 – Tool group build_test (P3-08)](STEP_053_tools_build_test.md): parser kết quả test có cấu trúc, `detect_commands`, chạy test theo stack.

**Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md).

**Quyết định cần có:** không có quyết định mở; các điểm `[ĐỀ XUẤT]` ở Task 6, 7 cần chủ dự án chấp nhận khi review.

**Công cụ / môi trường:** Windows; dự án mẫu theo stack trong `python/tests/fixtures/projects/` (Step 053); không cần model thật.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/evaluation/baseline.py` | `baseline`, `BaselineRecord`, reducer từ event |
| Module | `python/evaluation/regression.py` | `classify`, `regression_gate`, xử lý flaky |
| Test | `python/tests/unit/evaluation/test_baseline.py`, `test_regression.py` | Unit test |
| Test | `python/tests/integration/evaluation/test_baseline_projects.py` | Dự án mẫu thật theo stack trên Windows |
| Fixture | `python/tests/fixtures/test_runs/<stack>/` | Output thật của pytest, dotnet test và runner PL/SQL (nếu có parser), đã redact, cho các tình huống ở Task 3 |
| Tài liệu | `docs/architecture/evaluation-engine.md` | Nhãn và ngữ nghĩa gate `regression` |

## 7. Acceptance Criteria

- [ ] AC1. Job ghi có gate test: đúng một `baseline_recorded`, ghi trước `model_called` đầu tiên của job; job chỉ đọc: 0 event.
- [ ] AC2. Bảng phân loại ở Task 3 có test cho từng dòng, với fixture thật của mỗi stack có parser (pytest, dotnet test, và runner PL/SQL khi Step 053 có parser).
- [ ] AC3. Test pass ở baseline, fail ở cả hai lần chạy → gate `regression` cho `fail` với id test trong `failures[]`, nhãn `regression`. Chỉ có lỗi `pre_existing` (exit code khác 0) → gate `regression` cho `pass`, lỗi được gắn nhãn `pre_existing`.
- [ ] AC4. Runner giả trả fail rồi pass cho cùng test → nhãn `flaky`, gate `inconclusive{reason: "flaky"}`, không có `regression`; `rerun` được gọi đúng 1 lần (đếm lời gọi).
- [ ] AC5. Không có baseline → `inconclusive{reason: "no_baseline"}`; output không parse được → `inconclusive{reason: "unparseable"}`; không trường hợp nào ra `pass`.
- [ ] AC6. Test bị xoá sau baseline → `missing`, gate `regression` cho `fail`.
- [ ] AC7. Resume sau `baseline_recorded`: số lần chạy lệnh baseline sau resume bằng 0; kết quả phân loại giống lần chạy không bị dừng.
- [ ] AC8. Lệnh baseline bị Permission Gate từ chối → baseline `unavailable`, gate `regression` sau đó là `inconclusive{reason: "no_baseline"}`.
- [ ] AC9. `python -m pytest python/tests/unit/evaluation python/tests/integration/evaluation -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** phân loại theo bảng; gate `regression` (pass, fail, inconclusive); flaky với runner giả; partial parse; tái dựng từ event.
- **Integration:** dự án mẫu của từng stack trên Windows: tạo test vốn fail và test flaky (đọc biến đếm trong file tạm), chạy baseline → sửa code → verify.
- **Lệnh:** `python -m pytest python/tests/unit/evaluation python/tests/integration/evaluation -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc evidence của một job có lỗi `pre_existing`, xác nhận phản hồi cho agent ghi rõ test nào vốn đã fail.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P5 |
