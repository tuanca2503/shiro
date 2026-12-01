# Interface & Contract

> Draft 0.1 · 2026-11-28 · Mọi schema ở đây là `[ĐỀ XUẤT]`. Ví dụ viết bằng YAML/JSON để minh hoạ; định dạng file chính thức là JSON (ADR-031), contracts v1 chuyển ví dụ sang JSON.
> Version hợp đồng: `shiro_api: "0.1"`. Trước 1.0, mọi thay đổi không tương thích làm tăng version minor.

## 1. Tool group manifest

```yaml
kind: tool-group
shiro_api: "0.1"
name: operating_system              # duy nhất, [a-z0-9_]
version: 0.1.0
summary: "Đọc, ghi, sửa, liệt kê file và thư mục trong workspace."   # ≤120 ký tự, dùng ở tầng 1
enabled_by_default: true
depends_on: []                      # "<kind>:<name>" (ADR-035)
controls: []                        # dịch vụ của lõi mà tool điều khiển cần, ví dụ [finish, ask_user] (ADR-037)
runtime:
  type: python                      # python | mcp
  entry: "shiro_tools_os:plugin"    # chỉ dùng với python; import khi cần
  # Khi dùng mcp:
  # command: "dotnet"
  # args: ["run", "--project", "tools/OracleTools"]
  # transport: stdio
  # env_allowlist: ["ORACLE_DSN"]
tools:
  - name: write
    summary: "Ghi nội dung vào file, tạo mới nếu chưa có."            # tầng 2
    description: "…mô tả đầy đủ, ràng buộc, ví dụ…"                  # tầng 3
    input_schema_ref: schemas/write.json                              # JSON Schema 2020-12
    effects: [write]                # read | write | exec | network | destructive
    pinned_candidate: true
    # alias: finish                 # tuỳ chọn: tên ngắn gửi model; tên chuẩn vẫn là group.tool (ADR-037)
    timeout_s: 30
    output_limit_chars: 20000
```

Quy tắc:
- Manifest nên liệt kê đầy đủ tool, để tầng 2 trả lời được mà không phải khởi động plugin.
- Với runtime `mcp`, nếu không liệt kê tool thì server sẽ được khởi động ở lần gọi `tool_list`. Effects của tool MCP không được khai báo thì mặc định là `[exec]`.

## 2. Meta-tool khám phá

| Tool | Input | Output |
|---|---|---|
| `tool_groups` | `{}` | `{"groups":[{"name","summary","tool_count","tools"?}]}` — có `tools` khi nhóm có ≤3 tool |
| `tool_list` | `{"group":"operating_system"}` | `{"group","tools":[{"name":"operating_system.write","summary":"…"}]}` |
| `tool_describe` | `{"tool":"operating_system.write"}` | `{"name","description","input_schema","effects","examples":[…]}` |
| `tool_search` | `{"query":"tạo file","limit":5}` | `{"results":[{"name","group","summary","score"}]}` |
| `tool_call` | `{"tool":"operating_system.write","arguments":{…}}` | `ToolResult` |

`summary` ứng với "mô tả ngắn gọn" ở tầng 2 trong thiết kế ban đầu; `description` là mô tả đầy đủ ở tầng 3.

## 3. ToolResult

```json
{
  "ok": false,
  "content": "Văn bản ngắn gọn cho model",
  "data": {},
  "artifacts": [{"id": "art_0042", "path": "~/.shiro/sessions/s1/artifacts/art_0042.log", "kind": "log", "bytes": 182334}],
  "truncated": true,
  "error": {"code": "invalid_arguments", "message": "…", "hint": "…", "field": "/path"}
}
```

Trường tuỳ chọn `control` là tín hiệu cho lõi, ví dụ `{"finish": {"summary": "…"}}`; chỉ có hiệu lực khi group được cấp control tương ứng trong manifest (ADR-037).

