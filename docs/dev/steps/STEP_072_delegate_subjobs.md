# Step 072 – delegate, await_jobs và job con (P6a)

> **Giai đoạn:** E — Nâng cao · **Khối:** P6 — Multi-Agent & Advanced Capabilities · **Phân loại:** Advanced · **Ánh xạ:** Phase 6a; ADR-009; ADR-010; ADR-012; [multi-agent](../../architecture/multi-agent.md) §4.5, §4.8, §5; ADR-034; ADR-036
> **Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Một agent có `delegate_targets` giao được việc cho agent khác bằng tool điều khiển `delegate` và nhận kết quả bằng `await_jobs`. `RuntimeHandle.spawn_child` chỉ tạo job con khi đích thuộc `delegate_targets`, quyền con ⊆ quyền cha, ngân sách con không vượt phần còn lại của cha, và các giới hạn `max_depth`, `max_children`, `max_active_jobs` còn chỗ. Step này hiện thực và chốt giá trị cho ba điểm "cần bổ sung" của ADR-010 (giới hạn, truyền context, kế thừa quyền) theo đề xuất ở multi-agent §4.8. Job con chạy tuần tự ở Step này. Step 073 (worktree), 074 (scheduler song song) và 076 (team) xây trực tiếp trên cơ chế này.

## 2. Description

Đa tác nhân thuộc nhóm năng lực Advanced nhưng là **yêu cầu đã thống nhất** (ADR-009, Accepted), không phải tuỳ chọn. ADR-010 (Accepted 2026-11-28, đóng OQ-03): agent là đơn vị duy nhất, giao việc là tool `delegate`; lõi không cứng hoá PM/team/worker, chỉ cung cấp template cấu hình ([multi-agent](../../architecture/multi-agent.md) §4.1–§4.2; [agent-core](../../architecture/agent-core.md) §4.1). Manager chỉ là agent có `delegate_targets`; cấp 0 là agent không có `delegate`. Agent Core không biết tới team hay PM.

ADR-010 để lại ba điểm cần bổ sung; multi-agent §4.8 có đề xuất `[ĐỀ XUẤT]`, Step này hiện thực và trình chủ dự án chốt:

| Điểm | Nội dung theo multi-agent §4.8 |
|---|---|
| Giới hạn | `max_depth` (job gốc độ sâu 0, đề xuất mặc định 2: PM → manager → worker); `max_children` (job con trực tiếp của một job); `max_active_jobs` (mỗi session, liên quan OQ-14). Vượt → `delegate` trả ToolResult lỗi có cấu trúc, không tạo job |
| Truyền context | Job con chỉ nhận `JobSpec` và `context_refs`, không nhận lịch sử hội thoại của cha. Context Manager lắp context mới: L0–L2 theo AgentSpec của con, L3 từ JobSpec. Kết quả về cha là `JobResult` cùng tham chiếu artifact |
| Kế thừa quyền | Quyền hiệu lực = giao(quyền job cha, JobSpec, AgentSpec con); `scope.write` con ⊆ cha; effects con ⊆ cha; chế độ tự chủ không cao hơn cha; luật "duyệt cho cả phiên" áp cho mọi job nhưng vẫn trong phạm vi của từng job; ngân sách ≤ phần còn lại của cha |

Hợp đồng job theo ADR-012 ([contracts](../../design/contracts.md) §6): `goal`, `acceptance`, `context_refs`, `scope`, `gates` là bắt buộc. `context_refs` là tham chiếu tới artifact hoặc file, không phải bản diễn giải lại (multi-agent §4.5). Các agent chỉ giao tiếp qua job và artifact (§4.7).

Hệ quả của quy tắc giao quyền (multi-agent §4.8, mục "Quyền khác với tool"): "quyền của job cha" là quyền hiệu lực của cha, tức đã giao với AgentSpec của cha. Agent điều phối cần giao việc ghi (template PM ở Step 077, manager ở Step 076) phải có `permissions.write: from_job`; nó không tự ghi được vì không có nhóm tool ghi trong `tools.groups`, không phải vì bị `deny`.

