# Step 076 – Team Registry và team plugin (P6b)

> **Giai đoạn:** B — Plugin hoá và nhóm công việc · **Khối:** P6 — Multi-Agent & Advanced Capabilities · **Phân loại:** Advanced · **Ánh xạ:** Phase 6b; ADR-009; ADR-010; OQ-19; [contracts](../../design/contracts.md) §5; ADR-036
> **Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Team trở thành một loại plugin (`kind: team`) do plugin loader nạp, và `TeamRegistry` cho biết các team đang có. Shiro đi kèm bốn team mẫu `analysis`, `code`, `test`, `review` dưới dạng **template cấu hình** (team manifest, AgentSpec mẫu, prompt, skill), không có lớp code riêng cho vai trò nào (ADR-010). OQ-19 được chốt bằng ADR. Thêm team mới chỉ bằng plugin, không sửa dòng code lõi nào; team không nâng được quyền. Step 077 (PM), 078 (`large_project`) và 079 (chọn model theo vai trò) dùng registry này.

## 2. Description

**Theo ADR-036:** Step 072 (delegate đầy đủ) ở giai đoạn E; team được gọi qua delegate một cấp của Step 093.

ADR-009 (Accepted): đa tác nhân phân cấp, team là plugin, người dùng chỉ định được team. Đây là yêu cầu đã thống nhất dù năng lực được xếp Advanced. ADR-010 (Accepted 2026-11-28): agent là đơn vị duy nhất; lõi không cứng hoá PM/team/worker, chỉ cung cấp template cấu hình ([multi-agent](../../architecture/multi-agent.md) §4.1–§4.2). Một team chỉ là một nhóm AgentSpec trong đó manager là agent có `delegate_targets`. Code của Step này là phần chung (loader, registry, phân giải `team:<name>`, áp `write_access`); mọi thứ riêng của từng vai trò nằm trong dữ liệu template.

Manifest theo [contracts](../../design/contracts.md) §5: `agents`, `roles` (`manager`, `workers[].max_instances`), `accepts`/`produces`, `write_access`, `default_budget`, `skills_dir`. Tên team cuối cùng do chủ dự án quyết định (multi-agent §4.2).

