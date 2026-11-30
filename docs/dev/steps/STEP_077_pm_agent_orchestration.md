# Step 077 – PM agent và quyết định cấp điều phối (P6b)

> **Giai đoạn:** E — Nâng cao · **Khối:** P6 — Multi-Agent & Advanced Capabilities · **Phân loại:** Advanced · **Ánh xạ:** Phase 6b; ADR-009; ADR-011; [planning-engine](../../architecture/planning-engine.md) §4.2; ADR-036
> **Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Khi một request bật điều phối, người dùng chọn model cho PM trong danh sách provider đã cấu hình. PM — một template AgentSpec, không phải code riêng — đánh giá request, đề xuất cấp 0, 1 hoặc 2 kèm lý do, chọn team, và quyết định được ghi bằng `record_decision`. Người dùng ghi đè được cấp hoặc danh sách team. Cấp 0 và 1 chạy `small_task` do team `code` đảm nhận; cấp 2 chạy `large_project` (Step 078). Step 078 và 079 dùng PM này.

## 2. Description

[planning-engine](../../architecture/planning-engine.md) §4.2: định tuyến theo độ phức tạp và việc người dùng chỉ định team là THỐNG NHẤT; cơ chế ba cấp là ĐỀ XUẤT (ADR-011). [model-provider](../../architecture/model-provider.md) §4.5: model của PM do người dùng chọn — THỐNG NHẤT. ADR-010 (Accepted): lõi không cứng hoá PM; PM là template cấu hình — một AgentSpec có `delegate_targets` trỏ tới các team ([multi-agent](../../architecture/multi-agent.md) §4.2). Code của Step này là cơ chế chung (option request, `record_decision`, ghi đè, định tuyến theo cấp), dùng được với bất kỳ AgentSpec nào đóng vai trò gốc. Đa tác nhân là yêu cầu đã thống nhất (ADR-009) dù được xếp Advanced.

ADR-023 (Accepted, đóng OQ-01): cấu hình là danh sách provider (`base_url`, `model`, `api_key`); người dùng chọn provider và qua đó kiểm soát việc gửi code ra ngoài; Shiro luôn hiển thị provider đang dùng ([security](../../architecture/security.md) §4.7).

Mặc định vẫn là cấp thấp nhất đủ dùng (ADR-011; multi-agent §4.3). Cho tới khi Step 083 quyết định có bật đa tác nhân làm mặc định (multi-agent §10), PM chỉ chạy khi request yêu cầu điều phối qua `options` của `submit` `[ĐỀ XUẤT]`; request không yêu cầu thì chạy `small_task` như Phase 4. Từ Phase 6b, stage `implement` của `small_task` do team `code` đảm nhận (planning-engine §4.3).

**Trong phạm vi:**
- Template AgentSpec và prompt vai trò PM; cơ chế chọn agent gốc khi bật điều phối.
- Option chọn model PM (mở khoá trong allowlist khoá request của Step 018), kiểm với `session.allowed_providers`.
- Đề xuất cấp + lý do + team qua `record_decision`; ghi đè của người dùng; định tuyến theo cấp.
- Giới hạn `delegate_targets` theo team người dùng chỉ định.

**Ngoài phạm vi:**
- Nội dung workflow `large_project`: [Step 078](STEP_078_workflow_large_project.md).
- Thứ tự ưu tiên chọn model cho các vai trò khác: [Step 079](STEP_079_model_routing.md).
- Bật đa tác nhân làm mặc định: quyết định ở [Step 083](STEP_083_phase6_exit_m6.md).

## 3. Tasks

