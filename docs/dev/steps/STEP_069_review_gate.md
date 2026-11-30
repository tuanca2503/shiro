# Step 069 – Gate review tư vấn (needs_attention)

> **Giai đoạn:** E — Nâng cao · **Khối:** P5 — Testing & Self-Correction · **Phân loại:** Important · **Ánh xạ:** ADR-017 (cơ chế); [evaluation-engine](../../architecture/evaluation-engine.md) §4.1–§4.3; ADR-010, ADR-023; ADR-036
> **Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có gate `review` tư vấn: một agent reviewer (AgentSpec riêng, model lấy từ registry theo vai trò `review`) đọc diff và tiêu chí, trả notes có cấu trúc theo checklist. Review chỉ có thể hạ một Verdict `pass` xuống `needs_attention{notes}`; không bao giờ tạo `pass`, không bao giờ đổi `fail`, `unverified` hay `inconclusive`. Chi phí review tính vào ngân sách của job; gate bật/tắt bằng cấu hình. Tỷ lệ phát hiện đúng và báo nhầm được đo trên eval.

## 2. Description

ADR-017 (cơ chế) và [evaluation-engine.md](../../architecture/evaluation-engine.md) §4.1: `pass` chỉ đến từ gate thực thi được; review bằng model chỉ mang tính tư vấn, có thể hạ `pass` xuống `needs_attention` nhưng không tự tạo `pass`. §4.3 định nghĩa `needs_attention{notes[]}`: mọi gate thực thi được đều đạt nhưng review nêu vấn đề.

Reviewer chạy bằng vòng lặp Agent Core với quyền chỉ đọc. Theo quy tắc phân lớp (Step 016), Evaluation nằm dưới Core nên không gọi Core trực tiếp: Evaluation khai báo Protocol `ReviewRunner`, tầng lắp ráp trong Runtime cung cấp hiện thực chạy AgentSpec reviewer qua Core. Theo ADR-010, reviewer chỉ là một AgentSpec trong cấu hình mặc định, không có lớp hay nhánh code riêng cho vai trò review trong lõi.

Reviewer gửi diff (tức code) tới một model. Theo ADR-023, người dùng kiểm soát nơi code được gửi bằng cách chọn provider; vì vậy reviewer chỉ dùng provider trong cấu hình của người dùng, và provider ở `base_url` khác provider của job chỉ được dùng khi người dùng khai báo tường minh cho review.

**Trong phạm vi:** `apply_review` thuần; Protocol `ReviewRunner` và hiện thực qua Core; AgentSpec và prompt reviewer; checklist có cấu trúc; schema notes; cấu hình bật/tắt và ngưỡng mức độ; tính chi phí vào ngân sách; đo trên eval.

**Ngoài phạm vi:**
- Team review với nhiều reviewer: [Step 076](STEP_076_team_registry_plugins.md).
- Skill checklist review cho agent viết code: [Step 070](STEP_070_skill_library_v1.md).

## 3. Tasks

1. Trong `python/evaluation/review.py`, hiện thực hàm thuần `apply_review(verdict, notes, config) -> Verdict`:
   - `verdict.result != pass` → trả nguyên `verdict`, không đọc notes.
   - `pass` và có note mức độ ≥ ngưỡng (cấu hình, mặc định `major` `[ĐỀ XUẤT]`) → `needs_attention{notes}`, giữ nguyên evidence của gate.
   - `pass` và không có note đạt ngưỡng → `pass`; notes thấp hơn ngưỡng vẫn được ghi vào evidence.