**Trong phạm vi:**
- Tool điều khiển `delegate`, `await_jobs`: schema, handler, chỉ có trong L0 của agent có `delegate_targets`.
- `RuntimeHandle.spawn_child` và thao tác chờ job con, với thứ tự kiểm tra cố định.
- Ba điểm của §4.8: hiện thực, giá trị mặc định, quyết định của chủ dự án.
- Bộ chạy job con tuần tự, huỷ dây chuyền, event `job_created` có `parent`, reducer cây job.

**Ngoài phạm vi:**
- Worktree cho job ghi: [Step 073](STEP_073_worktree_lifecycle.md). Ở Step này job con ghi chạy tuần tự trong `workspace_root` của cha.
- Chạy song song, giới hạn đồng thời theo provider/team: [Step 074](STEP_074_parallel_scheduler.md).
- Merge, integration gate: [Step 075](STEP_075_merge_integration_gate.md).
- Đích dạng `team:<name>`, template team: [Step 076](STEP_076_team_registry_plugins.md).
- Chọn model theo vai trò: [Step 079](STEP_079_model_routing.md). Ở đây model của job con phân giải từ `AgentSpec.model` của đích, giống job gốc.

## 3. Tasks

1. Chốt ba điểm cần bổ sung của ADR-010 trước khi code:
   - Phương án: đề xuất của multi-agent §4.8 (bảng ở mục 2); các biến thể cần chủ dự án chọn: `max_depth` mặc định 2 hay 3; `max_active_jobs` đếm job chưa ở trạng thái cuối hay chỉ job đang `running` (đề xuất: chưa ở trạng thái cuối, vì kiểm lúc tạo job); áp quy tắc ⊆ cho cả `scope.read` hay chỉ `scope.write` (đề xuất: cả hai).
   - Dữ liệu cần: độ sâu tối thiểu của tổ chức PM → manager → worker; ngân sách mặc định (OQ-12, Step 012); kết quả của kịch bản e2e ở mục 8.
   - Người quyết định: chủ dự án. Kết quả: ghi vào decisions.md theo quy tắc của file đó (ADR mới — số kế tiếp — hoặc cập nhật mục "Cần bổ sung" của ADR-010), đổi nhãn multi-agent §4.8 thành THỐNG NHẤT, giá trị mặc định vào `python/runtime/defaults/config.json`. `max_children` và `max_active_jobs` lấy giá trị tạm theo OQ-12; ADR đóng OQ-14 ở Step 074 rà lại `max_active_jobs`.
2. Đọc JobSpec, JobResult, AgentSpec, Event và Protocol `RuntimeHandle` trong contracts v1 (Step 016). Nếu Protocol chưa có thao tác chờ job con, hoặc payload `job_created` chưa có `parent` và `depth`, đề xuất bổ sung contracts (tăng version theo quy tắc của contracts.md) và cập nhật [agent-runtime](../../architecture/agent-runtime.md) §5 trước khi viết code. Không tự thêm trường ngoài contracts.
3. Tạo `python/multi_agent/delegate.py` gồm:
   - Tool `delegate`, `await_jobs` thuộc plugin đi kèm `python/plugins/tool_group/jobs/` (Step 093, ADR-037, `controls: ["jobs"]`); schema ở `schemas/delegate.json`, `schemas/await_jobs.json` của plugin.
   - `handle_delegate(args, ctx)`: validate, dựng `JobSpec` con, gọi `spawn_child`, trả `ToolResult{ok: true, data: {job_id}}`.
   - `handle_await_jobs(args, ctx)`: gọi thao tác chờ, trả danh sách `JobResult` rút gọn; nội dung lớn chỉ ở dạng tham chiếu artifact.
   - Truy cập Runtime qua một cổng hẹp trong `ToolContext` (chỉ `spawn_child` và chờ job con); nếu `ToolContext` của Step 031 chưa có, bổ sung đúng hai thao tác đó.