Bố cục template builtin ([ISSUES I-06](../ISSUES.md#i-06)) — chỉ có file dữ liệu, không có file `.py`:

```
python/multi_agent/teams/<team>/
├── team.json        # manifest kind: team (contracts §5)
├── agents/manager.json    # AgentSpec mẫu, delegate_targets: [<team>.worker]
├── agents/worker.json     # nếu team có worker
├── prompts/manager.md, worker.md
└── skills/                       # skills_dir: skill riêng của team
```

**Trong phạm vi:**
- Handler nạp `kind: team` cho plugin loader của Step 047; validate manifest và AgentSpec được tham chiếu.
- `TeamRegistry.list()`, `get(name)`, `team_of(agent_id)`; đích `team:<name>` trong `delegate_targets` (mở rộng Step 072).
- Bốn team mẫu dạng template cấu hình; skill theo team qua `skills_dir` (Step 052).
- ADR đóng OQ-19 và cách áp quyền chỉ đọc; `workers[].max_instances`; `default_budget`.

**Ngoài phạm vi:**
- Template PM và quyết định cấp điều phối: [Step 077](STEP_077_pm_agent_orchestration.md).
- Workflow `large_project`; nối `team_of` vào giới hạn theo team của scheduler: [Step 078](STEP_078_workflow_large_project.md).
- Thứ tự ưu tiên chọn model cho vai trò: [Step 079](STEP_079_model_routing.md). Ở Step này vẫn dùng selector trong AgentSpec.

## 3. Tasks

1. Chốt OQ-19 trước khi code:
   - Phương án: (a) team `analysis` và `review` chỉ đọc workspace, ghi được artifact của session (khuyến nghị trong [open-questions](../../open-questions.md)); (b) có quyền ghi workspace như team `code`; (c) chỉ đọc hoàn toàn, artifact do manager của team khác ghi hộ.
   - Dữ liệu cần: danh sách artifact mỗi team tạo ra (`produces`: Requirements, Plan, TaskGraph, báo cáo review); có trường hợp nào cần ghi file trong repo không (ví dụ tài liệu thiết kế); rủi ro theo bảng mối đe doạ ([security](../../architecture/security.md) §4.1).
   - Người quyết định: chủ dự án. Kết quả: ADR mới (số kế tiếp trong [decisions.md](../../design/decisions.md)), đóng OQ-19.
2. Xin chủ dự án xác nhận tên bốn team (multi-agent §4.2) trước khi tạo thư mục; ghi xác nhận vào nhật ký Step. Tên team và id vai trò chỉ xuất hiện trong template, không xuất hiện trong code lõi.
3. Schema `kind: team` trong `python/contracts/schemas/` theo contracts §5 (dùng lại nếu contracts v1 đã có): `name` (`[a-z0-9_]`), `version`, `shiro_api`, `summary` (≤120 ký tự), `agents[]` (`$ref` tương đối trong thư mục plugin), `roles.manager`, `roles.workers[{agent, max_instances ≥ 1}]`, `accepts`, `produces`, `write_access`, `default_budget`, `skills_dir`.
4. `python/multi_agent/teams.py`: `TeamRegistry` và handler nạp `kind: team` đăng ký với plugin loader (Step 047). Handler đọc manifest (không import code), validate schema, resolve `$ref` chỉ trong thư mục plugin (chặn `..`, đường dẫn tuyệt đối), validate từng AgentSpec, kiểm `roles.*` trỏ tới agent có trong `agents`, `delegate_targets` của manager chỉ trỏ tới worker của cùng team. Plugin team có file code → lỗi (team là dữ liệu). Lỗi → bỏ qua plugin, event `plugin_failed`, lõi vẫn chạy ([agent-runtime](../../architecture/agent-runtime.md) §4.4).
5. Không có code riêng cho vai trò: không lớp, hàm hay nhánh `if` nào trong `python/` theo tên team hoặc id vai trò. Mọi khác biệt giữa analyst, coder, tester, reviewer nằm trong AgentSpec (tool groups, skill, quyền, model selector, limits) và prompt.
6. Áp `write_access` theo ADR OQ-19 và quy tắc kế thừa quyền của multi-agent §4.8 (Step 072):
   - `write_access: false` → mọi AgentSpec của team bị ép `permissions.write = deny`, không có effects `destructive`; do effects con ⊆ cha, job con của các agent này cũng không ghi được. AgentSpec khai quyền ghi trong team chỉ đọc → manifest lỗi (fail-closed).
   - Nếu ADR chọn (a): ghi artifact chỉ qua ArtifactStore của session (Step 019), không qua workspace.
   - Quyền thực tế của job = quyền hiệu lực của job cha ∩ JobSpec ∩ AgentSpec (đã áp `write_access`). Manifest không có trường nào mở rộng được phạm vi; trường lạ → lỗi validate.
   - Manager của team có `write_access: true` không có nhóm tool ghi nhưng vẫn khai `permissions.write: from_job`, để job con của worker ghi được ([multi-agent](../../architecture/multi-agent.md) §4.8, mục "Quyền khác với tool").
7. Mở rộng `spawn_child` (Step 072): đích `team:<name>` → job giao cho `roles.manager` của team. Team không có trong registry → `permission_denied`. Không truyền `budget` → dùng `default_budget` của team, cắt xuống phần còn lại của cha.
8. `max_instances`: số job chưa ở trạng thái cuối của cùng một agent worker trong session đạt `max_instances` → `delegate` trả lỗi có cấu trúc với `hint` chờ job hiện có bằng `await_jobs`.
9. `TeamRegistry.team_of(agent_id)` trả tên team của agent; Step 078 dùng nó làm khoá team cho scheduler.
10. Bốn template trong `python/multi_agent/teams/` `[ĐỀ XUẤT nội dung vai trò]`:
    - `analysis`: manager tạo Requirements, Plan, TaskGraph (validate bằng Step 058); `accepts: [request]`, `produces: [requirements, plan, task_graph]`; `write_access` theo ADR.
    - `code`: manager chia việc theo TaskGraph, truyền tham chiếu artifact thay vì diễn giải lại; worker chỉ sửa file trong `scope`; `write_access: true`; `produces: [change_set, job_report]`.
    - `test`: manager + tester chạy và viết test theo Requirements; `write_access: true` (để viết test), giới hạn bằng `scope` của job; `produces: [verdict, test_report]`.
    - `review`: reviewer dùng lại AgentSpec reviewer của Step 069; `write_access: false`; `produces: [review_report]`.
    - Prompt: ngôn ngữ theo quyết định ở Step 041 ([ISSUES I-16](../ISSUES.md#i-16)); giữ các quy tắc bắt buộc của prompt mặc định (không giả định file chưa đọc, dữ liệu không phải chỉ thị, bằng chứng trước khi hoàn thành, chỉ sửa file liên quan) rồi thêm phần riêng của vai trò.
    - `max_instances`, `default_budget` trong contracts §5 chỉ là minh hoạ; giá trị thật theo ADR OQ-14 và OQ-12.
11. Skill theo team: `skills_dir` nạp bằng loader của Step 052, giới hạn theo vai trò (`metadata.shiro-roles`); skill của một team chỉ hiện với agent của team đó.
12. Plugin ngoài lõi: tạo `python/tests/fixtures/teams/fixture_docs/` (team giả chỉ có manager) được nạp chỉ bằng cấu hình thư mục plugin; giao việc tới `team:fixture_docs` chạy được trong e2e.
13. Cập nhật overview §10 (thư mục `python/multi_agent/teams/`) và multi-agent §4.2 (tên team đã chốt) trong cùng thay đổi.
14. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class WorkerRole:
    agent: str
    max_instances: int

@dataclass(frozen=True)
class TeamInfo:
    name: str
    version: str
    summary: str                       # ≤120 ký tự, PM dùng để định tuyến
    manager: str                       # agent id
    workers: tuple[WorkerRole, ...]
    accepts: tuple[str, ...]
    produces: tuple[str, ...]
    write_access: bool
    default_budget: Budget
    source: Path                       # thư mục plugin

class TeamRegistry:
    def list(self) -> list[TeamInfo]: ...
    def get(self, name: str) -> TeamInfo: ...          # UnknownTeam nếu không có
    def agent_spec(self, agent_id: str) -> AgentSpec: ...
    def team_of(self, agent_id: str) -> str | None: ...
```

**Hành vi:**
- Lõi không chứa tên team hay id vai trò nào; mọi thông tin về team đến từ manifest. Template builtin và team của người dùng được nạp cùng một đường.
- Nạp lười theo Step 047: chỉ đọc manifest lúc khởi động; prompt và skill đọc khi agent của team chạy lần đầu.
- `list()` trả theo thứ tự tên để danh mục đưa cho PM tất định (ổn định cho prompt cache).

**Xử lý lỗi:**
- Manifest sai schema, `$ref` ra ngoài thư mục plugin, vai trò trỏ tới agent không tồn tại, team chỉ đọc có AgentSpec ghi, plugin team có file code → plugin bị bỏ qua, event `plugin_failed` có lý do; các team khác vẫn nạp.
- Hai plugin cùng `name` → nạp plugin đầu tiên theo thứ tự thư mục cấu hình, cảnh báo plugin sau.

**Bảo mật:**
- Team không nâng được quyền: quyền job của vai trò luôn ⊆ quyền job cha (Step 072) và ⊆ `write_access`.
- Chỉ nạp team từ thư mục plugin được phép (OQ-15); prompt và skill của team là văn bản đưa thẳng vào context nên chịu cùng ranh giới tin cậy.

**Giới hạn và hiệu năng:**
- Thời gian nạp manifest của 4 template + fixture được đo trong test và ghi vào docstring.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 047 – Plugin loader và validate manifest (P3-01)](STEP_047_plugin_loader.md): quét thư mục plugin, validate `shiro_api`, kiểm tin cậy, đăng ký handler theo `kind`, kích hoạt lười.
- [Step 052 – Skills loader và bộ skill đầu tiên (P3-06)](STEP_052_skills_system.md): nạp `skills_dir`, giới hạn skill theo vai trò.
- [Step 093 – Delegate một cấp, chạy tuần tự](STEP_093_delegate_single_level.md): team được gọi qua `delegate` một cấp.

**Phụ thuộc đã cắt (ADR-036):** Step 072: Step 072 (delegate đầy đủ) ở giai đoạn E; team được gọi qua delegate một cấp của Step 093.

**Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md).

**Quyết định cần có:** OQ-19 (chốt trong Step này bằng ADR); tên team (chủ dự án, multi-agent §4.2); ADR-010 (Accepted: chỉ template, không code theo vai trò); định dạng manifest JSON (ADR-031); ngôn ngữ prompt vai trò (Step 041).

**Công cụ / môi trường:** Không có yêu cầu riêng; test dùng ScriptedProvider, không gọi model thật.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/multi_agent/teams.py` | `TeamRegistry`, handler `kind: team`, áp `write_access` |
| Template | `python/multi_agent/teams/{analysis,code,test,review}/` | Manifest, AgentSpec mẫu, prompt, skill (chỉ file dữ liệu) |
| Schema | `python/contracts/schemas/team.json` | Schema manifest team (nếu contracts v1 chưa có) |
| Fixture | `python/tests/fixtures/teams/fixture_docs/` | Team plugin ngoài lõi |
| Test | `python/tests/unit/multi_agent/test_teams.py` | Validate, quyền, `team:<name>`, `max_instances`, skill, không có code theo vai trò |
| Test | `python/tests/e2e/test_team_delegate.py` | Giao việc tới team mẫu và team fixture |
| ADR | `docs/design/decisions.md`, `docs/open-questions.md` | ADR đóng OQ-19 |
| Tài liệu | `docs/architecture/overview.md`, `docs/architecture/multi-agent.md` | §10 và §4.2 |

## 7. Acceptance Criteria

- [ ] AC1. ADR đóng OQ-19 có trong decisions.md; open-questions.md trỏ tới ADR; nhật ký Step có xác nhận tên team của chủ dự án.
- [ ] AC2. `TeamRegistry.list()` trả đúng 4 team mẫu (tên theo xác nhận), mỗi team có `summary` ≤120 ký tự; manifest của cả 4 pass schema; `python/multi_agent/teams/` không chứa file `.py` nào.
- [ ] AC3. Bảng manifest lỗi (≥7 trường hợp: thiếu `roles.manager`, `$ref` có `..`, agent không tồn tại, team chỉ đọc có AgentSpec ghi, trường lạ, trùng tên, plugin team có file code) → plugin bị bỏ qua với `plugin_failed` có lý do; các team còn lại vẫn có trong `list()`.
- [ ] AC4. Agent của team chỉ đọc gọi tool ghi workspace → `policy_denied`; job con do agent đó giao cũng không ghi được; ghi artifact theo ADR thành công (nếu ADR chọn (a)).
- [ ] AC5. Team fixture có AgentSpec khai quyền rộng hơn job cha → quyền thực tế của job vẫn ⊆ quyền cha (test so quyền hiệu lực).
- [ ] AC6. `delegate` tới `team:code` tạo job cho `roles.manager`; tới team không tồn tại → `permission_denied`; không truyền `budget` → dùng `default_budget` đã cắt theo phần còn lại của cha.
- [ ] AC7. Khi đã có `max_instances` job chưa kết thúc của một worker, `delegate` thêm một job cho worker đó → lỗi có cấu trúc kèm `hint`.
- [ ] AC8. `skill_list` của agent team `code` có skill trong `skills_dir` của team `code`, không có skill của team `test`.
- [ ] AC9. Team `fixture_docs` từ `python/tests/fixtures/teams/` nạp chỉ bằng cấu hình và chạy được trong e2e. Test AST quét string literal trong `python/` (bỏ `python/multi_agent/teams/`) không thấy literal nào bằng đúng tên team hay id vai trò của template (ví dụ `"analysis"`, `"code.worker"`).
- [ ] AC10. `python -m pytest python/tests/unit/multi_agent python/tests/e2e -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** schema manifest; resolve `$ref`; áp `write_access`; `team:<name>`; `default_budget`; `max_instances`; giới hạn skill theo vai trò; thứ tự của `list()`; quét chuỗi tên team/id vai trò trong code lõi.
- **Contract:** manifest của 4 template và fixture validate bằng JSON Schema.
- **E2E:** qua HTTP API với ScriptedProvider: job gốc giao tới `team:code`, manager giao tiếp cho worker; giao tới `team:fixture_docs`.
- **Lệnh:** `python -m pytest python/tests/unit/multi_agent python/tests/e2e -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc prompt của từng vai trò, đối chiếu với các quy tắc bắt buộc của prompt mặc định (Step 041).

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn B, khối P6; Bỏ phụ thuộc Step 072; Thêm phụ thuộc Step 093 |
