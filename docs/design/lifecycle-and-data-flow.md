# Execution Lifecycle & Data Flow

> Draft 0.1 · 2026-11-28 · Phản ánh các ADR ở trạng thái Proposed; sẽ cập nhật khi chúng được chốt.

## 1. Vòng đời session

1. Client gọi `start_session` qua HTTP API, chỉ định một repo → `session_started`.
2. Runtime nạp cấu hình, manifest plugin và `AGENTS.md`.
3. Mỗi yêu cầu tạo ra một job gốc. Session kết thúc khi người dùng thoát; trạng thái nằm lại trong event log.
4. `resume(session_id)` tái dựng trạng thái từ event log.

## 2. State machine của job

```mermaid
stateDiagram-v2
  [*] --> pending
  pending --> ready: phụ thuộc đã xong
  ready --> running: scheduler cấp slot
  running --> waiting_approval: Permission Gate = ask
  waiting_approval --> running: duyệt hoặc từ chối
  running --> succeeded: verdict pass hoặc không có gate
  running --> failed: lỗi, hết lượt, hết ngân sách
  running --> escalated: no_progress hoặc vượt vòng lặp
  running --> blocked: cần người khi chạy không giám sát
  pending --> blocked: phụ thuộc bị fail, chờ re-plan
  blocked --> ready: người phản hồi hoặc đã re-plan
  blocked --> cancelled
  pending --> cancelled
  ready --> cancelled
  running --> cancelled
  waiting_approval --> cancelled
  running --> ready: resume sau khi dừng hoặc crash (§7)
  waiting_approval --> ready: resume, approval cũ hết hiệu lực (§7)
  succeeded --> [*]
  failed --> [*]
  escalated --> [*]
  cancelled --> [*]
```

## 3. Việc nhỏ (cấp 0): "tạo cho tôi file abc.py"

```mermaid
sequenceDiagram
  actor U as Người dùng
  participant API as Client / HTTP API
  participant RT as Runtime
  participant A as Agent gốc (Core)
  participant CM as Context Manager
  participant P as Provider adapter
  participant G as Permission Gate
  participant T as Tool Registry
  participant X as Execution Engine
  participant EV as Evaluation
  U->>API: "tạo cho tôi file abc.py"
  API->>RT: submit(request)
  RT->>A: run(job gốc, agent_spec)
  A->>CM: build()
  CM-->>A: request (tool list cố định + context)
  A->>P: complete()
  P-->>A: tool_call operating_system.write (pinned)
  A->>T: dispatch(write, abc.py)
  T->>T: validate JSON Schema
  T->>G: check(write, abc.py)
  G-->>T: ask (chế độ ask)
  T->>RT: request_approval (qua ctx)
  RT->>API: event approval_requested
  U->>API: duyệt
  API->>RT: approve
  RT-->>T: approved
  T->>X: ghi file trong workspace_root
  X-->>T: ok
  T-->>A: ToolResult ok
  A->>P: complete()
  P-->>A: finish(summary)
  A->>EV: verify(gates)
  EV-->>A: unverified (không có gate) hoặc pass
  A-->>RT: JobResult
  RT-->>API: báo cáo + trạng thái kiểm chứng
```

## 4. Khám phá một tool không pinned

```mermaid
sequenceDiagram
  participant A as Agent
  participant T as Tool Registry
  participant G as Permission Gate
  participant L as Plugin (kích hoạt khi cần)
  A->>T: tool_groups()
  T-->>A: [operating_system, git, database, …]
  A->>T: tool_list("database")
  T-->>A: [{database.query, "Truy vấn chỉ đọc"}, …]
  A->>T: tool_describe("database.query")
  T-->>A: description + input_schema + effects
  A->>T: tool_call("database.query", args)
  T->>T: validate JSON Schema
  T->>G: check(effects, args)
  G-->>T: allow
  T->>L: kích hoạt lần đầu (import / khởi động MCP)
  T->>L: invoke
  L-->>T: kết quả
  T-->>A: ToolResult
```

Toàn bộ kết quả khám phá nằm trong lịch sử dưới dạng tool result; danh sách tool gửi tới provider không thay đổi.

## 5. Dự án lớn (cấp 2)

```mermaid
sequenceDiagram
  actor U as Người dùng
  participant PM
  participant WF as Workflow Engine
  participant AN as Team analysis
  participant CO as Code manager
  participant W as Workers (worktree)
  participant TE as Test manager
  U->>PM: yêu cầu (tuỳ chọn: chỉ định team)
  PM->>PM: đánh giá → cấp 2, large_project
  PM->>WF: start_workflow
  WF->>AN: job phân tích
  AN-->>WF: Requirements, Plan, TaskGraph
  WF->>CO: job hiện thực
  CO->>W: delegate song song (file sở hữu không giao nhau)
  W-->>CO: JobResult + bằng chứng
  CO->>CO: merge + integration gate
  CO-->>WF: change_set
  WF->>TE: job kiểm thử
  alt pass
    TE-->>WF: verdict pass
    WF-->>PM: done
    PM-->>U: báo cáo + bằng chứng
  else fail, còn vòng lặp
    TE-->>WF: verdict fail + lỗi
    WF->>CO: job sửa (kèm failure memory)
  else vượt giới hạn hoặc không tiến triển
    WF-->>PM: escalate
    PM-->>U: phần chưa xong + lý do + bằng chứng
  end
```

## 6. Dữ liệu nằm ở đâu

| Dữ liệu | Vị trí (ADR-025, ADR-029) | Ghi bởi | Đọc bởi |
|---|---|---|---|
| Event log | `~/.shiro/sessions/<id>/events` | Runtime | Runtime, HTTP API, eval |
| Artifact | `~/.shiro/sessions/<id>/artifacts/` | Agent (qua tool), Execution Engine | Agent, người dùng |
| Worktree | Thư mục do git quản lý, ngoài cây làm việc chính | Execution Engine | Worker |
| Cấu hình | `~/.shiro/config.json` và `~/.shiro/projects/<dự án>/` (JSON, ADR-031); không đọc từ repo đích (ADR-025) | Người dùng, giao diện qua HTTP API | Runtime |
| Plugin | Thư mục plugin được cấu hình | Người phát triển plugin | Plugin loader |
| Project instructions | `AGENTS.md` | Người dùng | Context Manager |
| Secrets | Biến môi trường; `~/.shiro/secrets.json` (ADR-032) | Người dùng, giao diện qua HTTP API | Provider adapter |

## 7. Resume

1. Đọc event log → dựng lại cây job.
2. Job đang `running` dở dang chuyển về `ready`.
3. Tool call có hiệu ứng nhưng chưa có kết quả được đánh dấu `unknown`. Agent được yêu cầu kiểm tra lại trạng thái trước khi làm tiếp.
4. Worktree còn tồn tại được gắn lại vào job tương ứng.