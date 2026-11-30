# Agent Core

> Draft 0.1 · 2026-11-28 · Liên quan: ADR-010, ADR-011, ADR-017

## 1. Purpose

Định nghĩa thế nào là một agent và vòng lặp thực thi của nó. Mọi vai trò (agent đơn, PM, quản lý team, worker) đều dùng chung vòng lặp này.

## 2. Scope

- **Trong:** AgentSpec, vòng lặp theo lượt, xử lý tool call, điều kiện dừng, phát event.
- **Ngoài:**
  - Chọn model → Model Provider.
  - Lắp context → Context Manager.
  - Thực thi tool → Tool System, Execution Engine.
  - Lưu trạng thái → Runtime.
  - Luồng nhiều stage → Planning Engine.

## 3. Responsibilities

1. Nhận `JobSpec` + `AgentSpec`, chạy cho tới khi tạo ra `JobResult`.
2. Mỗi lượt: yêu cầu Context Manager lắp request → gọi adapter → phân tích phản hồi.
3. Với mỗi tool call: gọi `ToolRegistry.dispatch` → đưa ToolResult vào lịch sử. Bên trong `dispatch`, Registry phân giải tool, validate tham số, gọi Permission Gate rồi mới thực thi. Core không gọi Permission Gate trực tiếp.
4. Kiểm tra điều kiện dừng sau mỗi lượt.
5. Khi agent gọi `finish`: chạy verification gate qua Evaluation Engine.
6. Phát event cho từng bước.

## 4. Architecture

### 4.1 AgentSpec `[THỐNG NHẤT · ADR-010]`

Agent là một **cấu hình**, không phải một lớp con trong code. Mỗi agent được định nghĩa bởi:

| Trường | Ý nghĩa |
|---|---|
| `id` | Mã agent, ví dụ `code.worker` |
| `role_prompt_ref` | Tham chiếu tới prompt vai trò |
| `model` | Selector (id cụ thể, hoặc tier/vai trò) |
| `tools.groups` / `tools.pinned` | Nhóm tool được phép dùng / tool nạp sẵn |
| `skills` | Các skill được phép nạp |
| `delegate_targets` | Các vai trò/team mà agent được giao việc tới. Để rỗng = agent không giao việc |
| `permissions` | Quyền theo effects, ví dụ `write: from_job` |
| `limits` | Số lượt tối đa, ngân sách, timeout |

Hệ quả:
- Quản lý team chỉ là một agent có `delegate_targets`.
- PM là một agent có `delegate_targets` trỏ tới các team.
- Lõi không có khái niệm "PM" cố định.

### 4.2 Vòng lặp

```mermaid
flowchart TD
  Start([Nhận JobSpec]) --> Build[Context Manager lắp request]
  Build --> Call[Gọi provider adapter]
  Call --> Parse{Có tool call?}
  Parse -->|có| Val["Tool Registry<br/>phân giải + validate"]
  Val -->|sai| Err[ToolResult: lỗi + hint]
  Val -->|hợp lệ| Perm["Permission Gate<br/>(Registry gọi)"]
  Perm -->|allow| Exec[Thực thi tool]
  Perm -->|ask| Ask[Runtime hỏi người]
  Ask -->|duyệt| Exec
  Ask -->|từ chối / hết hạn| Deny
  Perm -->|deny| Deny[ToolResult: denied]
  Exec --> Obs[Ghi ToolResult vào lịch sử]
  Deny --> Obs
  Err --> Obs
  Parse -->|finish| Gate{Job có gate?}
  Gate -->|có| Eval[Evaluation Engine]
  Gate -->|không| Done([JobResult])
  Eval -->|pass| Done
  Eval -->|fail| Fb[Đưa failure vào lịch sử]
  Obs --> Stop{Điều kiện dừng?}
  Fb --> Stop
  Stop -->|tiếp| Build
  Stop -->|dừng| End([JobResult failed / escalated])
```

### 4.3 Điều kiện dừng `[ĐỀ XUẤT]`

