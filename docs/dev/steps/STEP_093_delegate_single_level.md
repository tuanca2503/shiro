# Step 093 – Delegate một cấp, chạy tuần tự

> **Giai đoạn:** B — Plugin hoá và nhóm công việc · **Khối:** P6 — Multi-Agent & Advanced Capabilities · **Phân loại:** Core · **Ánh xạ:** ADR-036, ADR-035, ADR-010; [multi-agent](../../architecture/multi-agent.md) §4
> **Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Agent gốc giao được một việc cho một team plugin (`code`, `test`, `analysis`) bằng tool `delegate`: job con chạy tuần tự trong cùng workspace với AgentSpec của team, agent gốc chờ và nhận kết quả có cấu trúc. Đủ để dùng nhóm công việc ở giai đoạn B, trước khi có điều phối đầy đủ ở giai đoạn E.

## 2. Description

ADR-010: agent là đơn vị duy nhất, giao việc là một tool. ADR-035: team là plugin, bật tắt được. Bản đầy đủ của `delegate` ([Step 072](STEP_072_delegate_subjobs.md)) có giới hạn độ sâu, số job, chạy song song, worktree và resume; giai đoạn B chỉ cần một cấp và chạy tuần tự.

**Trong phạm vi:**
- Tool điều khiển `delegate(target, task, acceptance?)` trong plugin đi kèm `python/plugins/tool_group/jobs/` (ADR-037): `target` là tên team đang bật; job con dùng AgentSpec của team.
- Job con chạy tuần tự, cùng workspace, quyền không vượt job cha; job con không gọi được `delegate`.
- Kết quả có cấu trúc: trạng thái, tóm tắt, file đã đổi, bằng chứng (theo JobResult của contracts.md bản hiện tại).

**Ngoài phạm vi:**
- Cấp 2, chạy song song, worktree, `await_jobs`, resume job con: [Step 072](STEP_072_delegate_subjobs.md) và các Step sau trong giai đoạn E.

## 3. Tasks

1. Viết dịch vụ job con của lõi `python/runtime/delegate.py`: tạo job con từ AgentSpec của team (lấy từ registry plugin của Step 047), chạy tuần tự bằng Runtime của Step 038, trả kết quả cho job cha.
2. Viết plugin `python/plugins/tool_group/jobs/` (`manifest.json`, `controls: ["jobs"]`) với tool `jobs.delegate` (alias `delegate`), gọi dịch vụ ở task 1 qua `ToolContext`; mô tả tool liệt kê các team đang bật. `target` không tồn tại hoặc đang tắt → lỗi `unknown_target`.
3. Job con kế thừa workspace và guard của job cha; không cho job con gọi `delegate` (lỗi `depth_exceeded`).
4. Ghi event `job_delegated` và `job_result` liên kết job cha với job con.
5. Viết test theo mục 8.

## 4. Technical Requirements

**Hành vi:**
- Một lần `delegate` chạy đúng một job con; job cha bị treo cho tới khi job con kết thúc.
- Ngân sách của job con trừ vào ngân sách của job cha (Step 027).
- Huỷ job cha thì huỷ luôn job con.

**Bảo mật:**
- Job con không có quyền mà job cha không có (ADR-010); mọi lời gọi tool của job con vẫn qua guard hoặc Gate.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 037 – Agent Core v0 (P2-07)](STEP_037_agent_core_v0.md): vòng lặp chạy job con.
- [Step 038 – Agent Runtime v0: session, job và phê duyệt](STEP_038_agent_runtime_v0.md): tạo và theo dõi job.
- [Step 047 – Plugin loader và validate manifest (P3-01)](STEP_047_plugin_loader.md): registry plugin, AgentSpec của team.

**Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md).

**Quyết định cần có:** ADR-010, ADR-035, ADR-036.

**Công cụ / môi trường:** provider giả cho test; không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/runtime/delegate.py` | Dịch vụ job con một cấp (lõi) |
| Plugin | `python/plugins/tool_group/jobs/` | Tool `delegate` |
| Test | `python/tests/unit/runtime/test_delegate.py` | Một cấp, lỗi, huỷ, ngân sách |

## 7. Acceptance Criteria

- [ ] AC1. Với provider giả: agent gốc gọi `delegate("test", …)` → job con chạy với AgentSpec của team `test`, kết quả có cấu trúc trả về job cha, event `job_delegated` và `job_result` có id liên kết.
- [ ] AC2. `target` là team đang tắt bằng `plugins.disabled` → `unknown_target`; job con gọi `delegate` → `depth_exceeded`.
- [ ] AC3. Huỷ job cha trong lúc job con chạy → job con bị huỷ; token của job con được tính vào ngân sách job cha.
- [ ] AC4. `python -m pytest python/tests/unit/runtime/test_delegate.py -q` pass; `ruff check .` và `ruff format --check .` sạch.

## 8. Testing

- **Unit:** tạo job con, lỗi `unknown_target` và `depth_exceeded`, huỷ, ngân sách.
- **Lệnh:** `python -m pytest python/tests/unit/runtime/test_delegate.py -q`.
- **Kiểm tra thủ công:** gửi một yêu cầu từ client để agent gốc giao việc cho team `analysis` bằng `delegate`, đọc kết quả trả về.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-30 | NOT_STARTED | Tạo Step theo ADR-036 |
