# Step 078 – Workflow large_project và workflow plugin (P6b)

> **Giai đoạn:** E — Nâng cao · **Khối:** P6 — Multi-Agent & Advanced Capabilities · **Phân loại:** Advanced · **Ánh xạ:** Phase 6b; ADR-014; [planning-engine](../../architecture/planning-engine.md) §4.3; ADR-036
> **Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Workflow khai báo `large_project` (analyze → implement → verify) chạy được ở cấp 2. Vòng implement ↔ verify có `max_iterations`, dừng khi không tiến triển, và khi chạm giới hạn thì escalate kèm tóm tắt và bằng chứng. Workflow trở thành một loại plugin (`kind: workflow`) nạp qua plugin loader. E2E phủ đủ ba nhánh của [lifecycle](../../design/lifecycle-and-data-flow.md) §5. Step 083 đo cấp 2 bằng workflow này; Step 090 viết hướng dẫn viết workflow.

## 2. Description

ADR-014: model quyết định làm gì; runtime kiểm soát thứ tự, số vòng lặp và khi nào dừng. Hành vi của luồng dự án lớn là THỐNG NHẤT (yêu cầu của chủ dự án: phân tích → code → test, test lỗi thì quay lại code, lặp tới khi hết vấn đề); định dạng là ĐỀ XUẤT ([planning-engine](../../architecture/planning-engine.md) §4.3). Workflow engine (stage, `on`, `loops`, `on_limit`) đã có từ Step 059. planning-engine §10: bắt đầu với hai workflow cố định rồi mới mở cho plugin; Step này làm cả hai việc theo thứ tự đó.

Định nghĩa (theo planning-engine §4.3; file thật là JSON theo ADR-031; ví dụ dưới viết dạng YAML để dễ đọc và được chuyển sang JSON ở Step 010):

```yaml
kind: workflow
name: large_project
stages:
  - { id: analyze,   team: analysis, on: { succeeded: implement, failed: escalate } }
  - { id: implement, team: code,     on: { succeeded: verify,    failed: escalate } }
  - { id: verify,    team: test,     on: { succeeded: done,      failed: implement } }
loops:
  - { between: [implement, verify], max_iterations: 3, stop_on_no_progress: true }
on_limit: escalate
```

Luồng (lifecycle §5): team analysis tạo Requirements, Plan, TaskGraph → manager team code giao việc song song cho worker có tập file sở hữu không giao nhau (Step 074) → merge và integration gate (Step 075) → `change_set` → team test kiểm → pass thì `done`; fail còn vòng thì tạo job sửa kèm failure memory (Step 066); vượt giới hạn hoặc không tiến triển thì escalate.

**Trong phạm vi:**
- File workflow `large_project`; truyền artifact giữa stage bằng tham chiếu.
- Job sửa kèm failure memory; phát hiện không tiến triển giữa các vòng; `on_limit: escalate` có báo cáo.
- Handler nạp `kind: workflow`; nối khoá team của TeamRegistry vào giới hạn theo team của scheduler.
- E2E ba nhánh.

**Ngoài phạm vi:**
- Quyết định cấp điều phối: [Step 077](STEP_077_pm_agent_orchestration.md).
- Chọn model cho vai trò: [Step 079](STEP_079_model_routing.md).
- So sánh cấp 0/1/2: [Step 083](STEP_083_phase6_exit_m6.md).

## 3. Tasks

1. Đọc workflow engine (Step 059), chữ ký lỗi và failure memory (Step 066), định dạng báo cáo escalate và luồng phản hồi của người (Step 068), `integrate` (Step 075), TeamRegistry (Step 076), định tuyến cấp 2 (Step 077).
2. Viết `python/planning/workflows/large_project.json` đúng planning-engine §4.3. `max_iterations` lấy giá trị trong tài liệu làm mặc định, ghi đè được bằng cấu hình (hiệu chỉnh theo OQ-12).
3. Đầu vào/đầu ra của stage, chỉ truyền bằng `context_refs` (ADR-012):
   - `analyze` → artifact `requirements`, `plan`, `task_graph`; validate bằng Step 058 trước khi chuyển stage. Không hợp lệ → trả lỗi cho team analysis; quá N lần (cấu hình) → escalate, không chạy `implement`.
   - `implement` → `change_set` = nhánh tích hợp + tham chiếu diff; job của worker dùng trường `task` (Step 074) để `scope.write` ⊆ tập file sở hữu của task.
   - `verify` → verdict và báo cáo test.