4. Schema `delegate` bắt buộc đích `agent` và 5 trường của JobSpec con: `goal` (chuỗi khác rỗng), `acceptance` (≥1 mục), `context_refs` (mỗi mục là `{artifact}` hoặc `{file}`), `scope` (có cả `read` và `write`; `write: []` là job chỉ đọc), `gates` (được phép rỗng nhưng phải ghi tường minh). Tuỳ chọn: `depends_on` (chỉ id job con của cùng cha), `budget`, `mode` (chỉ được hạ chế độ tự chủ).
5. Đăng ký: Runtime chỉ đưa `delegate` và `await_jobs` vào L0 của agent có `delegate_targets` khác rỗng; danh sách tool cố định trong suốt job đó (ADR-005). Hai tool đi qua `ToolRegistry.dispatch` như mọi tool. Effects khai báo `[ĐỀ XUẤT]`: không có effects trực tiếp, giống `finish` và `ask_user`; hiệu ứng thật xảy ra trong job con và đi qua Gate của job con.
6. Hiện thực `spawn_child(job_spec, agent_spec)` trong `python/runtime/handle.py` (file của Step 038). Kiểm theo thứ tự, dừng ở lỗi đầu tiên, không tạo job khi có lỗi:
   1. `job_spec.agent` thuộc `delegate_targets` của agent cha (so khớp chính xác id; `team:<name>` trả "chưa hỗ trợ" tới Step 076).
   2. Job gọi đang ở `running`.
   3. Giới hạn: `depth(cha) + 1 ≤ max_depth`; số job con trực tiếp của cha `< max_children`; số job chưa ở trạng thái cuối trong session `< max_active_jobs`.
   4. Quyền con ⊆ quyền cha (task 7).
   5. Tham chiếu: mọi `{artifact}` tồn tại trong ArtifactStore của session; mọi `{file}` nằm trong `scope.read` của con và tồn tại trong workspace.
   6. `depends_on` chỉ chứa job con của cùng cha, không tạo chu trình.
   7. Ngân sách (task 8).
7. Kế thừa quyền bằng hàm thuần `effective_permissions(parent_eff, job_spec, agent_spec) -> Permissions` và `check_child_envelope(parent_eff, child_requested) -> list[Violation]` trong `delegate.py`:
   - Quyền hiệu lực của job gốc = quyền của session/request ∩ AgentSpec gốc; của job con = quyền hiệu lực của cha ∩ JobSpec con ∩ AgentSpec con.
   - Glob chuẩn hoá: dấu `/`, không phân biệt hoa thường (NTFS); từ chối `..`, đường dẫn tuyệt đối, ổ đĩa (`C:`), UNC (`\\server`). Mỗi glob của con trong `scope.write` (và `scope.read`) phải được **chứng minh** nằm trong một glob của cha: bằng nhau; glob cha `<tiền tố>/**` và glob con bắt đầu bằng `<tiền tố>/`; hoặc glob cha là `**`. Không chứng minh được → vi phạm (fail-closed).
   - Effects: tập effects được phép của con ⊆ của cha (ví dụ cha `network: deny` thì con không có `network`).
   - Chế độ tự chủ: mặc định bằng chế độ của cha; `mode` trong JobSpec hoặc AgentSpec chỉ được hạ theo thứ tự `plan` < `ask` < `auto`; yêu cầu cao hơn → vi phạm. Luật `deny` của cha áp nguyên cho con.
   - Luật "duyệt cho cả phiên" áp cho mọi job trong session, nhưng Gate kiểm phạm vi của job (bước 2, [security](../../architecture/security.md) §4.2) trước luật `allow` (bước 4), nên luật phiên không mở được đường dẫn ngoài `scope` của job con.
   - Có vi phạm → ToolResult lỗi `permission_denied` liệt kê từng glob/trường vi phạm, kèm event `policy_denied`; không có `job_created`.
