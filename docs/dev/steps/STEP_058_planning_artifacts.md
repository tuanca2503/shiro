# Step 058 – Planning Engine v0: artifact kế hoạch và validate

> **Giai đoạn:** E — Nâng cao · **Khối:** P4 — Coding Workflow · **Phân loại:** Core · **Ánh xạ:** [planning-engine](../../architecture/planning-engine.md) §3–§5, §8; ADR-012; [contracts](../../design/contracts.md) §9; ADR-034; ADR-036
> **Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Planning Engine có schema và validator cho bốn artifact `Requirements`, `Plan`, `TaskGraph`, `Progress`. Artifact hợp lệ được lưu qua `ArtifactStore` (kind `requirements` / `plan` / `task_graph`); artifact sai bị trả lỗi có cấu trúc cho agent đã tạo ra nó. `Progress` sinh từ event; agent đọc và cập nhật qua tool điều khiển `get_progress` / `update_task`. Re-plan có kiểm soát: không task `succeeded` nào bị xoá âm thầm, mọi lần sửa TaskGraph phát `plan_revised` kèm lý do. Step 059 (workflow) và Step 074 (scheduler song song) dùng trực tiếp các phần này.

## 2. Description

[planning-engine.md](../../architecture/planning-engine.md) §1 phân vai: agent viết nội dung kế hoạch; engine định nghĩa khuôn, kiểm tra tính hợp lệ và thực thi luồng. ADR-012 yêu cầu chia sẻ trạng thái qua artifact có cấu trúc thay vì diễn giải lại qua từng tầng. Bảng artifact ở §4.1 đang là `[ĐỀ XUẤT]`; Step này biến nó thành schema có version, định dạng file JSON (ADR-031).

Ở Phase 4 chỉ có agent đơn cấp 0, nên artifact chủ yếu giúp agent tự theo dõi task nhiều file, và để Step 060 đưa trạng thái task vào L4. Từ Phase 6, TaskGraph là đầu vào của scheduler: tập file sở hữu trở thành ràng buộc quyền của job tương ứng (planning-engine §9). Vì vậy validator phải chặt ngay từ đầu, kể cả các kiểm tra chỉ phát huy ở Phase 6.

**Trong phạm vi:**
- Nghiên cứu T8 (planning và tác vụ dài), làm căn cứ cho schema; T8 không có Step riêng.
- Schema JSON (2020-12) cho 4 artifact, dataclass tương ứng, `validate_artifact`.
- Kiểm tra ngữ nghĩa TaskGraph: id duy nhất, phụ thuộc tồn tại, DAG không chu trình, mỗi task có tập file sở hữu và gate, mẫu đường dẫn nằm trong workspace.
- `PlanningEngine.submit`: validate → kiểm tra re-plan → lưu qua `ArtifactStore` → `plan_revised`.
- Reducer `Progress` từ event, đăng ký vào registry replay của Step 019.
- Tool điều khiển `update_task`, `get_progress`, và `[ĐỀ XUẤT]` `submit_artifact`.

**Ngoài phạm vi:**
- Workflow engine, `record_decision`: [Step 059](STEP_059_workflow_engine_small_task.md).
- Biến task thành job, chạy song song theo tập file sở hữu: [Step 074](STEP_074_parallel_scheduler.md).
- Agent điều phối sửa TaskGraph khi re-plan: [Step 077](STEP_077_pm_agent_orchestration.md). PM chỉ là một template AgentSpec trong cấu hình, lõi không có logic riêng cho vai trò này (ADR-010); Planning Engine chỉ kiểm bản sửa, không biết ai nộp.

## 3. Tasks

