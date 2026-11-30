# Step 039 – Resume và phục hồi sau crash (P2-02 phần)

> **Giai đoạn:** C — Độ tin cậy: quyền và resume · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-02; ADR-015; [lifecycle-and-data-flow](../../design/lifecycle-and-data-flow.md) §2, §7; [agent-runtime](../../architecture/agent-runtime.md) §7–§8; [agent-core](../../architecture/agent-core.md) §8; [ISSUES I-23](../ISSUES.md#i-23); ADR-034; ADR-036; ADR-038
> **Cổng giai đoạn:** [Step 094 – Kết thúc giai đoạn B: demo plugin và nhóm công việc](STEP_094_stage_b_exit.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có `Runtime.resume(session_id) -> ResumeReport` dựng lại session, cây job và lịch sử từ event log sau khi Shiro dừng hoặc crash, rồi cho job dở chạy tiếp từ lượt hoàn chỉnh cuối cùng. Tool call có hiệu ứng mà chưa có kết quả được đánh dấu `unknown` và không bao giờ tự chạy lại. Gọi `resume` nhiều lần cho cùng kết quả.

## 2. Description

[lifecycle-and-data-flow](../../design/lifecycle-and-data-flow.md) §7 và [agent-runtime](../../architecture/agent-runtime.md) §8 quy định: đọc event log → dựng cây job → job `running` dở về `ready` → tool call có hiệu ứng chưa có kết quả đánh dấu `unknown`, agent được yêu cầu kiểm tra lại trạng thái. Worktree (bước 4 của §7) chưa có ở P2 (Step 073).

Vì lịch sử là hàm của event (Step 036, 037), resume không cần trạng thái riêng: chỉ cần (1) sửa đuôi log, (2) ghi event bổ sung cho những gì bị bỏ dở, (3) chuyển job về `ready` và chạy lại `AgentCore.run` trên cùng event log.

Xử lý theo tình huống:

| Tình huống khi dừng | Event resume ghi thêm | Kết quả cho agent |
|---|---|---|
| Đang gọi model (chưa có `model_called`) | — | Lượt đó được gọi lại |
| Có `tool_called`, chưa có `tool_result`, effects ≠ `{read}` | `tool_result` lỗi `unknown_outcome` `[ĐỀ XUẤT]` | "Hiệu ứng không rõ; kiểm tra trạng thái trước khi thử lại" |
| Có `tool_called`, chưa có `tool_result`, effects = `{read}` | `tool_result` lỗi `internal_error`, `data.interrupted=true` | "Bị gián đoạn; có thể gọi lại" |
| Tool call trong `model_called` chưa từng có `tool_called` | `tool_result` lỗi `internal_error`, `data.interrupted=true` | "Chưa chạy; gọi lại nếu còn cần" |
| Đang chờ phê duyệt | `approval_resolved{outcome: "expired"}` + `tool_result` lỗi `approval_timeout` | Phê duyệt hết hiệu lực; tool chưa chạy |
| Có `tool_result` của `finish`, chưa có `verdict_recorded` | `verdict_recorded{result: "inconclusive", reason: "interrupted_by_restart"}` | Gọi `finish` lại để chạy lại kiểm chứng |
| Đuôi log hỏng | — (cắt theo Step 004/019) | Ghi trong `session_resumed` |

contracts §3 chưa có mã lỗi cho kết quả "không rõ" mà agent-runtime §8 yêu cầu. Step này dùng `unknown_outcome`, loại event `session_resumed` và `approval_resolved.outcome: "expired"`, đều là đề xuất đã gom vào [ISSUES I-23](../ISSUES.md#i-23) để Step 010 chốt ở contracts v1 trước khi code.

**Trong phạm vi:**
- `resume`, kiểm schema, sửa đuôi log, event bổ sung, chuyển job về `ready`, tái dựng ngân sách và luật phiên, giữ checkpoint ref.
- Test crash ở ≥5 điểm và test kill process thật.

**Ngoài phạm vi:**
- Cơ chế ghi bền và sửa đuôi log của store: [Step 019](STEP_019_session_store.md). Endpoint resume qua HTTP: [Step 040](STEP_040_http_api_v0.md). Gắn lại worktree: Step 073.

## 3. Tasks

1. Đọc chiến lược sửa đuôi log của ADR đóng OQ-08 (Step 004) và `OpenReport` của Step 019. Kiểm contracts v1 đã có mã lỗi `unknown_outcome`, loại event `session_resumed{report}` và `outcome: "expired"` của `approval_resolved` (I-23); mục nào chưa được chốt thì dừng và chốt ở contracts trước khi code.
2. Trong `python/runtime/resume.py`, hiện thực `resume(runtime, session_id) -> ResumeReport`; `Runtime.resume` gọi hàm này. Session đang chạy trong Runtime này → trả report `already_active=True`, không ghi gì.
3. Mở store (`EventStore.open()`), lấy `OpenReport`. Kiểm `schema` của mọi event; có event mới hơn bản hỗ trợ → `UnsupportedSchemaError`, không ghi gì, file không đổi.
4. `replay` với reducer của Step 019 (session, artifact), Step 038 (job, luật phiên), Step 027 (ngân sách) → trạng thái session, job, luật phiên, ngân sách. Workspace không còn → `WorkspaceMissingError`.
5. Với job `waiting_approval`: phát `approval_resolved{request_id, outcome: "expired", reason: "resumed"}` và `tool_result{call_id, ok: false, error.code: "approval_timeout", message: "approval expired: Shiro restarted"}` cho tool call đang chờ.
6. Với job `running` (và job vừa xử lý ở task 5): lấy `model_called` cuối của job; với từng tool call trong phản hồi chưa có `tool_result`, phát `tool_result` bổ sung theo bảng mục 2. Effects lấy từ payload `tool_called` (không lấy từ registry hiện tại). Message gửi agent viết bằng tiếng Anh, cố định, có hướng dẫn cụ thể (ví dụ đọc lại file, chạy `git.status`).
7. `finish` có `tool_result` mà chưa có `verdict_recorded` → phát `verdict_recorded{result: "inconclusive", reason: "interrupted_by_restart", evidence: []}`; Core (Step 037) coi như một lần `inconclusive`.
8. Chuyển job `running`/`waiting_approval` → `ready` với `reason="resumed"` (hai cạnh resume của lifecycle §2, hiện thực ở state machine của Step 038). Job `blocked`, `pending`, `ready` và job đã kết thúc giữ nguyên.
9. Checkpoint: liệt kê ref `refs/shiro/checkpoints/<session>/` (Step 029); không xoá ref nào. Ref đã ghi trong event mà không còn trong repo → cảnh báo trong report (gate `scope` sẽ `inconclusive`).
10. Phát `session_resumed{repaired, dropped_bytes, last_seq, jobs: [{id, from, to}], orphan_calls: [{call_id, tool, outcome}], expired_approvals, missing_checkpoints, provider: {id, model}}`. Provider lấy theo cấu hình lúc resume (ADR-023: hiện provider đang dùng).
11. Đưa job `ready` vào hàng đợi của session (Step 038); `AgentCore.run` tự tái dựng lịch sử từ event và chạy tiếp.
12. Idempotent: event bổ sung chỉ ghi cho tool call chưa có `tool_result` và approval chưa có `approval_resolved`; resume lần hai (sau một crash khác hoặc ngay sau đó) không tạo event bổ sung trùng `call_id` hay `request_id`.
13. Viết test theo mục 8: fixture event log cho từng điểm crash trong `python/tests/fixtures/events/resume/`, và integration test kill process thật.
14. Theo ADR-034, khôi phục sau crash không cắt log: với lượt đang dở, ghi thêm event đóng qua đúng write handle (tool call chưa có kết quả nhận kết quả lỗi `interrupted`, lượt kết thúc với lý do `interrupted`) rồi mới chạy tiếp; mở chỉ-đọc thì dựng các event đóng này trong bộ nhớ, không ghi file.
15. Thêm endpoint resume vào HTTP API (Step 040) theo đặc tả của Step 003 (ADR-036: Step 040 ở giai đoạn A chưa có resume).
16. Theo ADR-038: mỗi lần `resume` cho một job chạy tiếp, ghi event `resume_attempted{job_id, turn, attempt}`; `attempt` đếm số lần resume cho cùng một lượt, tính lại từ log. Vượt `runtime.max_resume_per_turn` (mặc định 3) thì không chạy lại; job chuyển `blocked`, lý do `resume_limit`, và `ResumeReport` nêu job đó.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class ResumeReport:
    session_id: str
    already_active: bool
    repaired: bool
    dropped_bytes: int
    last_seq: int
    jobs: tuple[JobTransition, ...]          # id, from, to
    orphan_calls: tuple[OrphanCall, ...]     # call_id, tool, outcome: unknown|interrupted|expired
    expired_approvals: tuple[str, ...]
    missing_checkpoints: tuple[str, ...]

class Runtime:
    async def resume(self, session_id: str) -> ResumeReport: ...
```

**Hành vi:**
- Không bao giờ tự chạy lại tool call có hiệu ứng; quyết định thử lại thuộc về agent sau khi kiểm tra trạng thái.
- Trạng thái sau resume là hàm của event log (kể cả event bổ sung): `replay` lần nữa cho cùng trạng thái.
- Ngân sách đã dùng trước crash được giữ (tái dựng theo quy tắc của Step 027), không reset.

**Xử lý lỗi:**
- `UnsupportedSchemaError`, `WorkspaceMissingError`, session không tồn tại (`NotFoundError`): không ghi event, Step 040 trả mã lỗi tương ứng.
- Không ghi được event bổ sung → dừng resume, trả `EventStoreError` (agent-runtime §8).

**Bảo mật:**
- Phê duyệt đang chờ không bao giờ được coi là đã duyệt sau resume.
- Event bổ sung đi qua Redactor như mọi event (Step 019).

**Giới hạn và hiệu năng:**
- Resume session 10 000 event < 2 lần thời gian replay đo ở Step 019.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 019 – Session store: event log, artifact store và replay (P2-02)](STEP_019_session_store.md): `EventStore.open()` + `OpenReport`, `replay`, `UnsupportedSchemaError`, registry reducer.
- [Step 029 – Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2)](STEP_029_workspace_path_checkpoint.md): liệt kê checkpoint ref dưới `refs/shiro/checkpoints/`, kiểm workspace.
- [Step 038 – Agent Runtime v0: session, job và phê duyệt](STEP_038_agent_runtime_v0.md): state machine có hai cạnh resume của lifecycle §2, reducer job/luật phiên, hàng đợi job, `RuntimeHandle`.
- [Step 040 – HTTP API v0 (P2-14)](STEP_040_http_api_v0.md): thêm endpoint resume vào server (ADR-036).

**Cổng giai đoạn:** [Step 094 – Kết thúc giai đoạn B: demo plugin và nhóm công việc](STEP_094_stage_b_exit.md).

**Quyết định cần có:** OQ-08 và chiến lược sửa đuôi log (Step 004); contracts v1 (Step 010) đã chốt các mục của [I-23](../ISSUES.md#i-23) nêu ở task 1.

**Công cụ / môi trường:** Windows (kill process bằng `TerminateProcess` qua `subprocess`), git.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/runtime/resume.py` | `resume`, `ResumeReport` |
| Test | `python/tests/unit/runtime/test_resume_points.py` | Mỗi điểm crash bằng fixture event log |
| Test | `python/tests/integration/runtime/test_resume.py` | Kill process thật rồi resume |
| Fixture | `python/tests/fixtures/events/resume/` | Event log tại từng điểm crash |
| Tài liệu | `docs/design/contracts.md` | Chỉ khi Step 010 chưa ghi các mục I-23 dùng ở Step này |

## 7. Acceptance Criteria

- [ ] AC1. Sáu fixture điểm crash (trước `model_called`; sau `model_called` trước dispatch; giữa `tool_called` và `tool_result` của tool `write`; khi đang chờ phê duyệt; đuôi log hỏng khi đang ghi event; sau `finish` trước `verdict_recorded`): resume ghi đúng event bổ sung theo bảng mục 2 và job về `ready`; sau đó ScriptedProvider chạy tiếp tới `succeeded`.
- [ ] AC2. Ca `tool_called` của `operating_system.write` không có kết quả: có đúng một `tool_result` với `error.code == "unknown_outcome"`; tool không được gọi lại bởi Shiro (bộ đếm invoke của group giả = 0 sau resume) trừ khi agent gọi lại trong lượt mới.
- [ ] AC3. Ca chờ phê duyệt: có `approval_resolved{outcome: "expired"}`, không có `approved`; tool không chạy.
- [ ] AC4. Đuôi log hỏng: `report.repaired == True`, `dropped_bytes > 0`, `session_resumed` ghi lại hai giá trị này; `seq` tiếp theo liên tục.
- [ ] AC5. Idempotent: resume, rồi resume lại (session đã đóng) → lần hai không có event bổ sung trùng `call_id`/`request_id`; trạng thái sau `replay` của hai lần bằng nhau.
- [ ] AC6. Event có `schema` lớn hơn bản hỗ trợ → `UnsupportedSchemaError`; byte của file event không đổi.
- [ ] AC7. Ngân sách: usage tái dựng sau resume bằng usage trước crash (so tổng token và chi phí); checkpoint ref của session vẫn còn (`git for-each-ref refs/shiro/checkpoints/<session>/` cho cùng danh sách trước và sau).
- [ ] AC8. Integration: process con chạy Runtime với ScriptedProvider, job đang chạy `shell.run` 30 giây thì bị `TerminateProcess`; Runtime mới trong test gọi `resume` → tool call đó nhận `unknown_outcome`, job chạy tiếp tới `succeeded`; file mà job ghi trước crash chỉ có đúng một lần nội dung (không ghi trùng).
- [ ] AC9. `python -m pytest python/tests/unit/runtime python/tests/integration/runtime -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC10. Kill process giữa một tool call: sau resume, log có event đóng `interrupted` cho tool call và lượt đó, không event nào bị xoá; mở chỉ-đọc không đổi file (ADR-034).
- [ ] AC11. Qua server thật: kill server giữa một job, khởi động lại và gọi endpoint resume → job chạy tiếp từ event log; endpoint yêu cầu token.
- [ ] AC12. Kill process 4 lần liên tiếp ở cùng một lượt, mỗi lần đều resume → 3 lần đầu job chạy tiếp, lần thứ 4 job `blocked` với `resume_limit`; lượt đó hoàn thành thì lượt mới bắt đầu đếm từ 0 (ADR-038).

## 8. Testing

- **Unit:** fixture event log cho từng điểm crash; bảng tình huống của mục 2; idempotent; schema; workspace mất; checkpoint mất; ngân sách tái dựng.
- **Integration:** process con thật (`subprocess.Popen` + `kill()`), dừng khi event log có `tool_called` của `shell.run` (test đọc file event để biết thời điểm), lặp 5 lần; resume trong process test.
- **Lệnh:** `python -m pytest python/tests/unit/runtime python/tests/integration/runtime -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc `session_resumed` của một lần crash thật, xác nhận report dễ hiểu với người dùng.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 14 và AC10 (event đóng interrupted khi khôi phục) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn C, khối P2 |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: thêm task 15 và AC11 (endpoint resume); thêm phụ thuộc Step 040 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 16 và AC12 (giới hạn số lần resume mỗi lượt) |