8. Ngân sách: dùng API cấp ngân sách cho job con của Step 027. `budget` yêu cầu lớn hơn phần còn lại của cha trừ phần đã giữ cho các con chưa kết thúc → `invalid_arguments` với `field: /budget` và `hint` nêu phần còn lại. Không truyền `budget` → lấy `limits` của AgentSpec đích, cắt xuống phần còn lại. Usage của con cộng dồn vào cha theo Step 027.
9. Truyền context: job con không có message nào từ lịch sử của cha. Runtime gọi Context Manager (Step 036) lắp context mới: L0–L2 theo AgentSpec của con, L3 là job brief dựng từ JobSpec (gồm danh sách `context_refs`: id, loại, kích thước). Job con đọc nội dung gốc bằng cơ chế đọc artifact theo dải dòng của Step 019/036, không có bước tóm tắt trung gian. Kết quả về cha chỉ là `JobResult` + tham chiếu artifact.
10. Bộ chạy job con tuần tự trong `python/runtime/jobs.py`: job con mới ở `pending` (hoặc `ready` nếu không có `depends_on`); chỉ chạy khi cha đang chờ trong `await_jobs`, mỗi lúc một job con trong một cây, theo thứ tự tạo và thứ tự phụ thuộc. Đặt sau một interface nhỏ để Step 074 thay bằng scheduler mà không sửa `delegate.py`.
11. `await_jobs(ids, timeout_s?)`: chỉ nhận id là job con trực tiếp của job gọi (khác → `invalid_arguments`); trả khi mọi job ở trạng thái cuối hoặc `blocked` (JobResult có `status: blocked`, contracts §6); thứ tự kết quả theo `ids`. Thời gian chờ tính vào ngân sách thời gian của cha.
12. Huỷ dây chuyền: cha `cancelled` hoặc `failed: budget_exhausted` → huỷ mọi hậu duệ chưa ở trạng thái cuối, từ trên xuống theo thứ tự tạo, bằng cơ chế huỷ của Step 038. Mở rộng `[ĐỀ XUẤT]`: cha kết thúc ở trạng thái cuối khác (kể cả `succeeded`) mà còn con dở → huỷ con với lý do `parent_terminated`, ghi id vào `open_issues` của JobResult cha.
13. Event `job_created` có payload `{parent, agent, depth, scope, gates, context_refs, budget, mode}`, `parent = null` ở job gốc. Đăng ký reducer cây job vào registry của Step 019 để replay dựng lại quan hệ cha–con. Mở rộng `resume` của Step 039 cho cây có job con: con đang `running` về `ready` từ lượt cuối; cha đang chờ trong `await_jobs` tiếp tục chờ; tool call có hiệu ứng chưa có kết quả của con được xử lý như Step 039 (đánh dấu `unknown`, không tự chạy lại); ngân sách đã cấp cho con được tái dựng theo Step 027.
14. Chế độ không giám sát: `ask` trong job con → `blocked: needs_human` như job gốc (security §4.3). Client dựng chuỗi cha–con từ các event `job_created`.
15. Cập nhật multi-agent §4.8 và agent-runtime §5 theo quyết định ở task 1 trong cùng thay đổi. Viết test theo mục 8.
16. Theo ADR-034, JobSpec có thể khai `output_schema`; kết quả job con được validate theo schema, sai thì kết quả lỗi `invalid_output`. Ghi interface `[ĐỀ XUẤT]` để agent bên ngoài (ví dụ Claude Code, Codex qua ACP) làm job con vào multi-agent.md; chưa hiện thực.

## 4. Technical Requirements

**Interface** (tên có thể điều chỉnh theo contracts v1, giữ đủ thao tác):

