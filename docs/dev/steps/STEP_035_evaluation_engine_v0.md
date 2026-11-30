# Step 035 – Evaluation Engine v0: gate command và scope (P2-12)

> **Giai đoạn:** D — Evals · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-12; ADR-017; ADR-025; [evaluation-engine](../../architecture/evaluation-engine.md) §4, §8–§10; [contracts](../../design/contracts.md) §6; [security](../../architecture/security.md) §7; ADR-036
> **Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có `EvaluationEngine.verify(job, workspace, gates) -> Verdict` chạy gate `command` và `scope`, trả verdict kèm bằng chứng thực thi, và bảo đảm bất biến của ADR-017: không bao giờ ra `pass` khi thiếu bằng chứng. Có hàm phân giải nguồn gate (JobSpec → thiết lập theo dự án của người dùng trong `~/.shiro/` → lệnh test trong `AGENTS.md`, ADR-025). Agent Core (Step 037) gọi `verify` khi agent gọi `finish`.

## 2. Description

Theo [evaluation-engine](../../architecture/evaluation-engine.md) §4.1, `pass` chỉ đến từ gate thực thi được; job không có gate thực thi được thì verdict cao nhất là `unverified`. Phase 2 chỉ cần gate `command` và `scope` (§10). Lệnh gate vẫn phải qua Permission Gate (§9): Evaluation là nơi gọi Gate thứ hai, sau `ToolRegistry.dispatch` ([security](../../architecture/security.md) §7). Gate không lấy từ tham số tool, nên agent không sửa được định nghĩa gate.