1. Đọc `python/planning/decision.py` và schema `OrchestrationDecision` của Step 059; allowlist khoá request của Step 018; đặc tả `options` của `submit` trong `docs/design/http-api.md`; `ModelRegistry.active()` và cách registry dựng từ danh sách provider (Step 026).
2. Option request `[ĐỀ XUẤT tên khoá]`: `orchestration.mode` (`off` | `auto` | `0` | `1` | `2`), `orchestration.teams` (danh sách tên team), `orchestration.pm_model` (id của một provider thuộc `session.allowed_providers`). Thêm đúng ba khoá này vào allowlist; các khoá nhạy cảm khác (`providers`, chế độ tự chủ, allowlist plugin) vẫn bị chặn, `session.allowed_providers` chỉ thu hẹp được (Step 079), và test của Step 018 vẫn pass. Cập nhật `docs/design/http-api.md`.
3. Phân giải model PM (`resolve_pm_model`) chỉ từ lựa chọn của người dùng: `orchestration.pm_model` trong request, hoặc khoá tương ứng trong cấu hình người dùng ở `~/.shiro/` (kể cả thiết lập theo dự án ở phía agent). Shiro không đọc cấu hình từ repo đích (ADR-025), nên repo không chọn được model PM, tức không chọn được nơi gửi code. Không có → từ chối request trước khi tạo job, lỗi rõ ràng (`pm_model_required` `[ĐỀ XUẤT]`). Id không thuộc `session.allowed_providers` ([ISSUES I-23](../ISSUES.md#i-23)) → từ chối và nêu các id hợp lệ (không kèm `api_key`). Không bao giờ tự chọn hay thay model cho PM.
4. Hiển thị provider (ADR-023): provider và model của PM có trong payload `job_created` của job PM, trong `status()` của Runtime và trong event đầu tiên của request; dùng `ModelRegistry.active()`.
5. Template PM `python/runtime/defaults/agents/pm.json` và prompt `python/runtime/defaults/prompts/pm.md` (dữ liệu, không có code riêng):
   - `delegate_targets: ["team:*"]` `[ĐỀ XUẤT]`: ký hiệu chung (agent nào cũng dùng được) nghĩa là mọi team trong TeamRegistry, giao với `orchestration.teams` nếu có. `spawn_child`/Runtime phân giải ký hiệu này lúc tạo job; kết quả cố định trong suốt job (ADR-005).
   - `permissions.write: from_job` để giao được việc ghi, vì quyền của job con là phần giao với quyền của cha ([multi-agent](../../architecture/multi-agent.md) §4.8, mục "Quyền khác với tool"); `tools.groups` không có nhóm ghi nên PM không tự sửa file.
   - L2 của PM có danh mục team (`name`, `summary`, `accepts`, `produces`) theo thứ tự của `TeamRegistry.list()`.
   - Prompt (ngôn ngữ theo Step 041): chọn cấp thấp nhất đủ dùng; lý do phải kiểm chứng được (số module bị ảnh hưởng, có phần song song hoá được không, có cần phân tích hoặc kiểm thử riêng không); chỉ dùng team có trong danh mục; không đánh giá model bằng hiểu biết riêng (ADR-008).
6. Agent gốc khi bật điều phối lấy từ khoá cấu hình `orchestration.root_agent` (mặc định là id của template PM) `[ĐỀ XUẤT]`; không có chuỗi id của PM nào trong code lõi.
7. Ghi đề xuất: agent gốc gọi `record_decision` qua tool điều khiển. Nếu Step 059 chưa có tool cho agent, thêm tool điều khiển `record_decision` `[ĐỀ XUẤT]` với input `{level, reasons[], teams[], workflow}`. Validate: `level ∈ {0, 1, 2}`; `reasons` khác rỗng; `teams` ⊆ team được phép; `workflow` đã đăng ký. Sai → ToolResult lỗi để agent sửa; sai quá N lần (cấu hình) → job `escalated` (planning-engine §8).
8. Ghi đè: request có `orchestration.mode ∈ {0, 1, 2}` hoặc `orchestration.teams` → quyết định cuối lấy giá trị người dùng; bản ghi giữ cả đề xuất của PM (nếu có) lẫn giá trị ghi đè, `source: user`. `mode = 0` do người dùng ép → không gọi PM, chạy `small_task` ngay `[ĐỀ XUẤT]`.
9. Định tuyến sau quyết định (Planning Engine/Runtime, code chung):
   - Cấp 0 → `small_task`; job của stage `implement` được tạo với `delegate` tắt (trường JobSpec `allow_delegate: false` `[ĐỀ XUẤT]`, cơ chế chung cho mọi job).
   - Cấp 1 → `small_task`; manager team `code` được giao việc cho worker.
   - Cấp 2 → `start_workflow("large_project")`. Workflow chưa đăng ký (trước Step 078) → job `failed` với lý do `workflow_unavailable`, báo rõ cho người dùng.
10. Đổi stage `implement` của `small_task` từ `agent: default` sang `team: code` khi team `code` có trong registry; nếu team `code` không được nạp, giữ `agent: default` (cấp 0 như Phase 4) và ghi cảnh báo.
11. Event: quyết định ghi qua `record_decision` (Step 059) và `workflow_stage_changed`. Chế độ không giám sát: PM cần hỏi người → `blocked: needs_human` như mọi job.
12. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class OrchestrationDecision:              # mở rộng kiểu của Step 059 nếu thiếu trường
    level: Literal[0, 1, 2]
    reasons: tuple[str, ...]
    teams: tuple[str, ...]
    workflow: str                          # "small_task" | "large_project" | workflow plugin
    source: Literal["pm", "user", "runtime"]
    proposed: "OrchestrationDecision | None" = None   # đề xuất của PM khi bị ghi đè

def resolve_pm_model(options: RequestOptions, config: Config,
                     registry: ModelRegistry) -> ModelProfile: ...   # chỉ từ lựa chọn của người dùng
def resolve_delegate_targets(spec: AgentSpec, teams: TeamRegistry,
                             allowed: Sequence[str] | None) -> tuple[str, ...]: ...  # mở "team:*"
```

**Hành vi:**
- Một request có đúng một quyết định cấp điều phối cuối cùng, ghi trước khi stage đầu tiên bắt đầu.
- PM không tự hiện thực; PM chỉ đánh giá, quyết định, giao việc cho team và tổng hợp kết quả.
- Danh mục team và `delegate_targets` cố định trong job; team mới cài giữa phiên chỉ có hiệu lực ở request sau.

**Xử lý lỗi:**
- Thiếu model PM hoặc id ngoài danh sách provider → request bị từ chối với mã lỗi HTTP 4xx theo đặc tả của Step 003; không có `job_created`.
- `record_decision` sai → ToolResult lỗi có `field`; quá N lần → `escalated`.

**Bảo mật:**
- Ba khoá request mới không ghi đè được danh sách provider, chế độ tự chủ hay allowlist plugin; `orchestration.teams` chỉ thu hẹp danh sách team, không thêm team ngoài registry.
- Không có `api_key` trong thông báo lỗi, event hay `status()`; chỉ id, `model` và `base_url` của provider.

**Giới hạn và hiệu năng:**
- Ngân sách của job PM theo `limits` của template PM (giá trị mặc định theo OQ-12); PM giao việc cho team bằng phần còn lại theo Step 072.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 026 – Model Registry v0 (P2-06)](STEP_026_model_registry.md): registry dựng từ danh sách provider người dùng cấu hình (ADR-023), kiểm id model PM, factory adapter, `active()` cho biết provider đang dùng.
- [Step 059 – Workflow engine và workflow small_task](STEP_059_workflow_engine_small_task.md): `record_decision`, `OrchestrationDecision`, `start_workflow`, workflow `small_task`.
- [Step 076 – Team Registry và team plugin (P6b)](STEP_076_team_registry_plugins.md): danh mục team, đích `team:<name>`, template team `code` cho `small_task`.

**Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md).

**Quyết định cần có:** ADR-023 (Accepted: danh sách provider, người dùng chọn provider); ADR-025 (Accepted: cấu hình chỉ ở `~/.shiro/`, không đọc từ repo); ADR-010 (Accepted: PM là template); ADR-011 có trạng thái cuối (hoặc chủ dự án chấp nhận dùng trạng thái Proposed, ghi vào nhật ký); ngôn ngữ prompt (Step 041).

**Công cụ / môi trường:** Không có yêu cầu riêng; test dùng ScriptedProvider; smoke với model thật đánh dấu `@pytest.mark.live`.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Template | `python/runtime/defaults/agents/pm.json` | AgentSpec mẫu của PM |
| Prompt | `python/runtime/defaults/prompts/pm.md` | Prompt vai trò PM |
| Module | `python/planning/decision.py`, `python/runtime/` | Ghi đè, định tuyến theo cấp, `resolve_pm_model`, `team:*`, allowlist khoá request |
| Workflow | `python/planning/workflows/small_task.json` | Stage `implement` → `team: code` |
| Test | `python/tests/unit/planning/test_orchestration_decision.py`, `python/tests/unit/runtime/test_pm_model.py` | Validate quyết định, ghi đè, phân giải model PM, `team:*` |
| Test | `python/tests/e2e/test_pm_levels.py` | Cấp 0, cấp 1, ghi đè, hiển thị provider qua HTTP API |
| Tài liệu | `docs/design/http-api.md` | Ba khoá `orchestration.*` |

## 7. Acceptance Criteria

- [ ] AC1. Request có `orchestration.mode: auto` mà không có model PM (cả request lẫn cấu hình) → HTTP 4xx với mã lỗi rõ ràng; không có `job_created`.
- [ ] AC2. `orchestration.pm_model` không thuộc `session.allowed_providers` → bị từ chối, thông báo liệt kê id hợp lệ và không chứa `api_key`; không có model thay thế nào được dùng. Repo fixture chứa file cấu hình đặt model PM (ví dụ `<repo>/.shiro/config.json`) → file bị bỏ qua, request vẫn báo `pm_model_required` (ADR-025).
- [ ] AC3. Ba khoá `orchestration.*` được chấp nhận từ request; test khoá nhạy cảm của Step 018 vẫn pass.
- [ ] AC4. Provider và model của PM xuất hiện trong `job_created` của job PM, trong `status()` và trong event đầu tiên của request (test e2e đọc cả ba).
- [ ] AC5. ScriptedProvider cho PM đề xuất cấp 0 với request "tạo file hello_world.py" → bản ghi quyết định có `level: 0`, `reasons` khác rỗng, `source: pm`; job chạy `small_task`; request gửi provider của manager team `code` không có `delegate`.
- [ ] AC6. PM đề xuất cấp 1 → manager team `code` giao ≥1 job cho worker. PM đề xuất cấp 2 khi chưa có workflow `large_project` → job `failed: workflow_unavailable` (test riêng).
- [ ] AC7. Request `orchestration.mode: 0` → không có `model_called` của PM. Request `orchestration.teams: [code]` → `delegate_targets` đã phân giải của PM chỉ có `team:code`; PM giao tới `team:test` → `permission_denied`. Bản ghi quyết định có `proposed` (khi PM đã đề xuất) và `source: user`.
- [ ] AC8. `record_decision` sai (cấp 3, `reasons` rỗng, team không tồn tại) → ToolResult lỗi có `field`; sai quá N lần → job `escalated`.
- [ ] AC9. Request không có `orchestration` → chạy `small_task` như Phase 4, không có `model_called` của PM. Test AST: không có string literal nào trong `python/` (bỏ `python/runtime/defaults/`) bằng id của template PM.
- [ ] AC10. `python -m pytest python/tests/unit/planning python/tests/unit/runtime python/tests/e2e -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** `resolve_pm_model` (bảng: có/không request, có/không cấu hình, id ngoài danh sách); `resolve_delegate_targets` với `team:*` và `orchestration.teams`; validate `OrchestrationDecision`; áp ghi đè; `allow_delegate: false`.
- **E2E:** qua HTTP API với ScriptedProvider cho PM và team `code`: cấp 0, cấp 1, ghi đè `mode` và `teams`, thiếu model PM, hiển thị provider.
- **Live (tuỳ chọn):** `@pytest.mark.live` — PM với model thật trên 3 request mẫu (nhỏ, vừa, lớn), ghi cấp đề xuất và lý do; không chặn CI.
- **Lệnh:** `python -m pytest python/tests/unit/planning python/tests/unit/runtime python/tests/e2e -q`; `ruff check .`; `ruff format --check .`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P6 |
