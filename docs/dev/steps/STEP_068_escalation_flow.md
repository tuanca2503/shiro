# Step 068 – Luồng escalate và phản hồi của người

> **Giai đoạn:** E — Nâng cao · **Khối:** P5 — Testing & Self-Correction · **Phân loại:** Core · **Ánh xạ:** [roadmap](../../planning/roadmap.md) Phase 5 (luồng escalate); [agent-core](../../architecture/agent-core.md) §4.3; [lifecycle-and-data-flow](../../design/lifecycle-and-data-flow.md) §2; [contracts](../../design/contracts.md) §6; ADR-036
> **Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Job kết thúc `escalated` hoặc dừng ở `blocked` luôn có báo cáo có cấu trúc: phần đã xong, phần chưa xong, lý do, bằng chứng (`JobResult` với `open_issues`, `reason`, evidence). Job `blocked` nhận phản hồi của người qua HTTP (duyệt hoặc từ chối hành động đang chờ, trả lời câu hỏi, hoặc góp ý), chuyển `blocked → ready` rồi chạy tiếp. Mọi thay đổi được thông báo qua SSE. Ở chế độ không giám sát, các yêu cầu cần người được gom vào một danh sách.

## 2. Description

[agent-core.md](../../architecture/agent-core.md) §4.3 có hai điều kiện dừng cần người: `escalated: no_progress` (và vượt vòng lặp) và `blocked: needs_human` khi chạy không giám sát. [lifecycle-and-data-flow.md](../../design/lifecycle-and-data-flow.md) §2: `running → blocked` khi cần người lúc chạy không giám sát; `blocked → ready` khi người phản hồi hoặc đã re-plan; `escalated` là trạng thái cuối. Vì vậy:

- Job `escalated` không chạy tiếp được; người đọc báo cáo rồi gửi request tiếp theo, có thể tham chiếu báo cáo.
- Job `blocked` chờ phản hồi và chạy tiếp từ đúng chỗ dừng, giống luồng phê duyệt tương tác, chỉ trễ hơn.

Báo cáo được dựng tất định từ event (Progress của Step 058, failure memory của Step 066, Verdict và evidence), cộng phần tóm tắt của agent; không để model tự tuyên bố phần nào đã xong mà không có bằng chứng (ADR-017).