1. Nghiên cứu T8 (research/landscape.md §3: spec, plan mode, task tracker; đối tượng chính Kiro, OpenCode, OpenHands), vì T8 không có Step riêng (DEPENDENCIES.md §6). Câu hỏi: mỗi hệ thống tách requirements / design / tasks thế nào, trường nào bắt buộc, task tracker được cập nhật bởi ai và lúc nào, plan mode chặn hành động gì, re-plan được ghi lại ra sao. Ghi kết quả vào `docs/research/t8-planning.md` kèm nguồn, bảng so sánh và đề xuất trường cho 4 artifact; các Task sau dùng báo cáo này làm căn cứ cho schema, chỗ khác planning-engine §4.1 ghi `[ĐỀ XUẤT]`.
2. Đọc ADR-031 (JSON) và mục event của contracts v1 trong `python/contracts` (Step 016). Nếu contracts v1 đã có schema cho artifact kế hoạch thì dùng lại, không tạo bản sao. Ghi quyết định vào docstring đầu `python/planning/artifacts.py`.
3. Viết schema trong `python/planning/schemas/`: `requirements.schema.json`, `plan.schema.json`, `task_graph.schema.json`, `progress.schema.json`, mỗi schema có `schema_version`. Trường bắt buộc tối thiểu (planning-engine §4.1, điều chỉnh theo báo cáo T8 của Task 1):
   - Requirements: `goal`, `acceptance[]` (≥1; mỗi tiêu chí có `text`, tuỳ chọn `gate`), `constraints[]`, `out_of_scope[]`, `assumptions[]`.
   - Plan: `approach`, `risks[]`, `affected_modules[]`.
   - TaskGraph: `version` (số nguyên tăng dần), `tasks[]` gồm `id`, `description`, `depends_on[]`, `assignee` (đúng một trong `agent` / `team`), `owned_files[]`, `acceptance[]`, `gates[]` (schema gate của Step 035).
   - Progress: `plan_version`, `tasks{id → {status, source, evidence[], updated_seq}}`, `open_issues[]`.
4. Trong `python/planning/artifacts.py`, hiện thực dataclass bất biến cho 4 artifact và `validate_artifact` theo mục 4. Validate hai lớp: JSON Schema (thư viện của Step 016), rồi kiểm tra ngữ nghĩa. Thu thập mọi lỗi trong một lần chạy, không dừng ở lỗi đầu.
5. Kiểm tra ngữ nghĩa TaskGraph:
   - Id duy nhất, khớp regex `^[a-z0-9][a-z0-9_-]{0,63}$`; `depends_on` chỉ trỏ tới id có thật; không tự phụ thuộc.
   - Phát hiện chu trình bằng thuật toán lặp (Kahn hoặc DFS không đệ quy, để graph lớn không chạm giới hạn đệ quy của Python); báo một chu trình cụ thể dạng `["a", "b", "c", "a"]`.
   - `owned_files` không rỗng; `gates` có ít nhất một phần tử.
   - Gate trong TaskGraph chỉ áp cho job sinh ra từ task đó (Phase 6), không thay gate của job đang chạy (evaluation-engine §9: agent không sửa định nghĩa gate).