| Điều kiện | Kết quả |
|---|---|
| `finish` và gate pass, hoặc job không có gate | `succeeded` (kết quả không có gate được đánh dấu `unverified`) |
| Vượt `max_turns` | `failed: turn_limit` |
| Hết ngân sách token, chi phí hoặc thời gian | `failed: budget_exhausted` |
| Evaluation báo không tiến triển | `escalated: no_progress` |
| Người dùng hủy | `cancelled` |
| Cần người trong lúc chạy không giám sát | `blocked: needs_human` |
| Model trả output sai định dạng liên tiếp vượt ngưỡng | `failed: malformed_output` |
| Provider lỗi sau khi hết retry và không có model dự phòng | `failed: provider_error` (§8) |
| Vẫn tràn context sau khi nén | `failed: context_exhausted` (`context-and-memory.md` §8) |
| Lỗi hệ thống không phục hồi được | `failed: system_error` |

### 4.4 Tool call

- Chế độ gọi tool là `native` (function calling) hoặc `text` (phân tích từ văn bản theo định dạng quy ước), tuỳ theo hồ sơ model. `[ĐỀ XUẤT]`
- Khi model trả về nhiều tool call: tool chỉ đọc được chạy song song; tool có hiệu ứng ghi hoặc thực thi chạy tuần tự theo đúng thứ tự model đưa ra. `[ĐỀ XUẤT]`
- Tool điều khiển (`finish`, `ask_user`, `delegate`, các meta-tool khám phá…) là tool của plugin đi kèm, không nằm trong lõi (ADR-037); danh sách ở `tool-system.md` §4.6. Core nhận tín hiệu kết thúc qua trường `control` của `ToolResult`, không theo tên tool.

## 5. Interfaces

- **Vào:** `run(job: JobSpec, agent: AgentSpec, handle: RuntimeHandle) -> JobResult`
- **Dùng:**
  - `ContextManager.build`
  - `ProviderAdapter.complete`
  - `ToolRegistry.dispatch` (Registry gọi `PermissionGate.check` bên trong)
  - `EvaluationEngine.verify`
  - `handle.emit` / `handle.request_approval` / `handle.spawn_child`
- Schema chi tiết: `design/contracts.md`.

## 6. Dependencies

Context Manager, Model Registry/Adapter, Tool Registry (gián tiếp dùng Permission Gate), Evaluation Engine, Runtime handle.

**Không** phụ thuộc Planning Engine hay Team Registry.

## 7. Data Flow

JobSpec → (lặp) request → response → tool call → ToolResult → lịch sử → JobResult.

Lịch sử hội thoại của agent được tái dựng từ event log; Core không giữ trạng thái ngầm.

## 8. Failure Handling

| Tình huống | Xử lý |
|---|---|
| Tool không tồn tại hoặc tham số sai | ToolResult lỗi kèm `hint`; tăng bộ đếm lỗi liên tiếp |
| Lỗi provider | Adapter retry theo chính sách. Hết retry thì `failed: provider_error`, hoặc chuyển sang model dự phòng nếu có cấu hình |
| Tool timeout | ToolResult `timeout`; model tự quyết bước tiếp theo |
| Process crash | Resume từ lượt cuối cùng có trong event log |

## 9. Security Considerations

- Mọi tool call có hiệu ứng đều đi qua Permission Gate, kể cả tool điều khiển. `ToolRegistry.dispatch` là đường thực thi duy nhất, nên không có lối nào bỏ qua Gate.
- ToolResult được đóng khung là dữ liệu. Prompt vai trò nêu rõ không làm theo chỉ thị nằm trong dữ liệu.
- `delegate` không thể tạo job con có quyền rộng hơn job cha.

## 10. Implementation Considerations

- Ngoài lời gọi model, vòng lặp phải tất định để kiểm thử được bằng provider giả.
- Lịch sử lưu ở định dạng message trung lập; việc chuyển đổi sang định dạng của từng provider nằm trong adapter.
- Không đặt logic chọn team hay workflow trong Core.
- Trước mỗi lần gọi model, ghi header của request (provider, model, tham số, hash của tool definitions và system prompt) vào event log, để request dựng lại được từ log; lần gọi thất bại ghi thành event riêng kèm mã lỗi và usage, không vào lịch sử model nhìn thấy `[THỐNG NHẤT · ADR-034]`.
- Chạm `max_turns` thì có thêm một lượt không cho gọi tool (vẫn gửi tool definitions để giữ cache) để agent tóm tắt trạng thái vào `JobResult`; không áp khi hết token, chi phí hay thời gian. Mỗi lần retry lời gọi model ghi event `model_retry_scheduled` kèm `delivery` của lỗi `[THỐNG NHẤT · ADR-038]`.

## 11. Open Questions

OQ-12. (OQ-03 đã đóng bằng ADR-010.)