```python
# python/contracts — Protocol (Step 016)
class RuntimeHandle(Protocol):
    def spawn_child(self, job: JobSpec, agent: AgentSpec) -> str: ...            # trả job_id
    async def await_children(self, ids: Sequence[str],
                             timeout_s: float | None = None) -> list[JobResult]: ...  # [ĐỀ XUẤT]
    def budget_remaining(self) -> Budget: ...

# python/multi_agent/delegate.py
DELEGATE_SPEC: ToolSpec      # name "delegate"
AWAIT_JOBS_SPEC: ToolSpec    # name "await_jobs"
async def handle_delegate(args: Mapping[str, Any], ctx: ToolContext) -> ToolResult: ...
async def handle_await_jobs(args: Mapping[str, Any], ctx: ToolContext) -> ToolResult: ...
def effective_permissions(parent: Permissions, job: JobSpec, agent: AgentSpec) -> Permissions: ...
def check_child_envelope(parent: Permissions, child: Permissions) -> list[Violation]: ...
```

Ví dụ input của `delegate` (minh hoạ theo contracts §6):

```json
{"agent": "code.worker", "goal": "Thêm endpoint GET /orders/{id}",
 "acceptance": ["Trả 404 khi không tìm thấy đơn hàng"],
 "context_refs": [{"artifact": "art_0012"}, {"file": "src/Orders/OrdersController.cs"}],
 "scope": {"read": ["**"], "write": ["src/Orders/**", "tests/Orders/**"]},
 "gates": [{"type": "command", "run": "dotnet test tests/Orders", "expect_exit": 0}, {"type": "scope"}]}
```

**Hành vi:**
- `delegate` trả ngay sau khi job con được tạo, không chờ job con chạy.
- `spawn_child` là nơi duy nhất quyết định tạo job con; handler của tool không kiểm thay.
- Gate của job con do cha đặt; agent con không sửa được gate ([evaluation-engine](../../architecture/evaluation-engine.md) §9).
- Không có code riêng cho PM, manager hay worker: mọi hành vi trên áp như nhau cho mọi agent có `delegate_targets` (ADR-010).
- Tất định: id lấy từ `IdGenerator`, thời gian từ `Clock` được inject.

**Xử lý lỗi:**
- Thiếu trường hoặc sai kiểu: `invalid_arguments` với `field` là JSON pointer. Đích ngoài `delegate_targets`, quyền rộng hơn cha: `permission_denied`. Vượt `max_depth`, `max_children`, `max_active_jobs`: lỗi có cấu trúc theo mã của contracts v1, nêu giới hạn và giá trị hiện tại; nếu chưa có mã phù hợp thì đề xuất bổ sung (ví dụ `limit_exceeded` `[ĐỀ XUẤT]`). Ngân sách không đủ: `invalid_arguments` kèm `hint`.
- Mọi lỗi xảy ra trước `job_created`: không có job "nửa tạo", không giữ ngân sách. Lỗi là ToolResult cho model, không phải exception lan ra Core.

**Bảo mật:**
- Bất biến: quyền của job con không vượt job cha ([testing/strategy](../../testing/strategy.md) §6); không chứng minh được thì từ chối.
- Chế độ `plan` ở cha thì con cũng `plan`; `delegate` không mở được hành động mà Gate của cha sẽ cấm.
- Giới hạn độ sâu, số job con và số job của session chống bùng nổ chi phí (security §4.1).