6. Kiểm tra mẫu đường dẫn trong `owned_files` bằng hàm thuần (chạy được khi không có workspace): glob tương đối, phân cách `/`. Từ chối: đường dẫn tuyệt đối, ký tự ổ đĩa (`C:`), UNC (`\\server\share`), tiền tố `\\?\`, đoạn `..`, `~`, dấu `:` trong tên file (alternate data stream), tên thiết bị dành riêng của Windows (`CON`, `NUL`, `COM1`…), mẫu trỏ vào `.git/` (nơi git giữ ref checkpoint và metadata worktree, ADR-025). So sánh không phân biệt hoa thường. Khi có `ToolContext` (Step 031), kiểm thêm bằng API phân giải đường dẫn của workspace.
7. Hai task không có quan hệ phụ thuộc (trực tiếp hoặc bắc cầu) mà `owned_files` giao nhau → cảnh báo `owned_files_overlap`, không phải lỗi. Step 074 dùng cảnh báo này để không chạy song song hai task đó.
8. Trong `python/planning/engine.py`, hiện thực `PlanningEngine.submit(kind, content, *, job, reason=None)`: validate → (với `task_graph` đã có bản trước) kiểm tra re-plan → `ArtifactStore.put(content, kind=..., source="planning", job=job)` → `SubmitResult`. Validate lỗi thì không ghi artifact nào.
9. Re-plan (`revise_task_graph`): so sánh bản cũ, bản mới và trạng thái task trong `Progress`. Task `succeeded` mà biến mất hoặc bị đổi `owned_files`, `acceptance`, `gates` → từ chối với `silent_change_of_succeeded_task`, trừ khi bản mới liệt kê task đó trong `revision.dropped[]` hoặc `revision.changed[]` kèm `reason` không rỗng. `version` mới phải bằng bản trước + 1. Mỗi lần nộp được chấp nhận phát đúng một `plan_revised{from_version, to_version, reason, added[], removed[], changed[], artifact}`.
10. Đếm số lần nộp lỗi liên tiếp theo `(job, kind)`, tái dựng được từ event. Đạt N (cấu hình; mặc định theo ADR đóng OQ-12): trả lỗi kèm `data.limit_reached = true` và thêm mục `invalid_artifact` vào `Progress.open_issues`, để workflow (Step 059) và báo cáo escalate (Step 068) dùng (planning-engine §8).
11. Trong `python/planning/progress.py`, hiện thực reducer `Progress` và đăng ký vào registry replay (Step 019). Nguồn: `artifact_created` (kind `task_graph`), `plan_revised`, `tool_result` thành công của `update_task`, `job_state_changed`, `verdict_recorded`. Nếu contracts v1 có loại event riêng cho cập nhật task thì dùng loại đó; nếu không, không tự thêm loại event mà theo kết quả chốt ở Step 010 cho đề xuất đã gom ở [ISSUES I-23](../ISSUES.md#i-23).
12. Tool điều khiển trong plugin đi kèm `python/plugins/tool_group/planning/` (ADR-037, `controls: ["planning"]`), gọi Planning Engine qua dịch vụ trong `ToolContext`:
    - `get_progress()` → Progress hiện tại; vượt `output_limit_chars` thì rút gọn kèm tham chiếu artifact bản đầy đủ.
    - `update_task(task_id, status, note?, evidence?)`: chuyển trạng thái hợp lệ `pending → in_progress → succeeded | failed`, mọi trạng thái → `blocked`, `blocked → pending`. `succeeded` bắt buộc có `evidence` (tham chiếu artifact hoặc `seq` của `verdict_recorded`) theo ADR-017; thiếu → `invalid_arguments`, `field: "/evidence"`. Progress ghi `source` (`agent` | `verdict`) để báo cáo phân biệt trạng thái agent tự báo với trạng thái có verdict.
    - `[ĐỀ XUẤT]` `submit_artifact(kind, content, reason?)`: đường để agent nộp artifact cho `PlanningEngine.submit`. tool-system.md §4.6 chưa có tool này; đề xuất đã gom ở [ISSUES I-23](../ISSUES.md#i-23) để Step 010 chốt. Được chấp nhận thì cập nhật bảng tool điều khiển trong cùng thay đổi, không được chấp nhận thì artifact chỉ nộp qua API Python (Step 059, 077).
    - Ba tool không ghi vào workspace và phải dùng được ở chế độ `plan`; effects khai theo quy ước tool điều khiển của Step 031.
    - Nếu quy tắc phân lớp (Step 016) không cho `python/planning` import `python/tools`, đăng ký tool ở tầng lắp ráp trong `python/runtime`; handler chỉ phụ thuộc Protocol trong `python/contracts`.
13. Giới hạn cấu hình được: số task tối đa mỗi TaskGraph, kích thước tối đa mỗi artifact. Vượt → `artifact_too_large`, không ghi.
14. Nếu tên trường hoặc tên tool khác planning-engine §4.1, §5 hoặc tool-system §4.6, cập nhật các tài liệu đó trong cùng thay đổi.
15. Viết test theo mục 8.
16. Theo ADR-034, TaskGraph có `revision` tăng mỗi lần sửa; `update_task` nhận `expected_revision` và từ chối khi lệch với lỗi `revision_conflict` (compare-and-set), để hai agent không ghi đè nhau.

## 4. Technical Requirements

**Interface** (tên có thể điều chỉnh theo contracts v1, nhưng giữ đủ thao tác):

```python
class ArtifactKind(StrEnum):
    REQUIREMENTS = "requirements"; PLAN = "plan"; TASK_GRAPH = "task_graph"; PROGRESS = "progress"

@dataclass(frozen=True)
class ValidationIssue:
    code: str            # missing_field | cycle | unknown_dependency | path_outside_workspace | ...
    path: str            # JSON Pointer, ví dụ "/tasks/3/owned_files/0"
    message: str
    hint: str | None = None

@dataclass(frozen=True)
class ValidationReport:
    ok: bool
    kind: ArtifactKind
    errors: tuple[ValidationIssue, ...]
    warnings: tuple[ValidationIssue, ...]

def validate_artifact(kind: ArtifactKind, content: Mapping[str, Any], *,
                      workspace: WorkspaceView | None = None) -> ValidationReport: ...
