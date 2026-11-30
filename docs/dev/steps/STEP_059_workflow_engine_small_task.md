# Step 059 – Workflow engine và workflow small_task

> **Giai đoạn:** E — Nâng cao · **Khối:** P4 — Coding Workflow · **Phân loại:** Core · **Ánh xạ:** [planning-engine](../../architecture/planning-engine.md) §4.2–§4.3, §5; ADR-011, ADR-014; [contracts](../../design/contracts.md) §8; ADR-036
> **Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Runtime chạy job gốc qua một workflow khai báo thay vì gọi thẳng Agent Core. Workflow engine đọc định nghĩa theo contracts §8 (`stages`, `on`, `loops`, `on_limit`), quyết định bước tiếp theo sau mỗi stage (`start_stage` | `retry_stage` | `done` | `escalate`), đếm vòng và áp `max_iterations`. Workflow mặc định `small_task` có một stage `implement` do agent `default` chạy ở cấp 0. Mỗi request ghi một quyết định cấp điều phối (trước Phase 6 luôn là cấp 0). Request gửi qua HTTP chạy qua `small_task` cho kết quả tương đương cách chạy trực tiếp của Phase 2.

## 2. Description

ADR-014: model quyết định làm gì; runtime kiểm soát thứ tự, số vòng lặp và khi nào dừng. [planning-engine.md](../../architecture/planning-engine.md) §4.3 mô tả hai workflow cố định. Step này làm engine tổng quát và `small_task`; `large_project` cần team và job con nên để tới [Step 078](STEP_078_workflow_large_project.md). Trước Phase 6b chưa có team, nên stage của `small_task` dùng `agent: default` (AgentSpec mặc định của Step 041). Từ Phase 6b chỉ cần đổi file workflow thành `team: code`, không sửa engine.

Engine là hàm thuần trên (định nghĩa, trạng thái run, kết quả stage). Trạng thái run là hàm của event `workflow_stage_changed`, nên resume (Step 039) dựng lại được. Agent Core không biết workflow (agent-core §6, §10): Runtime gọi engine, engine không gọi Core. Theo ADR-010, lõi không có khái niệm PM hay team cố định: người ra quyết định điều phối chỉ là "một agent" hoặc "người dùng", danh tính lấy từ cấu hình.

**Trong phạm vi:**
- Loader và validator định nghĩa workflow (JSON, ADR-031); workflow dựng sẵn `small_task`.
- `start_workflow`, `on_stage_finished` → `NextAction`; bộ đếm vòng, `max_iterations`, `on_limit`.
- `record_decision(OrchestrationDecision)`; event `workflow_stage_changed`.
- Gate theo stage, gộp với nguồn gate của Step 035.
- Runtime chạy job gốc qua `small_task`; test e2e qua HTTP.

**Ngoài phạm vi:**
- Stage do team đảm nhận, stage chạy thành job con: [Step 076](STEP_076_team_registry_plugins.md), [Step 078](STEP_078_workflow_large_project.md).
- Agent điều phối đề xuất cấp 1/2 và chọn workflow: [Step 077](STEP_077_pm_agent_orchestration.md).
- Phát hiện không tiến triển giữa các vòng (`stop_on_no_progress` thật): dữ liệu từ [Step 066](STEP_066_failure_memory_no_progress.md), dùng ở Step 078.
- Báo cáo escalate và phản hồi của người: [Step 068](STEP_068_escalation_flow.md).
- Nạp workflow từ plugin (`kind: workflow`): Step 078.

## 3. Tasks