Ghi chú thứ tự: task-breakdown đặt P2-12 sau P2-09; kế hoạch thêm phụ thuộc vào Gate (030) và checkpoint (029), và đặt Step này trước Agent Core vì `finish` gọi `verify` ([ISSUES I-04](../ISSUES.md#i-04)).

Quy tắc gộp verdict (theo thứ tự):

| Điều kiện | Verdict |
|---|---|
| Có gate không đạt | `fail{failures}` |
| Không có gate fail, có gate không chạy được | `inconclusive{reason}` |
| Có ít nhất một gate `command` đạt kèm bằng chứng | `pass` |
| Không có gate, hoặc chỉ có gate `scope` đạt | `unverified` |

Gate `scope` không chứng minh công việc đúng, nên một mình nó không tạo được `pass` `[ĐỀ XUẤT — diễn giải "gate thực thi được" của §4.1]`. `needs_attention` chỉ do gate review tạo ra ([Step 069](STEP_069_review_gate.md)); Step này chỉ khai báo giá trị đó trong kiểu `Verdict`.

**Trong phạm vi:**
- `Verdict`, `Evidence`, `Failure` và bất biến của chúng.
- Gate `command`, gate `scope`, quy tắc gộp, phân giải nguồn gate.
- Event `verdict_recorded`.

**Ngoài phạm vi:**
- Baseline, regression, test flaky: [Step 065](STEP_065_baseline_regression_gates.md). Chữ ký lỗi, failure memory, `no_progress`: [Step 066](STEP_066_failure_memory_no_progress.md). `tests_selected`: Step 067. Review: Step 069.
- Đọc `AGENTS.md` và trích lệnh test: [Step 036](STEP_036_context_manager_v0.md) (Step này nhận kết quả dưới dạng dữ liệu).
- Ghi gate vào job lúc tạo job: [Step 038](STEP_038_agent_runtime_v0.md).

## 3. Tasks

1. Trong `python/evaluation/verdict.py`, định nghĩa `Evidence`, `Failure`, `Verdict` (interface ở mục 4) khớp `JobResult.verdict` của contracts §6. `Verdict.__post_init__` kiểm bất biến: `result` là `pass` hoặc `needs_attention` thì phải có ít nhất một `Evidence` với `gate == "command"`, `exit == expect_exit` và `output_ref` khác `None`; vi phạm → `VerdictInvariantError`. `fail` phải có `failures` khác rỗng; `inconclusive` phải có `reason`.
2. Trong `python/evaluation/gates.py`, định nghĩa `CommandGate{run, expect_exit=0, timeout_s?, profile?}`, `ScopeGate{protect_tests=False}` `[ĐỀ XUẤT trường protect_tests]` và `ResolvedGate{gate, source}`. Hàm thuần `resolve_gates(job_gates, user_project_gates, instruction_test_commands) -> tuple[ResolvedGate, ...]`: dùng `job_gates` nếu khác rỗng (`source="job"`); nếu không thì `user_project_gates` — gate trong thiết lập theo dự án của người dùng ở `~/.shiro/` (`"user_project_settings"`, ADR-025); nếu không thì mỗi lệnh test trích từ `AGENTS.md` thành một `CommandGate` (`"agents_md"`); không có gì → `()`. Shiro không đọc định nghĩa gate từ file nào trong repo đích; `AGENTS.md` chỉ là dữ liệu và lệnh lấy từ đó vẫn qua Permission Gate (task 5). Gate kiểu lạ → `GateConfigError`.
3. Ghi trong docstring: Runtime gọi `resolve_gates` một lần khi tạo job và lưu kết quả trong event `job_created` (Step 038). Sửa `AGENTS.md` hay thiết lập của người dùng trong lúc job chạy không đổi gate của job đó. `verify` không có tham số nào đến từ tool call.
4. Trong `python/evaluation/engine.py`, lớp `EvaluationEngine` nhận qua constructor: runner (Step 028), checkpointer (Step 029), hàm `check` + `policy` + nguồn luật phiên (Step 030), hàm xin phê duyệt (cùng Protocol với `ToolContext.request_approval` của Step 031, định nghĩa trong `python/contracts`), `EventSink`, `ArtifactStore`, `Clock`, cấu hình (`evaluation.command_timeout_s`, `evaluation.test_globs`).
5. Gate `command`:
   - Dựng `PermissionRequest(tool="evaluation.command", effects={exec}, command=run, shell=profile, mode=job.mode, targets=(cwd=workspace_root,))` và gọi `check` đúng một lần.
   - `deny` → `inconclusive`, `reason="gate_denied:<rule_id>"`. `ask` → xin phê duyệt; từ chối, hết hạn hoặc không giám sát → `inconclusive`, `reason="gate_not_approved"`.
   - Được phép → chạy bằng runner trong `workspace_root` (env allowlist, stdin rỗng, timeout = `timeout_s` hoặc cấu hình, profile = `profile` hoặc mặc định).
   - `Evidence{gate: "command", run, exit, duration_s, output_ref, stderr_ref, source}`; `output_ref` là artifact output đầy đủ do runner tạo.
   - `exit == expect_exit` → đạt. Khác → `Failure{gate: "command", run, exit, excerpt}` (excerpt gồm phần cuối output và các dòng lỗi).
   - Không khởi động được chương trình, hoặc output khớp mẫu "không tìm thấy lệnh" của profile (PowerShell `CommandNotFoundException`, bash exit 127) → `inconclusive`, `reason="command_not_found"` (không tính là lỗi code — §8).
   - Hết giờ → `Failure{kind: "timeout"}` `[ĐỀ XUẤT]` (treo thường do code; vẫn không thể ra `pass`).
6. Gate `scope` (`python/evaluation/scope.py`): lấy danh sách file đã đổi từ checkpoint đầu tiên của job (API diff của Step 029, gồm file mới chưa track và file bị xoá). Mỗi đường dẫn phải khớp ít nhất một glob của `job.scope.write` (dạng `/`, không phân biệt hoa thường). `protect_tests=True` → file đổi khớp `evaluation.test_globs` (mặc định ví dụ `tests/**`, `**/test_*.py`, `**/*Tests/**`) là vi phạm. Có vi phạm → `Failure{gate: "scope", violations}`. Không có checkpoint (repo không phải git) → `inconclusive`, `reason="no_checkpoint"`. `Evidence{gate: "scope", changed_files, checkpoint}`.
7. `verify` chạy gate theo thứ tự khai báo, không dừng sớm (để có đủ bằng chứng), gộp theo bảng ở mục 2, rồi phát `verdict_recorded{job, result, reason, failures, evidence}` qua `EventSink`.
8. Viết test theo mục 8, gồm property test liệt kê tổ hợp kết quả gate.
9. Nối `verify` vào vòng lặp (ADR-036): ở giai đoạn A, `finish` của Agent Core (Step 037) trả verdict `unverified`; Step này cho `finish` gọi `verify` của JobSpec và trả verdict theo kết quả gate, cập nhật test của Step 037 cho hành vi mới.

## 4. Technical Requirements

**Interface:**

```python
VerdictResult = Literal["pass", "needs_attention", "fail", "unverified", "inconclusive"]

@dataclass(frozen=True)
class Evidence:
    gate: Literal["command", "scope"]
    source: Literal["job", "user_project_settings", "agents_md"]
    run: str | None = None
    exit: int | None = None
    expect_exit: int | None = None
    duration_s: float | None = None
    output_ref: ArtifactRef | None = None
    stderr_ref: ArtifactRef | None = None
    changed_files: tuple[str, ...] = ()
    checkpoint: str | None = None

@dataclass(frozen=True)
class Verdict:
    result: VerdictResult
    evidence: tuple[Evidence, ...]
    failures: tuple[Failure, ...] = ()
    reason: str | None = None
    notes: tuple[str, ...] = ()            # dành cho needs_attention (Step 069)

def resolve_gates(job_gates: Sequence[GateSpec], user_project_gates: Sequence[GateSpec],
                  instruction_test_commands: Sequence[str]) -> tuple[ResolvedGate, ...]: ...

class EvaluationEngine:
    async def verify(self, job: JobSpec, workspace: Workspace,
                     gates: Sequence[ResolvedGate]) -> Verdict: ...
```

**Hành vi:**
- Bất biến ADR-017 được kiểm ở constructor của `Verdict`, nên không đường code nào tạo được `pass` thiếu bằng chứng.
- Gate `command` chạy qua runner, không qua `shell.run` (không phải tool call của model), nhưng vẫn qua Permission Gate đúng một lần.
- Ở chế độ `ask`, mỗi lần chạy gate là một lần hỏi; người dùng có thể duyệt mẫu cho cả phiên (Step 038) để không bị hỏi lại.

**Xử lý lỗi:**
- Lỗi hạ tầng trong lúc chạy gate (runner ném lỗi) → `inconclusive` với `reason` nêu loại lỗi; không ném ra Core.
- Cấu hình gate sai → `GateConfigError` lúc phân giải (khi tạo job), không phải lúc `verify`.

**Bảo mật:**
- Gate không lấy từ tham số tool; `finish` chỉ có `summary`.
- Output gate lưu artifact qua `ArtifactStore` (đã redact, Step 019); excerpt trong `Failure` đi qua Redactor.

**Giới hạn và hiệu năng:**
- Timeout mặc định của gate `command` lấy từ cấu hình (đề xuất 900 giây); gate `scope` < 2 giây với 1000 file đổi.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 016 – Contracts as code và quy tắc phân lớp package](STEP_016_contracts_as_code.md): `JobSpec`, `JobResult.verdict`, `ArtifactRef`, Protocol `EventSink`/`Clock`, test phân lớp.
- [Step 019 – Session store: event log, artifact store và replay (P2-02)](STEP_019_session_store.md): phát `verdict_recorded`, artifact output gate.
- [Step 028 – Process runner trên Windows (P2-09 phần 1)](STEP_028_process_runner_windows.md): chạy lệnh gate theo shell profile, timeout, output đầy đủ thành artifact.
- [Step 029 – Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2)](STEP_029_workspace_path_checkpoint.md): diff so với checkpoint cho gate `scope`, `workspace_root`.
- [Step 030 – Permission Gate v0 (P2-11)](STEP_030_permission_gate.md): `check` cho lệnh gate.
- [Step 037 – Agent Core v0 (P2-07)](STEP_037_agent_core_v0.md): `finish` gọi `verify` từ Step này (ADR-036).

**Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md).

**Quyết định cần có:** ADR-017 (nguyên tắc Accepted, cơ chế Proposed); ADR-025 (gate không đọc từ repo đích; thiết lập theo dự án nằm ở `~/.shiro/`, cách định danh dự án theo Step 018); contracts v1 mục JobSpec/JobResult (Step 010).

**Công cụ / môi trường:** Windows, git (repo tạm cho test gate `scope`).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/evaluation/verdict.py` | `Verdict`, `Evidence`, `Failure`, `VerdictInvariantError` |
| Module | `python/evaluation/gates.py` | `CommandGate`, `ScopeGate`, `ResolvedGate`, `resolve_gates`, `GateConfigError` |
| Module | `python/evaluation/scope.py` | Kiểm phạm vi diff |
| Module | `python/evaluation/engine.py` | `EvaluationEngine.verify` |
| Test | `python/tests/unit/evaluation/` | Verdict, gộp, nguồn gate, command, scope, property test |

## 7. Acceptance Criteria

- [ ] AC1. Gate `python -c "import sys; sys.exit(0)"` → `pass`; evidence có `run`, `exit == 0`, `duration_s > 0`, `output_ref` đọc lại được; `sys.exit(1)` → `fail` có excerpt; `expect_exit=1` với exit 1 → `pass`.
- [ ] AC2. Lệnh `nonexistent_cmd_xyz` → `inconclusive` (`command_not_found`); Gate trả `deny` → `inconclusive` (`gate_denied:<rule_id>`); phê duyệt bị từ chối → `inconclusive` (`gate_not_approved`). Gate giả đếm được đúng 1 lần gọi cho mỗi gate `command`, với `effects == {exec}` và `command == run`.
- [ ] AC3. Gate `scope` trên repo tạm: sau checkpoint, sửa `src/a.py` (trong `src/**`) và `README.md` → `fail` với `violations == ["README.md"]`; file mới chưa track ngoài phạm vi cũng bị phát hiện; `protect_tests=True` và sửa `tests/test_a.py` → `fail`; repo không phải git → `inconclusive` (`no_checkpoint`).
- [ ] AC4. Bảng gộp ≥12 tổ hợp cho đúng verdict; không có gate → `unverified`; chỉ có `scope` đạt → `unverified`; `scope` fail + `command` inconclusive → `fail`.
- [ ] AC5. `Verdict(result="pass", evidence=())` và `pass` chỉ có evidence `scope` → `VerdictInvariantError`. Property test liệt kê 0..3 gate × {đạt, không đạt, không chạy được, bị từ chối, hết giờ} × {command, scope} (≥500 tổ hợp): không tổ hợp nào ra `pass` mà thiếu evidence `command` đạt.
- [ ] AC6. `resolve_gates`: JobSpec có gate → chỉ dùng gate của JobSpec; JobSpec rỗng → gate trong thiết lập theo dự án của người dùng (`source == "user_project_settings"`); cả hai rỗng → lệnh từ `AGENTS.md` với `source == "agents_md"`; không có gì → `()`. File gate đặt trong `<repo>/.shiro/` của repo đích không ảnh hưởng kết quả (ADR-025). Chữ ký `verify` không nhận tham số nào từ tool call (kiểm bằng `inspect.signature`).
- [ ] AC7. Mỗi `verify` phát đúng một `verdict_recorded` chứa `result` và `evidence`.
- [ ] AC8. `python -m pytest python/tests/unit/evaluation -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/evaluation` không import `shiro.context`, `shiro.tools`, `shiro.core`, `shiro.runtime`).
- [ ] AC9. Sau Step này, `finish` của job có gate chạy `verify` và trả verdict theo gate; job không có gate vẫn trả `unverified`; test của Step 037 pass với hành vi mới.

## 8. Testing

- **Unit:** bất biến `Verdict`; `resolve_gates`; gate `command` với runner giả (đạt, không đạt, không tìm thấy lệnh, hết giờ) và Gate giả (allow/ask/deny); gate `scope` với checkpointer giả; bảng gộp; property test; event.
- **Integration:** gate `command` với PowerShell thật và gate `scope` với repo git tạm thật (checkpoint của Step 029).
- **Lệnh:** `python -m pytest python/tests/unit/evaluation -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc payload `verdict_recorded` của một lần chạy mẫu, xác nhận đủ bằng chứng như contracts §6.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn D, khối P2 |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: thêm task 9 và AC9 (nối verify vào Agent Core); thêm phụ thuộc Step 037 |
