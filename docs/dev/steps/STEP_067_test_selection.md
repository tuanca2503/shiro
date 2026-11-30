# Step 067 – Gate tests_selected: chọn test liên quan

> **Giai đoạn:** E — Nâng cao · **Khối:** P5 — Testing & Self-Correction · **Phân loại:** Important · **Ánh xạ:** [evaluation-engine](../../architecture/evaluation-engine.md) §4.2 (`tests_selected`), §10; OQ-07; ADR-036
> **Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Trong vòng tự sửa lỗi, mỗi lần kiểm chứng chỉ chạy các test liên quan tới file đã thay đổi (gate `tests_selected`), nên vòng lặp nhanh hơn. Trước khi job được kết luận thành công, gate cuối vẫn chạy bộ test đầy đủ (hoặc theo cấu hình). Thời gian tiết kiệm và tỷ lệ bỏ sót (regression lọt qua bước chọn test) được đo và báo cáo.

## 2. Description

[evaluation-engine.md](../../architecture/evaluation-engine.md) §4.2 có gate `tests_selected` cho Phase 5; §11 ghi OQ-07 (ánh xạ test ↔ file) là câu hỏi liên quan. Ánh xạ lấy từ ba nguồn theo thứ tự: `code_intel` nếu ADR của [Step 062](STEP_062_code_intel.md) nói phương án hỗ trợ; quy ước tên theo stack; import graph theo stack. File thay đổi không ánh xạ được thì chọn an toàn: chạy bộ đầy đủ.

Kết quả của tập test được chọn so với baseline theo đúng quy tắc của Step 065, nên regression, `pre_existing` và flaky được xử lý như nhau dù chạy tập con hay bộ đầy đủ.

