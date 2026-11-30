# Step 075 – Merge kết quả worker và integration gate; chốt OQ-21 (P6a)

> **Giai đoạn:** E — Nâng cao · **Khối:** P6 — Multi-Agent & Advanced Capabilities · **Phân loại:** Advanced · **Ánh xạ:** Phase 6a; ADR-013; OQ-21; [execution-engine](../../architecture/execution-engine.md) §4.2; ADR-036
> **Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Thay đổi của mỗi job ghi được merge vào nhánh tích hợp của session theo chiến lược chốt ở ADR đóng OQ-21. Conflict trả về dạng `MergeResult.conflict{files}` và không bao giờ để nhánh tích hợp ở trạng thái dở; conflict được giao cho manager bằng job sửa, hoặc escalate. Sau mỗi merge thành công, integration gate chạy bắt buộc; gate fail thì merge bị hoàn lại. Nhánh của người dùng không bị đụng tới. Step 078 dùng cơ chế này trong stage `implement`; Step 083 đếm conflict chưa xử lý.

## 2. Description

[execution-engine](../../architecture/execution-engine.md) §4.2: merge vào nhánh tích hợp của session; conflict thì manager xử lý hoặc escalate (OQ-21); sau merge luôn chạy integration gate. Merge không phải tool cho model; Runtime ra lệnh ([tool-system](../../architecture/tool-system.md) §4.6). Merge lỗi thì giữ nguyên worktree để điều tra (execution-engine §8).

Cách tiếp cận `[ĐỀ XUẤT]`:
- Merge là một phần của việc hoàn tất job ghi: sau khi job qua gate của chính nó và `finalize` (Step 073), Runtime chạy `integrate(job)`. Job chỉ `succeeded` khi đã merge và integration gate pass; conflict không giải được → `escalated: merge_conflict`; integration gate fail → `failed: integration_failed`. Không cần trạng thái job mới ([lifecycle](../../design/lifecycle-and-data-flow.md) §2).
- Nhánh tích hợp được checkout trong một worktree riêng của session (`<worktrees_root>/<session>/_integration`), không bao giờ trong cây làm việc chính. Người dùng nhận nhánh tích hợp cùng báo cáo và tự quyết định đưa vào nhánh của mình.
- Phân lớp: `python/execution/merge.py` chỉ làm thao tác git. Phần ghép merge → integration gate → hoàn lại đặt ở `python/multi_agent/integration.py`, vì Execution Engine không được import Evaluation Engine (quy tắc phân lớp của Step 016).

**Trong phạm vi:**
- ADR đóng OQ-21: chiến lược merge và ai giải quyết conflict.
- `merge(job, target) -> MergeResult`; worktree tích hợp; khoá merge theo nhánh tích hợp.
- `integrate(job)`: merge, integration gate, hoàn lại khi fail, kết quả cho job cha.
- Luồng conflict: artifact conflict, job sửa cho manager, hoặc escalate theo ADR.

**Ngoài phạm vi:**
- Chọn và chạy job song song: [Step 074](STEP_074_parallel_scheduler.md).
- Stage `implement` của workflow `large_project`: [Step 078](STEP_078_workflow_large_project.md).
- Đưa nhánh tích hợp vào nhánh của người dùng, push: không làm (OQ-22, Step 063).

## 3. Tasks