1. Đọc mục Workflow và Event của contracts v1 (Step 016) và ADR-031 (JSON). Trường `stages[].gates` (evaluation-engine §4.2: gate có thể lấy từ stage của workflow) đã được đề xuất ở [ISSUES I-23](../ISSUES.md#i-23); dùng đúng kết quả Step 010 chốt và sửa contracts.md §8 nếu còn thiếu.
2. Trong `python/planning/workflow.py`, hiện thực `WorkflowDef`, `StageDef`, `LoopDef`, `load_workflow(source)` và `validate_workflow(defn) -> ValidationReport` (dùng lại `ValidationReport` của Step 058). Quy tắc:
   - `name` và `stages[].id` duy nhất, khớp regex id của Step 058; stage đầu tiên là stage vào.
   - Mỗi stage có đúng một trong `agent` / `team` (contracts §8). Stage dùng `team` khi chưa có Team Registry (trước Step 076) → lỗi `team_registry_unavailable`.
   - Khoá của `on` thuộc `{succeeded, failed, escalated}` `[ĐỀ XUẤT]`; giá trị là id stage có thật, `done` hoặc `escalate`. Từ stage vào phải tới được `done`.
   - `loops[].between` là cặp stage có thật; `max_iterations ≥ 1`; `on_limit ∈ {escalate, fail}`.
   - Mọi chu trình trong đồ thị `on` (kể cả stage tự trỏ về chính nó) phải đi qua một cặp khai trong `loops`; nếu không → lỗi `unbounded_cycle`, vì không được có vòng lặp vô hạn (overview §8).
3. Viết `python/planning/workflows/small_task.json` đúng planning-engine §4.3: một stage `implement`, `agent: default`, `on: {succeeded: done, failed: escalate}`, không có `loops`.
4. Hiện thực `WorkflowEngine.start_workflow(name, inputs) -> WorkflowRun`: tạo `run_id`, phát `workflow_stage_changed{run, workflow, from: null, to: <stage vào>, action: "start_stage", iteration: 1}`, trả stage cần chạy kèm gate của stage.
5. Hiện thực `on_stage_finished(run, stage, result: JobResult) -> NextAction` theo bảng ở mục 4. Hàm chỉ được gọi khi job của stage ở trạng thái cuối `succeeded`, `failed` hoặc `escalated`. Job `blocked` chưa kết thúc stage. Huỷ do Runtime xử lý trực tiếp: run kết thúc `cancelled`, không đi qua hàm này.
6. Đếm vòng: với `loops[].between = [a, b]`, mỗi lần bắt đầu lại stage `a` sau khi `b` đã chạy trong cùng run là một vòng mới. Lần chuyển làm số vòng vượt `max_iterations` không được thực hiện; engine áp `on_limit`: `escalate` → `NextAction("escalate", reason="loop_limit")`; `fail` → `NextAction("done", outcome="failed", reason="loop_limit")` `[ĐỀ XUẤT · ISSUES I-23]`, vì planning-engine §5 chỉ có 4 loại NextAction.
7. `stop_on_no_progress`: định nghĩa Protocol `ProgressProbe.no_progress(run, history) -> bool`, hiện thực mặc định luôn trả `False` ở Step này. Kết quả stage `escalated` với `reason = no_progress` luôn dẫn tới `escalate`. Step 066 và 078 cung cấp hiện thực thật.
8. Mỗi `NextAction` phát đúng một `workflow_stage_changed{run, workflow, from, to, action, iteration, reason, job}`. Hiện thực reducer `WorkflowRun` từ các event này và đăng ký vào registry replay (Step 019).
9. Trong `python/planning/decision.py`, hiện thực `OrchestrationDecision` và `record_decision`. Trước Phase 6 chỉ chấp nhận `level = 0`, `workflow = "small_task"`, `decided_by = "default"`; giá trị khác → `ValueError` (Step 077 mở rộng). Người quyết định chỉ có ba loại `default` | `agent` | `user`; khi là `agent` thì ghi id AgentSpec trong `decider` — lõi không có giá trị riêng cho PM (ADR-010). Ghi bằng event theo contracts v1; loại event cho quyết định điều phối đã được đề xuất ở [ISSUES I-23](../ISSUES.md#i-23) (tên đề xuất `orchestration_decided` `[ĐỀ XUẤT]`), dùng đúng kết quả Step 010 chốt.
10. Gate theo stage: khi tạo job cho stage, truyền `stages[].gates` vào nguồn gate của Step 035, theo đúng thứ tự ưu tiên và quy tắc gộp đã có: JobSpec, stage của workflow, thiết lập theo dự án của người dùng trong `~/.shiro/` (ADR-025). Không bao giờ đọc gate từ repo đích; lệnh lấy từ `AGENTS.md` chỉ là dữ liệu và vẫn qua Permission Gate. Agent không sửa được gate của stage.
11. Tích hợp Runtime (Step 038): `submit` → `record_decision` (cấp 0) → `start_workflow("small_task")` → stage `implement` chạy chính job gốc với AgentSpec `default` → JobResult → `on_stage_finished`. `done` → JobResult của job gốc là kết quả của run; `escalate` → job gốc kết thúc `escalated`, giữ lý do của stage hoặc `loop_limit`. Workflow có hơn một stage bị Runtime từ chối với lỗi rõ ràng cho tới Step 078 (cần job con của Step 072); engine vẫn hỗ trợ và được unit test bằng kết quả stage giả.
12. Resume (Step 039): run đang dở được dựng lại từ event; stage đang chạy tiếp tục với job tương ứng, không tạo stage mới, không phát lại `start_stage`.
13. Trong `python/tests/e2e/`, chạy lại các kịch bản e2e đã có (Step 042) qua HTTP với `small_task` và so sánh với bản ghi trước khi có workflow (AC7). Ghi bản ghi đối chứng từ commit ngay trước Step này.
14. Cập nhật planning-engine.md §4.3, §5 và lifecycle-and-data-flow.md §3 nếu tên event, trường hoặc luồng khác tài liệu.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class StageDef:
    id: str
    agent: str | None
    team: str | None
    on: Mapping[str, str]            # succeeded | failed | escalated -> stage id | "done" | "escalate"
    gates: tuple[GateSpec, ...] = ()

@dataclass(frozen=True)
class LoopDef:
    between: tuple[str, str]
    max_iterations: int
    stop_on_no_progress: bool = False

@dataclass(frozen=True)
class NextAction:
    kind: Literal["start_stage", "retry_stage", "done", "escalate"]
    stage: str | None = None
    outcome: Literal["succeeded", "failed"] | None = None   # chỉ dùng với "done"
    reason: str | None = None

@dataclass(frozen=True)
class OrchestrationDecision:
    level: Literal[0, 1, 2]
    workflow: str
    teams: tuple[str, ...]
    reason: str
    decided_by: Literal["default", "agent", "user"]
    decider: str | None = None        # id AgentSpec khi decided_by = "agent"

class WorkflowEngine:
    def start_workflow(self, name: str, inputs: WorkflowInputs) -> WorkflowRun: ...
    def on_stage_finished(self, run: WorkflowRun, stage: str, result: JobResult) -> NextAction: ...
    def record_decision(self, decision: OrchestrationDecision) -> None: ...
```

**Hành vi** của `on_stage_finished`:

| Trường hợp | NextAction |
|---|---|
| `on[status]` là stage khác, chưa vượt giới hạn vòng | `start_stage(stage)` |
| `on[status]` là chính stage hiện tại, chưa vượt giới hạn vòng | `retry_stage(stage)` |
| `on[status] = done` | `done`, `outcome = succeeded` nếu status là `succeeded`, ngược lại `failed` |
| `on[status] = escalate`, hoặc status `escalated` mà `on` không khai | `escalate`, `reason` lấy từ JobResult |
| Status `failed` mà `on` không khai | `escalate(reason="unhandled_status")` |
| Chuyển làm số vòng vượt `max_iterations` | theo `on_limit` (Task 6) |

- Engine tất định: cùng định nghĩa và cùng chuỗi kết quả cho cùng chuỗi `NextAction` và event.
- `small_task` không đổi prompt, danh sách tool hay ngân sách của job so với Phase 2: L0–L3 của request giống hệt cách chạy trực tiếp.

**Xử lý lỗi:**
- Định nghĩa workflow lỗi lúc khởi động → Runtime không nhận request và báo lỗi cấu hình rõ ràng; không âm thầm quay về cách chạy trực tiếp.
- Không ghi được event khi chuyển stage → `EventStoreError`, dừng session an toàn (Step 019).

**Bảo mật:**
- Định nghĩa workflow là cấu hình tin cậy (thư mục dựng sẵn của lõi); không nhận workflow từ nội dung request hay từ model.
- Workflow không nâng quyền: quyền, phạm vi và ngân sách của stage lấy từ AgentSpec và JobSpec (planning-engine §9).

**Giới hạn và hiệu năng:**
- Thời gian xử lý của engine mỗi lần chuyển stage < 5 ms, không tính ghi event.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 035 – Evaluation Engine v0: gate command và scope (P2-12)](STEP_035_evaluation_engine_v0.md): `GateSpec`, nguồn gate và quy tắc gộp, `Verdict` trong `JobResult`.
- [Step 038 – Agent Runtime v0: session, job và phê duyệt](STEP_038_agent_runtime_v0.md): `submit`, job gốc, state machine job, huỷ, stream event.
- [Step 058 – Planning Engine v0: artifact kế hoạch và validate](STEP_058_planning_artifacts.md): `ValidationReport`, regex id, khung `python/planning/`.

**Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md).

**Quyết định cần có:** ADR-031 (workflow là JSON, đã chốt); `stages[].gates`, NextAction cho `on_limit: fail` và event quyết định điều phối ([ISSUES I-23](../ISSUES.md#i-23), Step 010 chốt). ADR-011 và ADR-014 vẫn ở trạng thái Proposed; Step này hiện thực đúng nội dung đề xuất, không đổi chúng.

**Công cụ / môi trường:** Windows; ScriptedProvider (Step 020) cho e2e; không cần model thật.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/planning/workflow.py` | `WorkflowDef`, loader, validator, `WorkflowEngine`, reducer `WorkflowRun` |
| Module | `python/planning/decision.py` | `OrchestrationDecision`, `record_decision` |
| Workflow | `python/planning/workflows/small_task.json` | Workflow mặc định cấp 0 |
| Module | `python/runtime/` (cập nhật) | Runtime chạy job gốc qua workflow |
| Test | `python/tests/unit/planning/test_workflow.py`, `test_decision.py` | Unit test engine, validator, quyết định |
| Test | `python/tests/e2e/test_small_task_workflow.py` | E2E qua HTTP, so sánh với bản ghi đối chứng |
| Tài liệu | `docs/design/contracts.md` §8–§9, `docs/architecture/planning-engine.md` | Trường `stages[].gates`, event mới (nếu được chấp nhận) |

## 7. Acceptance Criteria

- [ ] AC1. `small_task` qua `validate_workflow` cho `ok = True`. Bảng định nghĩa sai cho đúng mã lỗi: stage có cả `agent` và `team`; không có cả hai; `on` trỏ stage không tồn tại; không tới được `done`; tự lặp không khai `loops` (`unbounded_cycle`); `loops` trỏ stage lạ; stage dùng `team` (`team_registry_unavailable`).
- [ ] AC2. Với `small_task`: kết quả `succeeded` → `done(outcome="succeeded")`; `failed` → `escalate`; `escalated` với `reason = no_progress` → `escalate(reason="no_progress")`.
- [ ] AC3. Workflow fixture 3 stage dạng `large_project` nhưng dùng `agent`, `max_iterations = 3`: `verify` fail liên tiếp cho đúng 3 lần bắt đầu `implement`; lần chuyển thứ 4 bị chặn và trả `escalate(reason="loop_limit")`; đổi `on_limit: fail` → `done(outcome="failed", reason="loop_limit")`. Số event `workflow_stage_changed` khớp bảng mong đợi trong fixture.
- [ ] AC4. Mỗi `NextAction` sinh đúng một `workflow_stage_changed`; replay các event này cho `WorkflowRun` bằng trạng thái lúc chạy (so sánh dataclass).
- [ ] AC5. Mỗi request có đúng một event quyết định điều phối, ghi trước `workflow_stage_changed` đầu tiên, với `level = 0`, `workflow = "small_task"`, `decided_by = "default"`; `record_decision(level=1)` → `ValueError`.
- [ ] AC6. Kịch bản scripted có một gate `command` chỉ khai ở stage: gate đó xuất hiện trong `verdict.evidence` của JobResult.
- [ ] AC7. Các kịch bản e2e đã có chạy qua HTTP với `small_task`: `status`, `reason`, `verdict.result`, `changes.files` giống bản ghi đối chứng; chuỗi event (bỏ `seq`, `ts`, `workflow_stage_changed` và event quyết định điều phối) giống hệt; request gửi tới ScriptedProvider giống từng byte.
- [ ] AC8. Kill server khi stage `implement` đang chạy rồi resume: không có `workflow_stage_changed` mới cho tới khi job kết thúc; run kết thúc `done` đúng một lần.
- [ ] AC9. `python -m pytest python/tests/unit/planning python/tests/e2e -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/planning` không import `python/core` hay `python/runtime`).

## 8. Testing

- **Unit:** bảng validator; bảng `on_stage_finished` cho mọi tổ hợp status × khai báo `on`; đếm vòng và `on_limit` (cả `escalate` và `fail`); `retry_stage` có khai `loops`; replay `WorkflowRun`; `record_decision` hợp lệ/không hợp lệ; `ProgressProbe` giả trả `True` dẫn tới `escalate`.
- **Integration / e2e:** Runtime thật + ScriptedProvider + HTTP API: các kịch bản e2e cũ qua `small_task`; kill và resume giữa stage.
- **Lệnh:** `python -m pytest python/tests/unit/planning python/tests/e2e -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** gửi một request qua HTTP, theo dõi SSE, xác nhận thấy event quyết định điều phối và `workflow_stage_changed` theo đúng thứ tự trước và sau các event của job.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P4 |