2. Gate `review` chỉ chạy khi mọi gate thực thi được đã cho `pass`; các trường hợp khác bỏ qua (tiết kiệm chi phí). Không có gate thực thi được (`unverified`) → không chạy review.
3. Định nghĩa Protocol `ReviewRunner.review(job, diff_ref, criteria, checklist) -> ReviewOutcome` trong `python/contracts` `[ĐỀ XUẤT · ISSUES I-23]`. Hiện thực trong `python/runtime/` chạy AgentSpec reviewer bằng Agent Core (Step 037) như một lần chạy phụ của job: cùng session, không tạo job mới trong cây job ở Phase 5 `[ĐỀ XUẤT]`; event của lần chạy này có `purpose: review`.
4. AgentSpec `python/runtime/defaults/agents/reviewer.json` và prompt `python/runtime/defaults/prompts/reviewer.md`: model `{role: review}` phân giải qua registry (Step 026); tool chỉ đọc (`operating_system.read`, `search.grep`, `git.diff`, `git.show`); quyền `write: deny`, `exec: deny`, `network: deny`; `delegate_targets` rỗng; giới hạn lượt và ngân sách riêng (cấu hình).
5. Chọn provider cho reviewer theo ADR-023: chỉ từ danh sách provider của người dùng; provider ở `base_url` khác provider của job chỉ khi người dùng khai báo cho review; provider và model reviewer hiện trong `status()` và trong `model_called`.
6. Checklist có cấu trúc `python/runtime/defaults/review/checklist.json`: mỗi mục có `id`, `criterion`, `severity_default`. Tối thiểu: diff đáp ứng từng tiêu chí chấp nhận của JobSpec; không sửa file ngoài phạm vi hoặc không liên quan; có test cho thay đổi hành vi; không làm yếu hay xoá test; không còn code tạm hoặc debug; tuân thủ quy ước trong `AGENTS.md`.
7. Đầu vào của reviewer: diff của job (artifact), tiêu chí chấp nhận, checklist, `AGENTS.md`; diff và code được đóng khung là dữ liệu không tin cậy (Step 036). Đầu ra: reviewer gọi `finish` với `summary` là JSON khớp schema notes `[{checklist_id, severity: blocker|major|minor|info, file, lines?, message, suggestion?}]`. Sai schema → yêu cầu sửa một lần; vẫn sai → `review_error`, Verdict giữ nguyên, ghi cảnh báo.
8. Chi phí: usage của reviewer cộng vào ngân sách của job (Step 027). Ngân sách còn lại không đủ cho review (ước lượng trước) hoặc hết giữa chừng → bỏ review, Verdict giữ nguyên, ghi cảnh báo `review_skipped{reason}`.
9. Cấu hình: `evaluation.review.enabled` (mặc định tắt cho tới khi có số đo `[ĐỀ XUẤT]`), `severity_threshold`, `max_turns`, `budget`. Gate `review` và các thiết lập này lấy từ JobSpec, stage của workflow, hoặc thiết lập theo dự án của người dùng trong `~/.shiro/` (ADR-025), như gate khác; không bao giờ đọc từ repo đích. Agent không tắt được review.
10. `needs_attention`: job kết thúc `succeeded` với Verdict `needs_attention`, notes nằm trong `open_issues` của JobResult và trong báo cáo. Tuỳ chọn `evaluation.review.revise_rounds` (mặc định 0) `[ĐỀ XUẤT]` cho agent sửa theo notes rồi chạy lại toàn bộ gate và review.
11. Đo trên eval: bật review, chạy eval v0 (≥2 model × ≥3 lần). So notes với kết quả test ẩn: phát hiện đúng = `needs_attention` ở lần chạy mà gate pass nhưng test ẩn fail; báo nhầm = `needs_attention` ở lần chạy mà test ẩn pass. Báo cáo kèm chi phí review mỗi task. Ghi vào `docs/research/review-gate-eval.md`.
12. Cập nhật evaluation-engine.md §4.2–§4.3 (ngưỡng mức độ, điều kiện chạy review) trong cùng thay đổi.
13. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class ReviewNote:
    checklist_id: str
    severity: Literal["blocker", "major", "minor", "info"]
    file: str | None
    lines: tuple[int, int] | None
    message: str
    suggestion: str | None = None

def apply_review(verdict: Verdict, notes: Sequence[ReviewNote], config: ReviewConfig) -> Verdict: ...

class ReviewRunner(Protocol):  # [ĐỀ XUẤT], trong python/contracts
    def review(self, job: JobSpec, diff_ref: ArtifactRef, criteria: Sequence[str],
               checklist: Checklist) -> ReviewOutcome: ...