1. Chốt OQ-21 trước khi code:
   - Phương án chiến lược: (a) merge commit `--no-ff` (giữ lịch sử của job, hoàn tác bằng revert một commit); (b) squash (mỗi job một commit trên nhánh tích hợp); (c) rebase nhánh job lên đỉnh tích hợp rồi fast-forward (lịch sử thẳng, nhưng viết lại nhánh job). Phương án giải conflict: manager của nhóm thử tối đa N lần rồi escalate (khuyến nghị trong [open-questions](../../open-questions.md)); hoặc luôn escalate.
   - Dữ liệu cần: prototype cả ba chiến lược trên repo fixture có conflict (số lệnh git, thời gian, khả năng truy vết job, cách hoàn tác); tương thích version git tối thiểu (Step 029, [ISSUES I-07](../ISSUES.md#i-07)); hành vi với kết thúc dòng CRLF/LF trên Windows.
   - Người quyết định: chủ dự án. Kết quả: ADR mới (số kế tiếp trong [decisions.md](../../design/decisions.md)), đóng OQ-21; `merge.strategy` và `merge.max_conflict_attempts` vào cấu hình mặc định.
2. Worktree tích hợp: tạo ở merge đầu tiên của session bằng `WorktreeManager` (Step 073) trên nhánh `shiro/<session>/integration`; gắn lại khi resume. Integration gate chạy trong worktree này.
3. `python/execution/merge.py` — `merge(job, target, *, strategy) -> MergeResult`, chạy trong worktree tích hợp qua runner của Step 028:
   - `target` phải có tiền tố `shiro/<session>/`; khác → `MergeError` trước khi chạy lệnh git nào.
   - Lấy khoá merge của `target` (mỗi lúc một merge), ghi sha đỉnh trước merge.
   - Merge nhánh `shiro/<session>/<job>` theo chiến lược của ADR; thông điệp commit chứa id job.
   - Conflict → liệt kê file conflict (`git diff --name-only --diff-filter=U`), `git merge --abort` (hoặc reset về sha trước merge), kiểm worktree tích hợp sạch, trả `MergeConflict{files, base, ours, theirs}`.
   - Lỗi git khác → khôi phục về sha trước merge, trả `MergeError{reason, stderr_ref}`.
   - Không bao giờ dùng `-X ours`/`-X theirs` hay tự chọn một phía khi có conflict.
4. `python/multi_agent/integration.py` — `integrate(job) -> IntegrationResult`, Runtime gọi khi job ghi đã qua gate của chính nó và có commit:
   1. `merge`; nếu `MergeOk` thì chạy integration gate qua `EvaluationEngine.verify` (Step 035) trong worktree tích hợp.
   2. Gate `pass` → kết quả `merged`; gọi `WorktreeManager.remove` cho worktree của job; job `succeeded`.
   3. Gate `fail` hoặc `inconclusive` → reset nhánh tích hợp về sha trước merge; job `failed: integration_failed`, kèm verdict và evidence; giữ worktree của job.
   4. `MergeConflict` → ghi artifact conflict (danh sách file, diff hai phía, sha ba điểm); chuyển sang luồng conflict (task 6); giữ worktree của job.
   5. `MergeError` → job `failed` với lý do lỗi git; giữ worktree (execution-engine §8).
   Kết quả ghi vào `JobResult.changes` (trường `merge` `[ĐỀ XUẤT]`) và `open_issues` trước khi cha nhận qua `await_jobs`.
5. Nguồn integration gate `[ĐỀ XUẤT về thứ tự]`: khoá `integration.gates` trong thiết lập theo dự án của người dùng ở `~/.shiro/`; nếu không có thì gate `command` của JobSpec cha, TaskGraph hoặc Requirements. Không bao giờ đọc gate từ file trong repo (ADR-025). Lệnh test trong `AGENTS.md` chỉ là dữ liệu: nó thành gate khi agent đưa vào TaskGraph/Requirements, và vẫn qua Permission Gate ([evaluation-engine](../../architecture/evaluation-engine.md) §4.2). Không có gate thực thi được → verdict `unverified` và ghi rõ trong kết quả — không bao giờ `pass` khi thiếu bằng chứng (ADR-017). Lệnh gate đi qua Permission Gate ([evaluation-engine](../../architecture/evaluation-engine.md) §9).
6. Luồng conflict theo ADR (phương án khuyến nghị):
   - Runtime tạo job sửa conflict với AgentSpec của manager (agent của job cha đã giao việc — không có khái niệm manager cứng trong lõi, ADR-010) `[ĐỀ XUẤT]`. Job sửa là job con của **cùng job cha** (anh em của job bị conflict) để không vượt `max_depth` của Step 072, và được tính vào `max_children`/`max_active_jobs`; vượt giới hạn → escalate ngay. Job sửa chạy trong worktree mới từ đỉnh nhánh tích hợp; Runtime chạy `git merge --no-commit` nhánh job vào worktree đó để để lại dấu conflict.
   - JobSpec của job sửa: `goal` "giải quyết conflict khi merge <job> vào nhánh tích hợp"; `acceptance` "không còn dấu conflict; integration gate pass"; `context_refs` = artifact conflict và JobResult của job; `scope.write` = danh sách file conflict (⊆ `scope.write` của job bị conflict, nên ⊆ quyền cha theo multi-agent §4.8); `gates` = integration gate + `scope`.
   - Job sửa `succeeded` → `integrate` lại; tối đa `max_conflict_attempts` lần. Hết số lần, job sửa fail, hoặc ADR chọn "luôn escalate" → job bị conflict kết thúc `escalated: merge_conflict` với danh sách file và tham chiếu bằng chứng.
7. Khi resume giữa chừng: merge dở trong worktree tích hợp (có `MERGE_HEAD`) → abort và reset về sha trước merge đã ghi trong event, rồi chạy lại `integrate` từ đầu.
8. Event: bắt đầu và kết quả merge, integration gate (`verdict_recorded`), reset nhánh tích hợp. Nếu contracts v1 thiếu loại event phù hợp, đề xuất bổ sung contracts (tăng `schema`) trước khi code.
9. Cập nhật execution-engine §4.2 và §8 theo ADR (chiến lược, worktree tích hợp, hoàn lại khi gate fail) trong cùng thay đổi.
10. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class MergeOk:
    commit: str
    files: tuple[str, ...]

@dataclass(frozen=True)
class MergeConflict:
    files: tuple[str, ...]
    base: str
    ours: str            # đỉnh nhánh tích hợp trước merge
    theirs: str          # đỉnh nhánh job

@dataclass(frozen=True)
class MergeError:
    reason: str
    stderr_ref: ArtifactRef | None

MergeResult = MergeOk | MergeConflict | MergeError

def merge(job: str, target: str, *, strategy: MergeStrategy) -> MergeResult: ...   # python/execution/merge.py

# python/multi_agent/integration.py
async def integrate(job: JobRecord, ctx: IntegrationContext) -> IntegrationResult: ...
# IntegrationResult.status: merged | conflict_resolved | escalated | integration_failed | error
```

**Hành vi:**
- Merge tuần tự theo nhánh tích hợp: hai `integrate` đồng thời được xếp hàng, không xen kẽ lệnh git.
- Sau mọi kết quả khác `merged`, đỉnh nhánh tích hợp bằng sha trước merge và worktree tích hợp sạch.
- Nhánh tích hợp luôn ở trạng thái đã qua integration gate (hoặc `unverified` được ghi rõ khi không có gate).

**Xử lý lỗi:**
- Lỗi git → `MergeError`, khôi phục về sha trước merge, giữ worktree của job.
- Integration gate không chạy được → `inconclusive`, xử lý như gate fail (hoàn lại merge), ghi lý do môi trường.

**Bảo mật:**
- Không bao giờ sửa, reset hay checkout nhánh không có tiền tố `shiro/<session>/`; không đụng `HEAD`, index và cây làm việc chính của người dùng.
- Job sửa conflict có quyền hiệu lực = quyền job cha ∩ JobSpec ∩ AgentSpec (multi-agent §4.8), với `scope.write` ⊆ `scope.write` của job bị conflict; lệnh gate đi qua Permission Gate.

**Giới hạn và hiệu năng:**
- `max_conflict_attempts` và timeout của integration gate cấu hình được, mặc định theo ADR.
- Ghi thời gian merge và thời gian integration gate vào event để Step 083 tính chi phí của cấp 1–2.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 035 – Evaluation Engine v0: gate command và scope (P2-12)](STEP_035_evaluation_engine_v0.md): `verify` cho integration gate, verdict kèm evidence, bất biến không `pass` khi thiếu bằng chứng.
- [Step 073 – Worktree cho job ghi (P6a)](STEP_073_worktree_lifecycle.md): nhánh job, nhánh tích hợp, `finalize`, `remove`/`keep`, worktree tích hợp và worktree cho job sửa.
- [Step 074 – Scheduler song song theo DAG và tập file sở hữu (P6a)](STEP_074_parallel_scheduler.md): các job ghi song song cần merge; job sửa conflict được xếp lịch như job thường.

**Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md).

**Quyết định cần có:** OQ-21 (chốt trong Step này bằng ADR); chính sách commit/push (OQ-22, Step 063).

**Công cụ / môi trường:** Windows; git đạt version tối thiểu; repo fixture có conflict tạo trong test; ScriptedProvider cho job sửa; không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/execution/merge.py` | `merge`, `MergeResult`, khoá merge |
| Module | `python/multi_agent/integration.py` | `integrate`, luồng conflict, hoàn lại khi gate fail |
| Test | `python/tests/integration/execution/test_merge.py` | Merge sạch, conflict, lỗi git, merge đồng thời, bảo vệ nhánh người dùng |
| Test | `python/tests/e2e/test_integration_flow.py` | Job sửa conflict và escalate qua HTTP API (ScriptedProvider) |
| ADR | `docs/design/decisions.md`, `docs/open-questions.md` | ADR đóng OQ-21 |
| Tài liệu | `docs/architecture/execution-engine.md` | §4.2, §8 theo ADR |

## 7. Acceptance Criteria

- [ ] AC1. ADR đóng OQ-21 có trong decisions.md, gồm số đo prototype của ba chiến lược; cấu hình mặc định có `merge.strategy`, `merge.max_conflict_attempts` đúng ADR.
- [ ] AC2. Merge sạch → `MergeOk`; commit trên nhánh tích hợp có id job trong thông điệp; event `verdict_recorded` của integration gate có `seq` ngay sau event kết quả merge; worktree của job đã bị xoá.
- [ ] AC3. Fixture conflict → `MergeConflict.files` đúng danh sách mong đợi; sha đỉnh nhánh tích hợp không đổi; `git status --porcelain` của worktree tích hợp rỗng; worktree và nhánh của job còn nguyên.
- [ ] AC4. E2E: conflict → job sửa được tạo với AgentSpec của manager, là con của cùng job cha (độ sâu bằng job bị conflict), `scope.write` ⊆ quyền cha, `context_refs` trỏ tới artifact conflict; job sửa giải xong → `integrate` lại → job `succeeded`. Kịch bản job sửa fail `max_conflict_attempts` lần → job `escalated` với lý do `merge_conflict`, danh sách file và tham chiếu artifact.
- [ ] AC5. Merge sạch nhưng integration gate fail → đỉnh nhánh tích hợp về sha trước merge; job `failed: integration_failed` kèm evidence; không có kết quả `succeeded`.
- [ ] AC6. Không có gate thực thi được → verdict `unverified` được ghi trong `JobResult`; không có `pass`.
- [ ] AC7. Hai `integrate` chạy đồng thời → event merge của hai job không xen kẽ; nhánh tích hợp cuối chứa cả hai thay đổi.
- [ ] AC8. `target` không có tiền tố `shiro/<session>/` → `MergeError`, không lệnh git nào được chạy (runner giả ghi nhận 0 lời gọi).
- [ ] AC9. Sau toàn bộ kịch bản: `git for-each-ref refs/heads` (bỏ `refs/heads/shiro/`), `HEAD` và `git status --porcelain` của cây làm việc chính giống hệt trước khi chạy.
- [ ] AC10. `python -m pytest python/tests/integration/execution python/tests/e2e -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/execution` không import `python/evaluation`).

## 8. Testing

- **Unit:** chọn kết quả `integrate` theo `MergeResult` và verdict (runner và engine giả); dựng JobSpec của job sửa; kiểm tiền tố `target`.
- **Integration:** repo git tạm với ba nhánh job (một sạch, một conflict, một làm gate fail); merge đồng thời; resume khi có `MERGE_HEAD`.
- **E2E:** qua HTTP API với ScriptedProvider: luồng conflict → job sửa → merged; luồng hết số lần → escalated.
- **Lệnh:** `python -m pytest python/tests/integration/execution python/tests/e2e -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** `git log --graph shiro/<session>/integration` sau kịch bản e2e, xác nhận mỗi job truy vết được qua thông điệp commit.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P6 |