4. Gate của stage `verify`: gate `command` lấy từ Requirements/TaskGraph và từ thiết lập theo dự án của người dùng ở `~/.shiro/`, không bao giờ từ file trong repo (ADR-025). Lệnh test trong `AGENTS.md` chỉ thành gate khi team analysis đưa vào Requirements/TaskGraph, và vẫn qua Permission Gate. Gate chạy trên nhánh tích hợp (worktree tích hợp của Step 075); `pass` chỉ đến từ gate thực thi được (ADR-017).
5. Job sửa (verify fail, còn vòng): workflow tạo job `implement` mới với `context_refs` tới báo cáo test và danh sách chữ ký lỗi. L4 của các job trong vòng sửa chứa failure memory (chữ ký, cách sửa đã thử, kết quả — Step 066) để agent không lặp cách sửa đã thất bại.
6. Không tiến triển: so tập chữ ký lỗi của `verify` ở vòng k với vòng k−1 (Step 066). Trùng (ngưỡng theo OQ-12) và `stop_on_no_progress: true` → dừng vòng; vượt `max_iterations` → dừng vòng. Cả hai trường hợp → `on_limit: escalate`.
7. Escalate: báo cáo theo định dạng của Step 068 gồm phần đã xong (stage, artifact, nhánh tích hợp), phần chưa xong (task, test còn fail), lý do (`max_iterations` | `no_progress`), bằng chứng (verdict, tham chiếu output). PM nhận báo cáo và chuyển cho người dùng.
8. Handler nạp `kind: workflow` (đăng ký với plugin loader của Step 047): validate theo [contracts](../../design/contracts.md) §8; mỗi stage có đúng một trong `team`/`agent`; `team` phải có trong TeamRegistry, `agent` phải tồn tại; `on` chỉ trỏ tới stage có thật hoặc `done`/`escalate`; mọi chu trình tạo bởi `on` phải nằm trong một `loops[]` có `max_iterations` (không có vòng vô hạn). Schema không có trường quyền; trường lạ → lỗi. Lỗi → bỏ qua plugin, event `plugin_failed`.
9. Plugin không nâng quyền team (planning-engine §9): job của mỗi stage có quyền = quyền job cha ∩ quyền của team (Step 076). Workflow đặt team chỉ đọc vào stage cần ghi thì tool ghi bị Gate từ chối.
10. Nối `TeamRegistry.team_of` (Step 076) làm khoá team cho giới hạn theo team của scheduler (Step 074), thay cho tiền tố id tạm thời.
11. Fixture workflow plugin `python/tests/fixtures/workflows/fixture_review_loop/` (ví dụ implement ↔ review) nạp chỉ bằng cấu hình.
12. Nếu định dạng thật khác ví dụ, cập nhật planning-engine §4.3 và contracts §8 trong cùng thay đổi.
13. Viết test theo mục 8.

## 4. Technical Requirements

**Interface** (dùng lại workflow engine của Step 059):

```python
def load_workflow_plugin(manifest_path: Path, teams: TeamRegistry) -> WorkflowDef: ...  # handler kind: workflow
def validate_workflow(defn: WorkflowDef, teams: TeamRegistry) -> ValidationReport: ...
def progress_made(prev: frozenset[str], curr: frozenset[str], threshold: int) -> bool: ... # so chữ ký lỗi
# Engine (Step 059): start_workflow(name, inputs) -> WorkflowRun
#                    on_stage_finished(run, stage, result) -> NextAction
```

**Hành vi:**
- Bộ đếm vòng và quyết định dừng nằm trong runtime, không phụ thuộc model (ADR-014); trạng thái `WorkflowRun` tái dựng được từ event `workflow_stage_changed`.
- Artifact đi giữa các stage chỉ bằng tham chiếu, không diễn giải lại (ADR-012).
- Mọi job trong workflow kết thúc ở trạng thái cuối trong giới hạn đã đặt ([testing/strategy](../../testing/strategy.md) §6).

**Xử lý lỗi:**
- Artifact của `analyze` không hợp lệ → lỗi trả cho team analysis; quá N lần → escalate.
- Team của stage không còn trong registry khi chạy (plugin lỗi) → workflow `escalated` với lý do rõ ràng, không bỏ qua stage.

**Bảo mật:**
- Workflow plugin không mở rộng được quyền, ngân sách hay danh sách team mà PM/người dùng cho phép.
- Chỉ nạp workflow từ thư mục plugin được phép (OQ-15).