**Giới hạn và hiệu năng:**
- `max_depth` (đề xuất 2), `max_children`, `max_active_jobs` cấu hình được; lớp options của request không ghi đè được (Step 018).
- `check_child_envelope` là hàm thuần, độ phức tạp O(số glob con × số glob cha).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 016 – Contracts as code và quy tắc phân lớp package](STEP_016_contracts_as_code.md): kiểu `JobSpec`, `JobResult`, `AgentSpec`, Protocol `RuntimeHandle`, tập loại event, test phân lớp (`multi_agent` nằm trên `core`, dưới `runtime`).
- [Step 027 – Budget manager và kế toán usage (P2-13)](STEP_027_budget_manager.md): cấp ngân sách cho job con, cộng dồn usage, dừng khi hết ngân sách.
- [Step 030 – Permission Gate v0 (P2-11)](STEP_030_permission_gate.md): thứ tự 6 bước (phạm vi trước luật `allow`), chế độ tự chủ, luật phiên, event `policy_denied`; Gate vẫn áp cho mọi tool call trong job con.
- [Step 037 – Agent Core v0 (P2-07)](STEP_037_agent_core_v0.md): vòng lặp dùng chung cho cha và con; tool điều khiển đi qua `ToolRegistry.dispatch`.
- [Step 038 – Agent Runtime v0: session, job và phê duyệt](STEP_038_agent_runtime_v0.md): state machine của job, `RuntimeHandle`, huỷ job, chế độ không giám sát, stream event.
- [Step 039 – Resume và phục hồi sau crash (P2-02 phần)](STEP_039_resume_recovery.md): `resume(session_id)` dựng lại cây job từ event log, xử lý tool call có hiệu ứng chưa có kết quả; Step này mở rộng cho job con và cha đang chờ `await_jobs`.
- [Step 093 – Delegate một cấp, chạy tuần tự](STEP_093_delegate_single_level.md): delegate một cấp; bản đầy đủ mở rộng từ đây.

**Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md).

**Quyết định cần có:** ADR-010 (Accepted, đóng OQ-03); ba điểm cần bổ sung của ADR-010 (chốt trong Step này, task 1); giá trị tạm cho `max_children`, `max_active_jobs` (OQ-12, Step 012).