Các mã lỗi chuẩn: `unknown_tool`, `invalid_arguments`, `permission_denied`, `approval_timeout`, `tool_unavailable`, `timeout`, `execution_failed`, `interactive_prompt_detected`, `internal_error`.

## 4. AgentSpec

```yaml
id: code.worker
role_prompt_ref: prompts/worker.md
model: { tier: medium, role: coding }      # hoặc { id: "<registry-id>" }
tools:
  groups: [operating_system, search, shell, git, build_test]
  pinned: [operating_system.read, operating_system.write, operating_system.edit, search.grep, shell.run]
skills: [systematic-debugging]
delegate_targets: []                       # manager: [code.worker]; PM: [team:analysis, team:code, team:test]
depends_on: [tool-group:agent, tool-group:operating_system, tool-group:search, tool-group:shell, tool-group:git]   # ADR-037
permissions: { write: from_job, network: deny }
limits: { max_turns: 60, max_tokens: 400000, max_cost_usd: 2.0, timeout_s: 1800 }
```

Các con số trong ví dụ chỉ để minh hoạ; giá trị mặc định thật theo OQ-12.

## 5. Team manifest

```yaml
kind: team
shiro_api: "0.1"
name: code
version: 0.1.0
summary: "Hiện thực thay đổi theo TaskGraph; chia việc cho các worker chạy song song."
agents:
  - $ref: agents/manager.yaml      # AgentSpec, có delegate_targets: [code.worker]
  - $ref: agents/worker.yaml
roles:
  manager: code.manager
  workers: [{ agent: code.worker, max_instances: 4 }]
accepts: [requirements, plan, task_graph]
produces: [change_set, job_report]
write_access: true
default_budget: { max_tokens: 1000000, max_cost_usd: 5.0, timeout_s: 3600 }   # minh hoạ; giá trị thật theo OQ-12
skills_dir: skills/
```

## 6. JobSpec và JobResult

```yaml
# JobSpec
id: job_0007
parent: job_0003
agent: code.worker
goal: "Thêm endpoint GET /orders/{id}"
acceptance:
  - "Trả 404 khi không tìm thấy đơn hàng"
  - "dotnet test tests/Orders pass"
context_refs:
  - { artifact: "plan.md#orders-api" }
  - { file: "src/Orders/OrdersController.cs" }
scope:
  write: ["src/Orders/**", "tests/Orders/**"]
  read: ["**"]
gates:
  - { type: command, run: "dotnet test tests/Orders", expect_exit: 0 }
  - { type: scope }
depends_on: [job_0006]
budget: { max_tokens: 300000, max_cost_usd: 1.5, timeout_s: 1200 }
```

```yaml
# JobResult
job: job_0007
status: succeeded           # succeeded | failed | cancelled | escalated | blocked
reason: null                # turn_limit | budget_exhausted | no_progress | needs_human | …
summary: "Đã thêm endpoint và 3 test"
changes: { branch: "shiro/s1/job_0007", files: ["src/Orders/OrdersController.cs"], diff_ref: art_0051 }
verdict:
  result: pass              # pass | needs_attention | fail | unverified | inconclusive
  evidence:
    - { gate: command, run: "dotnet test tests/Orders", exit: 0, duration_s: 41, output_ref: art_0050 }
open_issues: []
usage: { input_tokens: 182000, output_tokens: 9100, cache_read_tokens: 150000, cost_usd: 0.84 }   # input_tokens đã gồm cache_read_tokens (model-provider.md §4.2)
```

## 7. Provider và hồ sơ trong Model Registry

Cấu hình là danh sách provider do người dùng khai báo (ADR-023). Mỗi mục:

```yaml
id: "<registry-id>"
base_url: "<URL API của provider>"   # API cloud, hoặc URL vLLM / model local
model: "<tên model của provider>"
api_key: "env:<TÊN_BIẾN>"            # mỗi provider một key, chỉ nhận tham chiếu env:NAME hoặc secret:NAME, không ghi giá trị (ADR-023, ADR-032)
adapter: openai_compatible           # tên một plugin provider đang bật: openai_compatible (mặc định), anthropic, gemini hoặc plugin khác (ADR-023, ADR-039)
tier: large                    # large | medium | small
roles: [planning, review, coding]
context_window: 0              # điền theo tài liệu của provider
max_output: 0
pricing: { input_per_mtok: 0, output_per_mtok: 0, cache_read_per_mtok: 0 }
capabilities:
  tool_calling: native         # native | text
  parallel_tool_calls: true
  strict_schema: true
  prompt_cache: explicit       # explicit | automatic | none
pinned_extra: []               # tool nạp thêm trực tiếp cho provider này (theo dõi của ADR-005) [ĐỀ XUẤT]
eval: { suite: null, success_rate: null, tool_call_error_rate: null, updated: null }
```

## 8. Workflow

| Trường | Kiểu | Ý nghĩa |
|---|---|---|
| `name` | string | Tên workflow |
| `stages[].id` | string | Mã stage |
| `stages[].team` | string | Team phụ trách stage |
| `stages[].agent` | string | Agent phụ trách khi stage không gắn team. Mỗi stage có đúng một trong hai trường `team` / `agent` |
| `stages[].on` | map trạng thái → stage | Chuyển stage theo kết quả; giá trị đặc biệt `done`, `escalate` |
| `loops[].between` | [stage, stage] | Cặp stage tạo thành vòng lặp |
| `loops[].max_iterations` | int | Số vòng tối đa |
| `loops[].stop_on_no_progress` | bool | Dừng khi không tiến triển |
| `on_limit` | `escalate` / `fail` | Hành động khi chạm giới hạn |

Ví dụ: `architecture/planning-engine.md` §4.3.

## 9. Event

```json
{"seq": 1042, "ts": "2026-11-28T09:54:12.345+07:00", "session": "s1", "job": "job_0007",
 "type": "tool_called", "schema": 1, "payload": {}}
```

| Nhóm | Các loại event |
|---|---|
| Session | `session_started`, `request_received`, `session_ended` |
| Job | `job_created`, `job_state_changed`, `budget_warning` |
| Model | `model_called` (kèm usage), `model_failed` |
| Tool | `tool_called`, `tool_result`, `plugin_loaded`, `plugin_failed` |
| Quyền | `approval_requested`, `approval_resolved`, `policy_denied` |
| Context | `context_compacted`, `artifact_created` |
| Kế hoạch | `plan_revised`, `workflow_stage_changed` |
| Kiểm chứng | `baseline_recorded`, `verdict_recorded`, `attempt_recorded` |

## 10. Skill

```markdown
---
name: systematic-debugging
description: "Quy trình tìm nguyên nhân gốc trước khi sửa: tái hiện, khoanh vùng, giả thuyết, kiểm chứng."
metadata:
  shiro-roles: [code.worker, test.worker]   # khoá có tiền tố riêng, theo khuyến nghị của spec
---
# Nội dung quy trình…
```

## 11. Permission request và decision

```json
{"tool": "shell.run", "effects": ["exec"], "args": {"command": "rm -rf build"}, "job": "job_0007", "mode": "ask"}
{"decision": "ask", "reason": "Lệnh khớp mẫu destructive: rm -rf", "scope": "workspace"}
```

## 12. Interface nội bộ của lõi

Phần mô tả thao tác nằm trong từng tài liệu thành phần (mục Interfaces):
- `AgentCore`
- `Runtime` / `RuntimeHandle`
- `ProviderAdapter` / `ModelRegistry`
- `ContextManager`
- `PlanningEngine`
- `ToolRegistry`
- `SkillRegistry`
- `ExecutionEngine`
- `EvaluationEngine`
- `PermissionGate`

Chữ ký cụ thể bằng Python sẽ được viết ở Phase 2.