```

**Hành vi:**
- Bất biến (kiểm bằng property test): `apply_review(v, notes).result ∈ {v.result}` khi `v.result != pass`; `∈ {pass, needs_attention}` khi `v.result == pass`. Không tổ hợp nào tạo `pass` từ kết quả khác.
- Evidence của gate thực thi được không bị review sửa hay xoá.
- Lần chạy reviewer không ghi gì vào workspace.

**Xử lý lỗi:** lỗi provider, timeout, output sai schema, hết ngân sách → Verdict giữ nguyên, cảnh báo có mã (`review_error`, `review_skipped`).

**Bảo mật:**
- Reviewer chỉ đọc; mọi tool call của reviewer vẫn qua Permission Gate.
- Notes là dữ liệu do model sinh: khi đưa về agent (Task 10) được đóng khung, không thành chỉ thị.

**Giới hạn và hiệu năng:** giới hạn lượt, token và chi phí của reviewer theo cấu hình; diff quá lớn → reviewer nhận tóm tắt diff và tham chiếu artifact để đọc theo dải dòng.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 026 – Model Registry v0 (P2-06)](STEP_026_model_registry.md): phân giải model theo vai trò `review` từ danh sách provider của người dùng, giá, `active()` để hiển thị provider đang dùng.
- [Step 035 – Evaluation Engine v0: gate command và scope (P2-12)](STEP_035_evaluation_engine_v0.md): `Verdict`, `verify`, evidence, bất biến không `pass` khi thiếu evidence.
- [Step 037 – Agent Core v0 (P2-07)](STEP_037_agent_core_v0.md): vòng lặp để chạy AgentSpec reviewer, `finish`, điều kiện dừng.

**Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md).

**Quyết định cần có:** ADR-017 (cơ chế, Proposed); ADR-023 (chọn provider); Protocol `ReviewRunner` ([ISSUES I-23](../ISSUES.md#i-23), Step 010); ngưỡng mức độ, mặc định bật/tắt và `revise_rounds` `[ĐỀ XUẤT]`.

**Công cụ / môi trường:** Windows; ScriptedProvider cho unit test; model thật cho phần đo trên eval.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/evaluation/review.py` | `apply_review`, gate `review`, schema notes |
| Module | `python/runtime/` (cập nhật) | Hiện thực `ReviewRunner` qua Agent Core |
| Contract | `python/contracts/` (cập nhật) | Protocol `ReviewRunner` |
| Cấu hình | `python/runtime/defaults/agents/reviewer.json`, `prompts/reviewer.md`, `review/checklist.json` | AgentSpec, prompt, checklist |
| Test | `python/tests/unit/evaluation/test_review.py`; `python/tests/integration/runtime/test_review_runner.py` | Bất biến, reviewer chỉ đọc, ngân sách |
| Báo cáo | `docs/research/review-gate-eval.md` | Phát hiện đúng, báo nhầm, chi phí |
| Tài liệu | `docs/architecture/evaluation-engine.md` | Ngưỡng và điều kiện chạy review |

## 7. Acceptance Criteria

- [ ] AC1. Property test 1000 tổ hợp ngẫu nhiên (seed cố định) của 5 loại Verdict × danh sách notes: 0 trường hợp vi phạm bất biến ở mục 4; mọi `fail`, `unverified`, `inconclusive` giữ nguyên.
- [ ] AC2. Verdict khác `pass` → `ReviewRunner` giả không được gọi (đếm lời gọi bằng 0).
- [ ] AC3. `pass` + một note `major` → `needs_attention` chứa note đó, evidence của gate giống trước; `pass` + chỉ note `minor` → `pass`, note `minor` có trong evidence.
- [ ] AC4. Reviewer giả cố gọi `operating_system.write` → `policy_denied`; workspace không đổi (so hash).
- [ ] AC5. Usage của lần review xuất hiện trong `model_called` có `purpose: review` và được cộng vào ngân sách đã dùng của job; ngân sách không đủ → `review_skipped`, Verdict giữ nguyên `pass`.
- [ ] AC6. Output reviewer sai schema hai lần → `review_error`, Verdict giữ nguyên.
- [ ] AC7. `evaluation.review.enabled = false` → không có lời gọi reviewer nào trong cả kịch bản.
- [ ] AC8. Cấu hình chỉ có provider review ở `base_url` khác mà người dùng không khai báo cho review → không gọi provider đó; `status()` hiển thị đúng provider reviewer khi review chạy.
- [ ] AC9. Báo cáo `docs/research/review-gate-eval.md` có tỷ lệ phát hiện đúng, báo nhầm và chi phí review trên eval v0 (≥2 model × ≥3 lần).
- [ ] AC10. `python -m pytest python/tests/unit/evaluation python/tests/integration/runtime -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/evaluation` không import `python/core`).

## 8. Testing

- **Unit:** bảng và property test cho `apply_review`; schema notes; điều kiện chạy review; cấu hình.
- **Integration:** `ReviewRunner` thật qua Agent Core với ScriptedProvider: quyền chỉ đọc, ngân sách, lỗi output, chọn provider.
- **Eval:** đo theo Task 11 bằng eval runner (Step 044), không chạy trong CI.
- **Lệnh:** `python -m pytest python/tests/unit/evaluation python/tests/integration/runtime -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc notes của 10 lần review trên eval, đánh giá notes có trỏ đúng file/dòng và có hành động được không.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P5 |