**Trong phạm vi:** `select_tests`; ba nguồn ánh xạ cho stack MVP đã chốt ở ADR-027 (C#/.NET, Python; PL/SQL Oracle khi Step 053 có cách chạy test PL/SQL theo tập con, nếu không thì PL/SQL luôn chạy bộ đầy đủ); gate `tests_selected`; gate cuối hai tầng; giới hạn độ dài dòng lệnh trên Windows; đo thời gian tiết kiệm và tỷ lệ bỏ sót.

**Ngoài phạm vi:**
- Tool cho agent tự chọn test khi gọi `build_test.run_tests` (có thể làm sau nếu số đo cho thấy lợi).
- Stack hoãn theo ADR-027: PostgreSQL, React/React Native, C++.

## 3. Tasks

1. Lấy danh sách file thay đổi của job từ diff so với checkpoint đầu tiên (cùng nguồn với gate `scope` của Step 035); file test thay đổi luôn được chọn.
2. Trong `python/evaluation/selection.py`, định nghĩa `TestMapper` (dùng Protocol của Step 062 nếu đã có trong `python/contracts`) và ba hiện thực:
   - `CodeIntelMapper`: gọi `related_tests` của `code_intel` khi có.
   - `NamingMapper`: quy ước tên theo stack. Python: `pkg/mod.py` ↔ `tests/**/test_mod.py`, `mod_test.py`. C#: `Foo.cs` ↔ `FooTests.cs` / `FooTest.cs` trong project `*.Tests`, chọn ở mức project khi chỉ khớp được project. PL/SQL Oracle (chỉ khi Step 053 có runner chạy được từng package test, ví dụ utPLSQL `[ĐỀ XUẤT]`): package `ORDERS_PKG` ↔ package test `UT_ORDERS_PKG` / `TEST_ORDERS_PKG`, so sánh không phân biệt hoa thường.
   - `ImportGraphMapper`: Python dùng `ast` của stdlib (không thêm dependency); C# dùng tham chiếu project trong `.csproj` để chọn project test phụ thuộc project bị đổi. PL/SQL không có mapper này (phụ thuộc giữa package nằm trong database, không đọc được từ file một cách tin cậy).
3. `select_tests(changed_files, mappers, config) -> Selection`: hợp kết quả các nguồn, ghi lý do chọn cho từng test (nguồn nào, từ file nào). Có file thay đổi không ánh xạ được, hoặc tập chọn rỗng khi có thay đổi mã nguồn → `fallback_full = True`.
4. Chuyển tập chọn thành tham số chạy test của Step 053 theo stack: pytest node id; `dotnet test --filter` theo tên đầy đủ hoặc theo project; tên package test PL/SQL khi runner hỗ trợ. Tham số truyền dạng danh sách qua runner của Execution Engine, không ghép chuỗi lệnh (shell mặc định `powershell.exe` 5.1 theo ADR-026 không có `&&`/`||`). Dòng lệnh dài hơn giới hạn an toàn của Windows (`CreateProcess` 32 767 ký tự; thấp hơn khi đi qua shell) → chia thành nhiều lần chạy; quá N lần (cấu hình) → chạy bộ đầy đủ.
5. Gate `tests_selected` (`{type: tests_selected}`): chạy tập chọn, so với baseline theo Step 065 (chỉ các test trong tập chọn), cho `pass` / `fail{regression}` / `inconclusive` như gate `regression`.
6. Gate cuối hai tầng: khi job có `tests_selected` và tập chọn pass, chạy tiếp bộ đầy đủ một lần trước khi kết luận Verdict `pass` — `evaluation.tests_selected.final = full` (mặc định) `[ĐỀ XUẤT]`. `final = selected_only` dùng cho bộ test quá lớn, ghi rõ trong evidence. Bộ đầy đủ fail → Verdict `fail`, phản hồi về agent như mọi lần verify; lần verify tiếp theo vẫn dùng tập chọn (cộng các test vừa fail).
7. Bỏ sót: bộ đầy đủ phát hiện regression ở test không có trong tập chọn → ghi `selection.missed[]` trong evidence của `verdict_recorded`; bổ sung các test đó vào tập chọn của các lần sau trong job.
8. Evidence của mỗi lần verify có `selection{strategy, selected, total, fallback_full, reasons_ref, missed[]}` và thời gian chạy của tập chọn và bộ đầy đủ.
9. Mở rộng `python/runtime/metrics.py` (Step 044): thời gian test tiết kiệm = tổng thời gian ước tính nếu mọi lần verify chạy bộ đầy đủ (theo thời gian của lần chạy đầy đủ gần nhất) trừ thời gian thực; tỷ lệ bỏ sót = số lần verify có `missed[]` khác rỗng chia cho số lần tập chọn pass rồi chạy bộ đầy đủ.
10. Cập nhật evaluation-engine.md §4.2 với ngữ nghĩa hai tầng và cấu hình `final`.
11. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class Selection:
    tests: tuple[str, ...]                       # id test chuẩn hoá (Step 065)
    reasons: Mapping[str, tuple[str, ...]]       # test -> các lý do chọn
    unmapped_files: tuple[str, ...]
    fallback_full: bool
    strategy: str                                # ví dụ "code_intel+naming+imports"

class TestMapper(Protocol):
    def related_tests(self, changed_files: Sequence[str]) -> Mapping[str, set[str]] | None: ...

def select_tests(changed_files: Sequence[str], mappers: Sequence[TestMapper],
                 config: SelectionConfig) -> Selection: ...
```

**Hành vi:**
- `select_tests` tất định: cùng đầu vào cho cùng `Selection` (sắp theo id).
- Nghi ngờ thì chạy nhiều hơn: mọi trường hợp không chắc (không ánh xạ được, parser lỗi, mapper lỗi) dẫn tới bộ đầy đủ.
- Gate `tests_selected` không bao giờ thay bộ đầy đủ ở gate cuối khi `final = full`.

**Xử lý lỗi:**
- Mapper ném lỗi → bỏ mapper đó, ghi cảnh báo, các mapper khác vẫn chạy; tất cả lỗi → `fallback_full`.
- Runner không hỗ trợ chọn test cho stack → `fallback_full` kèm lý do.

**Bảo mật:**
- Id test và đường dẫn đưa vào dòng lệnh được truyền dạng danh sách tham số, không ghép chuỗi shell; ký tự lạ trong id test bị từ chối.
- Lệnh vẫn đi qua Permission Gate như mọi gate.

**Giới hạn và hiệu năng:**
- `select_tests` < 500 ms với 5 000 file và 20 000 test.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 053 – Tool group build_test (P3-08)](STEP_053_tools_build_test.md): chạy test theo stack, tham số chọn test, parser kết quả có cấu trúc.
- [Step 062 – Tool group code_intel (OQ-07)](STEP_062_code_intel.md): ADR OQ-07 và `related_tests` (nếu phương án hỗ trợ).
- [Step 065 – Baseline gate, regression gate và test flaky](STEP_065_baseline_regression_gates.md): baseline theo test, phân loại, xử lý flaky, id test chuẩn hoá.

**Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md).

**Quyết định cần có:** ADR đóng OQ-07 (Step 062); ADR-027 (stack MVP: C#/.NET, PL/SQL Oracle, Python); cấu hình `final` `[ĐỀ XUẤT]`.

**Công cụ / môi trường:** Windows; dự án mẫu theo stack trong `python/tests/fixtures/projects/`; SDK .NET và Python để chạy integration test; Oracle Database cho test PL/SQL nếu Step 053 có runner PL/SQL (test đó đánh dấu riêng, bỏ qua khi không có database).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/evaluation/selection.py` | `Selection`, `select_tests`, ba mapper, gate `tests_selected` |
| Module | `python/runtime/metrics.py` (cập nhật) | Thời gian tiết kiệm, tỷ lệ bỏ sót |
| Test | `python/tests/unit/evaluation/test_selection.py` | Unit test |
| Test | `python/tests/integration/evaluation/test_selection_projects.py` | Dự án mẫu thật, gate cuối hai tầng |
| Fixture | `python/tests/fixtures/projects/<stack>/` (bổ sung) | Bảng file → test kỳ vọng; trường hợp bỏ sót cố ý |
| Tài liệu | `docs/architecture/evaluation-engine.md` | Ngữ nghĩa `tests_selected` và gate cuối |

## 7. Acceptance Criteria

- [ ] AC1. Trên dự án mẫu của mỗi stack được hỗ trợ: với từng dòng trong bảng kỳ vọng, đổi file X cho tập test chọn đúng bằng tập kỳ vọng.
- [ ] AC2. Đổi một file không ánh xạ được → `fallback_full = True`, lệnh chạy là bộ đầy đủ; đổi một file test → file đó nằm trong tập chọn.
- [ ] AC3. Kịch bản scripted: lần verify đầu chạy đúng tập chọn (kiểm tham số lệnh gửi cho runner); tập chọn pass → bộ đầy đủ chạy đúng một lần → Verdict `pass`; evidence có cả hai lần chạy và trường `selection`.
- [ ] AC4. `final = selected_only` → bộ đầy đủ không chạy; evidence ghi rõ cấu hình.
- [ ] AC5. Fixture có regression cố ý ở test ngoài tập chọn: tập chọn pass, bộ đầy đủ cho `fail{regression}`, `selection.missed` chứa id test đó; lần verify sau có test đó trong tập chọn.
- [ ] AC6. 5 000 test được chọn: không lệnh nào vượt giới hạn độ dài dòng lệnh (kiểm độ dài từng lệnh); vượt số lần chia cho phép → chạy bộ đầy đủ.
- [ ] AC7. Thời gian tiết kiệm và tỷ lệ bỏ sót tính trên event log fixture bằng giá trị kỳ vọng.
- [ ] AC8. `python -m pytest python/tests/unit/evaluation python/tests/integration/evaluation -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/evaluation` không import `python/tools/builtin`).

## 8. Testing

- **Unit:** từng mapper theo bảng; hợp nguồn và lý do; `fallback_full`; chia dòng lệnh; tính chỉ số trên log fixture.
- **Integration:** dự án mẫu .NET và Python trên Windows: chạy gate hai tầng, trường hợp bỏ sót cố ý.
- **Lệnh:** `python -m pytest python/tests/unit/evaluation python/tests/integration/evaluation -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** trên một repo thật của eval, so tổng thời gian test của một job có và không có `tests_selected`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P5 |