**Công cụ / môi trường:** Không có yêu cầu riêng. Test dùng ScriptedProvider, không gọi model thật.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/multi_agent/delegate.py` | Dịch vụ job con cho control `jobs`: `effective_permissions`, `check_child_envelope` |
| Plugin | `python/plugins/tool_group/jobs/` (cập nhật) | Tool `delegate`, `await_jobs` |
| Schema | `python/multi_agent/schemas/delegate.json`, `await_jobs.json` | Input schema của hai tool |
| Module | `python/runtime/handle.py`, `python/runtime/jobs.py`, `python/runtime/resume.py` | `spawn_child`, chờ job con, bộ chạy tuần tự, huỷ dây chuyền, resume cây có job con |
| Cấu hình | `python/runtime/defaults/config.json` | `max_depth`, `max_children`, `max_active_jobs` |
| Test | `python/tests/unit/multi_agent/test_delegate.py`, `test_envelope.py` | Schema, đích, kế thừa quyền, ngân sách, giới hạn, truyền context |
| Test | `python/tests/unit/runtime/test_job_tree.py` | Huỷ dây chuyền, reducer cây job, replay |
| Test | `python/tests/e2e/test_delegate.py` | Kịch bản qua HTTP API với ScriptedProvider |
| Tài liệu | `docs/design/decisions.md`, `docs/architecture/multi-agent.md`, `docs/architecture/agent-runtime.md` | Quyết định về §4.8; Protocol nếu phải bổ sung |

## 7. Acceptance Criteria

- [ ] AC1. decisions.md có quyết định của chủ dự án cho ba điểm cần bổ sung của ADR-010; nhãn multi-agent §4.8 là THỐNG NHẤT; config mặc định có `max_depth`, `max_children`, `max_active_jobs` đúng quyết định.
- [ ] AC2. Thiếu lần lượt từng trường bắt buộc (`agent`, `goal`, `acceptance`, `context_refs`, `scope`, `gates`) → `invalid_arguments` với `field` đúng JSON pointer; không có `job_created` mới (6 test tham số hoá).
- [ ] AC3. Đích ngoài `delegate_targets` → `permission_denied`. Agent có `delegate_targets` rỗng: request gửi provider không chứa `delegate`/`await_jobs`, gọi qua `tool_call` bị từ chối.
- [ ] AC4. Bảng leo thang quyền ≥15 trường hợp (glob rộng hơn, `..`, đường dẫn tuyệt đối, ổ đĩa, UNC, khác hoa thường, glob không chứng minh được, `scope.read` rộng hơn, effects `network` khi cha cấm, `mode: auto` khi cha `ask`): mọi trường hợp rộng hơn bị từ chối kèm `policy_denied` và không có job con; trường hợp hẹp hơn hoặc bằng được chấp nhận; `mode: plan` khi cha `ask` được chấp nhận.
- [ ] AC5. Người dùng "duyệt cho cả phiên" mẫu ghi `src/**`; job con có `scope.write: ["src/a/**"]` ghi `src/b/x.cs` → `deny` ở bước phạm vi của Gate, không có `approval_requested`.
- [ ] AC6. Property test (seed cố định, 200 chuỗi yêu cầu ngẫu nhiên): tại mọi thời điểm tổng ngân sách đã cấp cho các con chưa kết thúc ≤ phần còn lại của cha; yêu cầu vượt → `invalid_arguments` với `hint` chứa phần còn lại.
- [ ] AC7. Với `max_depth = 2`: job ở độ sâu 2 gọi `delegate` → lỗi có cấu trúc; vượt `max_children` hoặc `max_active_jobs` → lỗi có cấu trúc; cả ba trường hợp không tạo job, không giữ ngân sách.
- [ ] AC8. Truyền context: request đầu tiên của job con (assertion của ScriptedProvider) không chứa message hay tool result nào từ lịch sử của cha; L3 khớp JobSpec; kết quả `await_jobs` chỉ có trường của JobResult và tham chiếu artifact.
- [ ] AC9. Huỷ cha có 3 hậu duệ ở độ sâu 1–2 → cả 3 `cancelled`, lý do có trong `job_state_changed`; tương tự khi cha `failed: budget_exhausted`. `spawn_child` từ job không ở `running` bị từ chối.
- [ ] AC10. `job_created` của job con có `parent` và `depth` đúng; của job gốc có `parent = null`; replay fixture event dựng lại cây job bằng cây mong đợi. Hai job con chạy tuần tự: `model_called` đầu tiên của con thứ hai có `seq` lớn hơn event trạng thái cuối của con thứ nhất.
- [ ] AC11. E2E qua HTTP API (ScriptedProvider): job gốc giao 2 việc, chờ, `finish` → `succeeded`; danh sách tool gửi provider không đổi giữa các lượt của từng agent. Kill process khi con thứ nhất đang chạy rồi `resume` → cây job được dựng lại, con thứ nhất về `ready`, cha vẫn chờ, phiên chạy tới trạng thái cuối.
- [ ] AC12. `python -m pytest python/tests/unit/multi_agent python/tests/unit/runtime python/tests/e2e -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/multi_agent` không import `python/runtime` hay `python/interfaces`).
- [ ] AC13. Job con có `output_schema` trả kết quả sai schema → `invalid_output`; multi-agent.md có interface cho agent bên ngoài (ADR-034).

## 8. Testing

- **Unit:** schema; `effective_permissions` và `check_child_envelope` bằng bảng tình huống và property test cho glob; thứ tự kiểm ở `spawn_child`; ba giới hạn; ngân sách; `await_jobs` với id lạ; huỷ dây chuyền; reducer cây job.
- **Integration / e2e:** `python/tests/e2e/test_delegate.py` qua HTTP API với ScriptedProvider (assertion về context của job con); kịch bản resume dùng process con thật bị kill (cùng cách với test resume của Step 039).
- **Lệnh:** `python -m pytest python/tests/unit/multi_agent python/tests/unit/runtime python/tests/e2e -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc event log của kịch bản e2e, xác nhận dựng được cây cha–con chỉ từ các event `job_created`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 16 và AC13 (output_schema cho job con, interface agent bên ngoài) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P6; Thêm phụ thuộc Step 093 |