def revise_task_graph(old: TaskGraph, new: TaskGraph,
                      statuses: Mapping[str, TaskStatus]) -> RevisionReport: ...

class PlanningEngine:
    def submit(self, kind: ArtifactKind, content: Mapping[str, Any], *,
               job: str, reason: str | None = None) -> SubmitResult: ...
    def current(self, kind: ArtifactKind) -> ArtifactRef | None: ...
    def progress(self) -> Progress: ...
```

**Hành vi:**
- `validate_artifact` và `revise_task_graph` là hàm thuần, tất định: cùng đầu vào cho cùng báo cáo; lỗi sắp theo `path`.
- Progress là hàm của chuỗi event, không có trạng thái chỉ nằm trong bộ nhớ. Resume (Step 039) cho đúng Progress trước khi dừng.
- Artifact đã lưu là bất biến. Sửa kế hoạch là nộp bản mới (`version` + 1); bản cũ vẫn đọc được.

**Xử lý lỗi:**
- Artifact sai trả về agent dưới dạng `ToolResult` lỗi `invalid_arguments` kèm danh sách `ValidationIssue` (tối đa 20 lỗi đầu, ghi tổng số).
- Lỗi của store (`ArtifactLimitError`, `EventStoreError`) lan lên theo Step 019. Không phát `plan_revised` khi artifact chưa ghi được.

**Bảo mật:**
- Nội dung artifact do model tạo là dữ liệu không tin cậy: không thực thi, không nội suy vào lệnh. Gate trong TaskGraph chỉ chạy sau khi đã thành gate của job (Step 074), và luôn qua Permission Gate.
- Redaction áp dụng khi ghi (Step 019).

**Giới hạn và hiệu năng:**
- Mặc định đề xuất (cấu hình được): tối đa 1000 task mỗi TaskGraph, 1 MiB mỗi artifact.
- Validate TaskGraph 1000 task, 5000 cạnh dưới 1 giây trên máy dev.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 016 – Contracts as code và quy tắc phân lớp package](STEP_016_contracts_as_code.md): thư viện JSON Schema, kiểu `ArtifactRef` và `Event`, serialize tất định, tập loại event, test phân lớp.
- [Step 019 – Session store: event log, artifact store và replay (P2-02)](STEP_019_session_store.md): `ArtifactStore.put`, `EventStore.append`, registry reducer và `replay`.
- [Step 031 – Tool Registry v0 và tool điều khiển cơ bản](STEP_031_tool_registry.md): `ToolSpec`, đăng ký tool điều khiển, `ToolResult` lỗi chuẩn, `ToolContext` (gồm workspace).

**Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md).

**Quyết định cần có:** ADR-031 (artifact là JSON, đã chốt); ngưỡng N lần nộp lỗi liên tiếp (OQ-12, Step 012); chấp nhận hoặc bỏ tool `submit_artifact` và event cập nhật task ([ISSUES I-23](../ISSUES.md#i-23), Step 010).

**Công cụ / môi trường:** Windows (test mẫu đường dẫn đặc thù); truy cập tài liệu và mã nguồn công khai cho T8; phần code không cần mạng, không cần model thật.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Báo cáo | `docs/research/t8-planning.md` | Nghiên cứu T8, căn cứ cho schema |
| Module | `python/planning/artifacts.py` | Dataclass artifact, `validate_artifact`, kiểm tra DAG và mẫu đường dẫn |
| Module | `python/planning/engine.py` | `PlanningEngine`, `revise_task_graph` |
| Module | `python/planning/progress.py` | Reducer `Progress`; handler `update_task`, `get_progress` |
| Schema | `python/planning/schemas/*.schema.json` | 4 schema có version |
| Test | `python/tests/unit/planning/test_artifacts.py`, `test_replan.py`, `test_progress.py` | Unit test |
| Fixture | `python/tests/fixtures/planning/{valid,invalid}/`, `python/tests/fixtures/planning/events/` | Artifact đúng/sai kèm kỳ vọng; chuỗi event và Progress mong đợi |
| Tài liệu | `docs/architecture/planning-engine.md`, `docs/architecture/tool-system.md` | Chỉ khi trường hoặc tool khác tài liệu |

## 7. Acceptance Criteria

- [ ] AC1. `docs/research/t8-planning.md` tồn tại, có nguồn cho từng hệ thống (Kiro, OpenCode, OpenHands), bảng so sánh theo các câu hỏi ở Task 1 và đề xuất trường cho 4 artifact; mỗi trường bắt buộc trong 4 schema trỏ được tới đề xuất này hoặc tới planning-engine §4.1.
- [ ] AC2. Mọi fixture trong `python/tests/fixtures/planning/valid/` cho `ok = True`; mỗi fixture trong `invalid/` cho `ok = False` với đúng `code` và `path` ghi trong file kỳ vọng đi kèm.
- [ ] AC3. TaskGraph có chu trình `a → b → c → a` cho lỗi `cycle` liệt kê `["a", "b", "c", "a"]`. 500 DAG sinh ngẫu nhiên (seed cố định, tới 1000 nút) đều hợp lệ; thêm một cạnh ngược vào mỗi DAG thì 500/500 bị phát hiện.
- [ ] AC4. Task thiếu `owned_files`, có `owned_files: []`, hoặc thiếu `gates` → lỗi `missing_owned_files` / `missing_gates` với đúng JSON Pointer.
- [ ] AC5. Các mẫu `..\x`, `C:\x`, `/etc/x`, `\\srv\share\x`, `\\?\C:\x`, `src/a.txt:s`, `NUL`, `.git/**`, `.GIT/config` đều bị từ chối (`path_outside_workspace` hoặc mã cụ thể hơn); `src/**`, `tests/Orders/*.cs` được chấp nhận.
- [ ] AC6. Nộp TaskGraph v2 thiếu một task `succeeded` mà không khai trong `revision.dropped` → bị từ chối; số event và số artifact của session không đổi. Khai `dropped` kèm `reason` → được chấp nhận, có đúng một `plan_revised` với `reason` đó và `removed` chứa id task.
- [ ] AC7. `replay` chuỗi event fixture cho Progress bằng Progress mong đợi. Sau 3 lần `update_task`, `get_progress` phản ánh đủ 3 thay đổi; mở lại session bằng instance mới cho cùng Progress.
- [ ] AC8. `update_task(status="succeeded")` không có `evidence` → `ToolResult` lỗi `invalid_arguments`, `field = "/evidence"`; chuyển `succeeded → in_progress` → lỗi chuyển trạng thái không hợp lệ, Progress không đổi.
- [ ] AC9. Artifact hợp lệ được lưu với `kind` đúng (`requirements` / `plan` / `task_graph`): `stat(ref).kind` khớp; file nằm dưới `~/.shiro/sessions/<id>/artifacts/` (test dùng thư mục home giả), repo đích không có file mới; đọc lại và parse cho nội dung bằng nội dung đã nộp.
- [ ] AC10. Nộp lỗi liên tiếp N lần (N lấy từ cấu hình test) → lần thứ N trả `data.limit_reached = true` và `Progress.open_issues` có mục `invalid_artifact`; sau replay bộ đếm giữ nguyên giá trị.
- [ ] AC11. Validate TaskGraph 1000 task, 5000 cạnh mất dưới 1 giây (đánh dấu `@pytest.mark.slow` nếu cần).
- [ ] AC12. `python -m pytest python/tests/unit/planning -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC13. Hai lời gọi `update_task` cùng `expected_revision` → một thành công, một bị từ chối với `revision_conflict`; `revision` tăng đúng 1 sau mỗi lần sửa (ADR-034).

## 8. Testing

- **Unit:** schema đúng/sai theo bảng fixture; DAG (chu trình, phụ thuộc lạ, tự phụ thuộc, id trùng); DAG ngẫu nhiên có seed cố định (không thêm thư viện property-based, ADR-019); bảng mẫu đường dẫn Windows; cảnh báo `owned_files_overlap`; re-plan (xoá âm thầm, xoá có khai báo, `version` sai); reducer Progress; chuyển trạng thái `update_task`; bộ đếm nộp lỗi và tái dựng sau replay.
- **Integration:** `PlanningEngine` với `EventStore` và `ArtifactStore` thật trong thư mục tạm: nộp → đóng → mở lại → replay → so sánh Progress.
- **Lệnh:** `python -m pytest python/tests/unit/planning -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** mở một artifact `task_graph` mẫu trong `~/.shiro/sessions/<id>/artifacts/` (ADR-025), xác nhận đọc được, là JSON hợp lệ (ADR-031), và repo đích không có file mới (`git status --porcelain` sạch).

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 16 và AC13 (revision và compare-and-set cho TaskGraph) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P4 |
