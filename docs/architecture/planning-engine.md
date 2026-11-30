# Planning & Workflow Engine

> Draft 0.1 · 2026-11-28 · Liên quan: ADR-009, ADR-011, ADR-014

## 1. Purpose

Cung cấp cấu trúc cho việc lập kế hoạch và tiến trình: tiêu chí hoàn thành, task DAG, workflow nhiều stage, theo dõi tiến độ.

Nội dung kế hoạch do agent tạo ra. Engine định nghĩa khuôn, kiểm tra tính hợp lệ và thực thi luồng.

## 2. Scope

- **Trong:** schema artifact kế hoạch, quyết định cấp điều phối, workflow engine, re-planning, tiến độ.
- **Ngoài:** suy luận nội dung kế hoạch (do agent làm), thực thi task.

## 3. Responsibilities

1. Định nghĩa schema cho `Requirements`, `Plan`, `TaskGraph`, `Progress`.
2. Validate artifact do agent tạo: đủ trường, DAG không có chu trình, phạm vi file hợp lệ.
3. Ghi nhận quyết định cấp điều phối.
4. Thực thi workflow: chuyển stage theo kết quả, đếm số vòng lặp, quyết định dừng hoặc escalate.
5. Theo dõi tiến độ từ event.

## 4. Architecture

### 4.1 Artifact `[ĐỀ XUẤT]`

| Artifact | Nội dung chính | Ai tạo |
|---|---|---|
| Requirements | Mục tiêu, tiêu chí hoàn thành kiểm chứng được, ràng buộc, ngoài phạm vi, giả định | PM hoặc team phân tích |
| Plan | Cách tiếp cận, rủi ro, các module bị ảnh hưởng | Team phân tích |
| TaskGraph | Danh sách task: id, mô tả, phụ thuộc, team/vai trò, tập file sở hữu, tiêu chí, gate | PM hoặc quản lý team |
| Progress | Trạng thái, bằng chứng, vấn đề còn mở | Engine (sinh từ event) |

### 4.2 Cấp điều phối

- Định tuyến theo độ phức tạp, và người dùng chỉ định team: `[THỐNG NHẤT]`.
- Cơ chế ba cấp: `[ĐỀ XUẤT · ADR-011]`.

| Cấp | Mô tả | Ví dụ |
|---|---|---|
| 0 | Một agent làm toàn bộ | Tạo `hello_world.py` |
| 1 | Một agent + các worker | Thay đổi vừa, chia được thành phần độc lập |
| 2 | Đầy đủ các team, chạy theo workflow | Dự án lớn, cần phân tích và kiểm thử riêng |

PM đề xuất cấp kèm lý do. Người dùng có thể ghi đè cấp hoặc danh sách team.

### 4.3 Workflow khai báo `[ĐỀ XUẤT · ADR-014]`

Luồng cho dự án lớn mà chủ dự án đã mô tả (hành vi: `[THỐNG NHẤT]`; định dạng: `[ĐỀ XUẤT]`):

```yaml
kind: workflow
name: large_project
stages:
  - id: analyze
    team: analysis
    on: { succeeded: implement, failed: escalate }
  - id: implement
    team: code
    on: { succeeded: verify, failed: escalate }
  - id: verify
    team: test
    on: { succeeded: done, failed: implement }
loops:
  - between: [implement, verify]
    max_iterations: 3
    stop_on_no_progress: true
on_limit: escalate
```

Workflow `small_task` chỉ có một stage `implement`:
- Trước Phase 6b (chưa có team plugin): stage này do một agent đơn chạy ở cấp 0 (`stages[].agent`).
- Từ Phase 6b: stage này do team code đảm nhận, đúng yêu cầu đã thống nhất "dự án nhỏ chỉ dùng team code". Quản lý team tự làm (cấp 0) hoặc chia cho worker (cấp 1).

```yaml
kind: workflow
name: small_task
stages:
  - id: implement
    agent: default            # agent mặc định của lõi; từ Phase 6b đổi thành `team: code`
    on: { succeeded: done, failed: escalate }
```

### 4.4 Re-planning `[ĐỀ XUẤT]`

- Kích hoạt khi:
  - Một task fail vượt ngưỡng.
  - Có thông tin mới làm sai các giả định ban đầu.
  - Người dùng thay đổi yêu cầu.
- PM sửa TaskGraph. Engine không cho phép xoá âm thầm các task đã `succeeded`, và phát event `plan_revised` kèm lý do.

## 5. Interfaces

- `validate_artifact(kind, content) -> ValidationReport`
- `record_decision(OrchestrationDecision)`
- `start_workflow(name, inputs) -> WorkflowRun`
- `on_stage_finished(run, stage, result) -> NextAction` — một trong `start_stage`, `retry_stage`, `done`, `escalate`
- Tool điều khiển cho agent (plugin đi kèm `tool-group:planning`, ADR-037): `update_task`, `get_progress`

## 6. Dependencies

Runtime (scheduler, event log), Multi-Agent, Evaluation Engine.

## 7. Data Flow

Yêu cầu → PM → quyết định cấp → workflow → stage → job của team → JobResult → stage tiếp theo → `done` hoặc `escalate` (`design/lifecycle-and-data-flow.md` §5).

## 8. Failure Handling

| Tình huống | Xử lý |
|---|---|
| Artifact không hợp lệ | Trả lỗi cho agent tạo ra nó; sau N lần vẫn lỗi thì escalate |
| Vượt `max_iterations` hoặc không tiến triển | Escalate kèm tóm tắt và bằng chứng |
| Task phụ thuộc vào một task đã fail | Đánh dấu `blocked`; yêu cầu PM re-plan |

## 9. Security Considerations

- Phạm vi file trong TaskGraph trở thành ràng buộc quyền của job tương ứng.
- Plugin workflow không thể nâng quyền của team.

## 10. Implementation Considerations

- Bắt đầu với hai workflow cố định (`small_task`, `large_project`) trước khi mở cho plugin.
- Mỗi tiêu chí hoàn thành nên được chuyển thành một gate thực thi được, nếu có thể.
- TaskGraph có `revision` tăng mỗi lần sửa; cập nhật nhận `expected_revision` và bị từ chối khi lệch (compare-and-set), để hai agent không ghi đè nhau `[THỐNG NHẤT · ADR-034]`.

## 11. Open Questions

(OQ-09 đã đóng bằng ADR-031: artifact có cấu trúc dùng JSON; ví dụ YAML ở trên chỉ để minh hoạ.) (OQ-03 đã đóng bằng ADR-010.)