**Giới hạn và hiệu năng:**
- `max_iterations` và ngưỡng không tiến triển cấu hình được; tổng ngân sách của workflow ≤ ngân sách job gốc (Step 072).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 059 – Workflow engine và workflow small_task](STEP_059_workflow_engine_small_task.md): engine stage/`on`/`loops`/`on_limit`, `record_decision`, event `workflow_stage_changed`.
- [Step 066 – Chữ ký lỗi, failure memory và phát hiện không tiến triển](STEP_066_failure_memory_no_progress.md): chữ ký lỗi, failure memory trong L4, phát hiện `no_progress`.
- [Step 068 – Luồng escalate và phản hồi của người](STEP_068_escalation_flow.md): định dạng báo cáo escalate có cấu trúc (phần xong, phần chưa xong, lý do, bằng chứng) cho `on_limit: escalate`; job `blocked` nhận phản hồi của người qua HTTP.
- [Step 075 – Merge kết quả worker và integration gate; chốt OQ-21 (P6a)](STEP_075_merge_integration_gate.md): `integrate`, nhánh tích hợp và worktree tích hợp cho stage `verify`.
- [Step 076 – Team Registry và team plugin (P6b)](STEP_076_team_registry_plugins.md): team `analysis`, `code`, `test`; `team_of`; quyền theo team.
- [Step 077 – PM agent và quyết định cấp điều phối (P6b)](STEP_077_pm_agent_orchestration.md): cấp 2 gọi `start_workflow("large_project")`; PM nhận báo cáo escalate.

**Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md).

**Quyết định cần có:** ADR-031 (workflow là JSON, đã chốt); ngưỡng không tiến triển và giá trị vòng lặp (OQ-12, Step 012).

**Công cụ / môi trường:** Windows, git (worktree); test dùng ScriptedProvider; không gọi model thật.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Workflow | `python/planning/workflows/large_project.json` | Định nghĩa theo planning-engine §4.3 |
| Module | `python/planning/workflow.py`, `python/planning/workflow_plugins.py` | Handler `kind: workflow`, validate, so tiến triển giữa các vòng |
| Module | `python/runtime/` | Nối `team_of` vào scheduler |
| Fixture | `python/tests/fixtures/workflows/fixture_review_loop/` | Workflow plugin ngoài lõi |
| Test | `python/tests/unit/planning/test_large_project.py`, `test_workflow_plugins.py` | Validate, chuyển stage, vòng lặp, plugin lỗi |
| Test | `python/tests/e2e/test_large_project.py` | Ba nhánh của lifecycle §5 qua HTTP API |

## 7. Acceptance Criteria

- [ ] AC1. `large_project` validate theo schema workflow; test so từng `on`, `loops` và `on_limit` với planning-engine §4.3 đều khớp.
- [ ] AC2. E2E nhánh pass: analyze → implement (2 worker song song, merge, integration gate pass) → verify pass → `done`; báo cáo của PM có tham chiếu bằng chứng của verify.
- [ ] AC3. E2E nhánh sửa: verify fail lần 1 → job `implement` mới có `context_refs` tới báo cáo test và L4 chứa chữ ký lỗi (assertion của ScriptedProvider trên request); verify lần 2 pass; bộ đếm vòng = 2.
- [ ] AC4. E2E nhánh giới hạn: verify fail cùng chữ ký 2 lần liên tiếp → dừng vì `no_progress` trước `max_iterations`; kịch bản chữ ký khác nhau mỗi vòng → dừng đúng ở `max_iterations`. Cả hai kết thúc `escalated` với báo cáo đủ 4 phần (đã xong, chưa xong, lý do, bằng chứng).
- [ ] AC5. TaskGraph không hợp lệ từ `analyze` → lỗi trả cho team analysis; quá N lần → `escalated`; không có job `implement` nào được tạo.
- [ ] AC6. Workflow fixture nạp chỉ bằng cấu hình và chạy được. Bảng plugin lỗi (team không tồn tại, chu trình không có `loops`, stage có cả `team` lẫn `agent`, trường lạ) → `plugin_failed` có lý do; lõi chạy bình thường.
- [ ] AC7. Workflow đặt team chỉ đọc (`review`) vào stage ghi → tool ghi bị `policy_denied`; không file nào trong worktree thay đổi.
- [ ] AC8. Giới hạn theo team của scheduler dùng `team_of`: property test của Step 074 vẫn pass với khoá team từ TeamRegistry.
- [ ] AC9. `python -m pytest python/tests/unit/planning python/tests/e2e -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** validate workflow (bảng hợp lệ/lỗi); chuyển stage theo kết quả; bộ đếm vòng; `progress_made`; quyền của stage.
- **E2E:** `python/tests/e2e/test_large_project.py` qua HTTP API với ScriptedProvider cho PM, analysis, code (manager + 2 worker), test; repo git tạm; ba nhánh pass / sửa / giới hạn.
- **Lệnh:** `python -m pytest python/tests/unit/planning python/tests/e2e -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc báo cáo escalate của kịch bản giới hạn, xác nhận người không đọc log vẫn hiểu phần chưa xong và lý do.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P6 |