Endpoint mới được bảo vệ như mọi endpoint khác theo ADR-024 (đóng OQ-25): bind `127.0.0.1`, bắt buộc token, bắt buộc kiểm tra `Origin`/`Host`. Phản hồi cho job `blocked` có thể duyệt một hành động đang chờ, nên nhạy cảm ngang endpoint phê duyệt; rủi ro còn lại theo [ISSUES I-21](../ISSUES.md#i-21) là một process cùng user cố ý đọc token.

**Trong phạm vi:** báo cáo escalate/blocked; artifact báo cáo; endpoint phản hồi; chuyển `blocked → ready` và chạy tiếp; danh sách yêu cầu cần người; SSE; cập nhật http-api.md; e2e.

**Ngoài phạm vi:**
- Re-plan do agent điều phối khi task phụ thuộc bị fail: [Step 077](STEP_077_pm_agent_orchestration.md), [Step 078](STEP_078_workflow_large_project.md).
- Cách sinh và phân phối token để process do agent chạy không đọc được: Step 003 (ADR-024, I-21); Step này dùng lại cơ chế đã có ở Step 040.

## 3. Tasks

1. Đọc `JobResult` của contracts v1 (Step 016), Runtime API và luồng phê duyệt của Step 038, quy ước endpoint và SSE của Step 040, `NextAction` của Step 059 và `AttemptLog` của Step 066.
2. Trong `python/runtime/escalation.py`, hiện thực `build_report(job) -> EscalationReport` từ event:
   - `done[]`: task hoặc tiêu chí có bằng chứng (Progress `source = verdict`, gate đã pass, file đã đổi với tham chiếu diff).
   - `open_issues[]`: tiêu chí chưa đạt, lỗi còn mở theo chữ ký (Step 066), task `failed` / `blocked`, mục `invalid_artifact` (Step 058).
   - `reason`: mã lý do (`no_progress`, `loop_limit`, `needs_human`, `invalid_artifact`, …) kèm giải thích một câu do runtime sinh.
   - `evidence[]`: tham chiếu `verdict_recorded`, artifact output, các lần thử (`attempt_recorded`).
   - `agent_summary`: phần tóm tắt cuối của agent, ghi rõ là lời agent tự báo.
3. Lưu báo cáo thành artifact (kind `escalation_report` `[ĐỀ XUẤT]`) và đưa `open_issues`, `reason`, evidence vào `JobResult` của job `escalated` hoặc `blocked`. Workflow `escalate` (Step 059) dùng cùng báo cáo cho job gốc.
4. Phân loại yêu cầu cần người của một job `blocked`: `approval` (hành động có Gate = `ask` lúc không giám sát), `question` (`ask_user` lúc không giám sát), `feedback` (dừng vì lý do khác cần người, ví dụ re-plan). Mỗi yêu cầu có `request_id`, `kind`, tóm tắt, thời điểm, `job`.
5. Thao tác Runtime độc lập transport: `pending_human(session) -> list[HumanRequest]` và `respond(session, job, request_id, response)`. Ánh xạ sang HTTP theo quy ước của http-api.md; đề xuất `GET /sessions/{session_id}/pending` và `POST /sessions/{session_id}/jobs/{job_id}/respond` `[ĐỀ XUẤT]`. Lớp HTTP không chứa logic nghiệp vụ (ADR-022).
6. Ngữ nghĩa `respond`:
   - `approval`: nhận đúng các lựa chọn của security §4.4 (duyệt một lần, duyệt mẫu cho cả phiên, từ chối kèm lý do). Khi job chạy tiếp, tool call đang chờ được xử lý theo quyết định đó, không hỏi lại model; luật phiên không áp cho hành động `destructive`.
   - `question`: câu trả lời thành `ToolResult` của `ask_user`.
   - `feedback`: văn bản của người được đưa vào lịch sử dưới dạng tin nhắn của người dùng.
   - Khi mọi yêu cầu của job đã được trả lời: `blocked → ready` (lifecycle §2); scheduler chạy tiếp job từ lượt cuối.
7. Hết thời gian chờ của yêu cầu `approval` → `deny` với lý do timeout (security §4.4); không bao giờ tự đồng ý.
8. Chế độ không giám sát: mọi `ask` thành yêu cầu trong danh sách gom; `status()` có số yêu cầu đang chờ theo session; mỗi yêu cầu mới phát event qua SSE (dùng `approval_requested` và `job_state_changed`; loại event cho `question`/`feedback` đã được đề xuất ở [ISSUES I-23](../ISSUES.md#i-23), dùng đúng kết quả Step 010 chốt).
9. Job `escalated` nhận `respond` → 409 kèm gợi ý gửi request mới. Request mới có thể khai `follow_up_of: <job_id>` `[ĐỀ XUẤT]`; Runtime đưa artifact báo cáo vào `context_refs` của job gốc mới, mục tiêu do người viết.
10. Bảo vệ như mọi endpoint của Step 040: bắt buộc token (thiếu hoặc sai → 401) và kiểm tra `Origin`/`Host` (sai → 403). Token không nằm trong env của process con, không ghi vào workspace, đã đăng ký với Redactor nên không xuất hiện trong log hay event. Ghi rủi ro còn lại của [ISSUES I-21](../ISSUES.md#i-21) vào http-api.md. Giới hạn kích thước phản hồi (413); `respond` lặp lại cho yêu cầu đã trả lời → 409.
11. Resume (Step 039): job `blocked` và danh sách yêu cầu được dựng lại từ event sau khi server khởi động lại; vẫn nhận `respond`.
12. Cập nhật http-api.md (endpoint, mã lỗi, ví dụ SSE) và lifecycle-and-data-flow.md nếu chi tiết chuyển trạng thái khác tài liệu.
13. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class EscalationReport:
    job: str
    status: Literal["escalated", "blocked"]
    reason: str
    explanation: str
    done: tuple[DoneItem, ...]
    open_issues: tuple[OpenIssue, ...]
    evidence: tuple[EvidenceRef, ...]
    agent_summary: str | None

@dataclass(frozen=True)
class HumanRequest:
    request_id: str
    job: str
    kind: Literal["approval", "question", "feedback"]
    summary: str
    created_at: str

class Runtime:  # bổ sung vào Runtime API (Step 038)
    def pending_human(self, session_id: str) -> list[HumanRequest]: ...
    def respond(self, session_id: str, job_id: str, request_id: str,
                response: HumanResponse) -> RespondResult: ...
```

**Hành vi:**
- Báo cáo dựng lại được từ event: chạy `build_report` hai lần, hoặc sau resume, cho cùng nội dung.
- Mục trong `done[]` luôn có bằng chứng; mục không có bằng chứng nằm ở `agent_summary` hoặc `open_issues`.
- Một phản hồi chỉ áp cho đúng `request_id`; các yêu cầu khác của cùng job vẫn chờ.

**Xử lý lỗi:**
- `request_id` không tồn tại → 404; job không `blocked` → 409; phản hồi sai kiểu so với `kind` → 422; quá lớn → 413.
- Lỗi khi chạy tiếp job sau phản hồi được xử lý như lỗi của job bình thường (agent-core §8).

**Bảo mật:**
- Phản hồi của người là chỉ thị hợp lệ (từ client của người dùng); nội dung mà agent đọc từ repo hay output tool vẫn là dữ liệu, không thể tạo phản hồi thay người.
- Phản hồi đi qua redaction trước khi ghi event (Step 019).

**Giới hạn và hiệu năng:**
- `pending_human` < 200 ms với 1000 yêu cầu trong session; phản hồi tối đa 32 KiB (cấu hình).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 038 – Agent Runtime v0: session, job và phê duyệt](STEP_038_agent_runtime_v0.md): state machine job, phê duyệt, chế độ không giám sát, `status()`, stream event.
- [Step 040 – HTTP API v0 (P2-14)](STEP_040_http_api_v0.md): quy ước endpoint, SSE có reconnect, phê duyệt bằng POST riêng, bind `127.0.0.1`, bắt buộc token và kiểm tra `Origin`/`Host`.
- [Step 059 – Workflow engine và workflow small_task](STEP_059_workflow_engine_small_task.md): `NextAction` `escalate` và kết quả của job gốc.
- [Step 066 – Chữ ký lỗi, failure memory và phát hiện không tiến triển](STEP_066_failure_memory_no_progress.md): `AttemptLog`, lý do `no_progress`, lỗi còn mở theo chữ ký.

**Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md).

**Quyết định cần có:** ADR-028 (đóng OQ-11: chế độ mặc định `ask`, UX phê duyệt qua HTTP); ADR-024 (token bắt buộc cho mọi endpoint; cách phân phối token ở Step 003, [ISSUES I-21](../ISSUES.md#i-21)); event cho `question`/`feedback` ([ISSUES I-23](../ISSUES.md#i-23), Step 010); kind artifact và trường `follow_up_of` `[ĐỀ XUẤT]`.

**Công cụ / môi trường:** Windows; ScriptedProvider; client HTTP của `python/tests/e2e/`; không cần model thật.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/runtime/escalation.py` | `build_report`, `EscalationReport` |
| Module | `python/runtime/` (cập nhật) | `pending_human`, `respond`, `blocked → ready`, `follow_up_of` |
| Module | `python/interfaces/http/` (cập nhật) | Endpoint danh sách yêu cầu và phản hồi |
| Test | `python/tests/unit/runtime/test_escalation.py` | Báo cáo từ event fixture |
| Test | `python/tests/e2e/test_escalation_flow.py` | Luồng không giám sát → blocked → phản hồi → chạy tiếp |
| Tài liệu | `docs/design/http-api.md`; `docs/design/lifecycle-and-data-flow.md` (nếu cần) | Endpoint mới, mã lỗi, giới hạn I-21 |

## 7. Acceptance Criteria

- [ ] AC1. Kịch bản scripted dừng `no_progress`: `JobResult` có `status = escalated`, `reason = no_progress`, `open_issues` chứa chữ ký đang mở; artifact báo cáo khớp schema và mọi tham chiếu evidence trỏ tới event/artifact có thật.
- [ ] AC2. Mỗi mục trong `done[]` của báo cáo fixture có ít nhất một bằng chứng; mục agent tự báo không có bằng chứng chỉ nằm trong `agent_summary`.
- [ ] AC3. Chế độ không giám sát, tool ghi cần `ask`: job chuyển `blocked`; `GET .../pending` có đúng 1 yêu cầu `approval`; client SSE nhận `job_state_changed` sang `blocked`. Duyệt một lần qua `respond` → job `ready` rồi `running`; tool chạy đúng một lần (đếm trong event); job kết thúc.
- [ ] AC4. Từ chối kèm lý do → `ToolResult` `permission_denied` chứa lý do; job chạy tiếp, không hỏi lại.
- [ ] AC5. `ask_user` ở chế độ không giám sát → yêu cầu `question`; `respond` với câu trả lời → `ToolResult` của `ask_user` chứa đúng câu trả lời.
- [ ] AC6. Job có 3 yêu cầu chờ: trả lời 1 → danh sách còn 2, job vẫn `blocked`; trả lời đủ → `ready`.
- [ ] AC7. `respond` cho job `escalated` → 409; `request_id` lạ → 404; phản hồi 64 KiB → 413; thiếu hoặc sai token → 401; `Origin` lạ hoặc `Host` sai → 403. Request mới có `follow_up_of` → job gốc mới có artifact báo cáo trong `context_refs`.
- [ ] AC8. Khởi động lại server khi job đang `blocked`: `GET .../pending` vẫn trả yêu cầu đó; `respond` hoạt động như trước.
- [ ] AC9. Yêu cầu `approval` hết thời gian chờ → `deny` với lý do timeout; không có trường hợp nào tự đồng ý.
- [ ] AC10. http-api.md có hai endpoint mới, mã lỗi và ví dụ SSE; `python -m pytest python/tests/unit/runtime python/tests/e2e -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** `build_report` trên event fixture (no_progress, loop_limit, needs_human, invalid_artifact); phân loại yêu cầu; kiểm kiểu phản hồi.
- **E2E:** Runtime thật + ScriptedProvider + HTTP: các luồng ở AC3–AC9, kể cả khởi động lại server.
- **Lệnh:** `python -m pytest python/tests/unit/runtime python/tests/e2e -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** chạy một job không giám sát cần duyệt, theo dõi SSE bằng `curl` (kèm token), gửi phản hồi bằng `curl` và xác nhận job chạy tiếp.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P5 |
