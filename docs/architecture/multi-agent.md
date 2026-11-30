# Multi-Agent Orchestration

> Draft 0.1 · 2026-11-28 · Liên quan: ADR-008 đến ADR-013

## 1. Purpose

Cho phép một agent quản lý dự án (PM):
- Phân tích yêu cầu và chọn team cùng nhân sự phù hợp.
- Giao việc và gom kết quả.
- Lặp lại cho tới khi đạt tiêu chí.

Cơ chế này chỉ được dùng khi đa tác nhân thực sự có lợi.

## 2. Scope

- **Trong:** mô hình tổ chức, team plugin, `delegate`, hợp đồng job, chạy đồng thời, cô lập, escalate.
- **Ngoài:** vòng lặp agent (dùng lại Agent Core), thứ tự stage (Planning Engine).

## 3. Responsibilities — yêu cầu đã thống nhất `[THỐNG NHẤT · ADR-009]`

- Người dùng chọn một model làm PM.
- PM biết các team đang có và đánh giá dự án cần team nào:
  - Dự án nhỏ: chỉ team code.
  - Dự án lớn: phân tích → code → test. Nếu test báo lỗi thì quay lại code; lặp cho tới khi không còn vấn đề.
- Mỗi team có một quản lý:
  - Quản lý chia việc cho worker 0..N.
  - Các worker chạy độc lập, không xung đột nhau.
  - Quản lý đợi worker xong rồi báo kết quả cho PM.
- Dùng model mạnh cho dự án lớn, model nhỏ cho việc đơn giản.
- Team là plugin; thêm team mới không phải sửa lõi.
- Người dùng có thể chỉ định team cần dùng.
- Hoạt động được với một hoặc nhiều provider.

## 4. Architecture

### 4.1 Agent là đơn vị duy nhất, giao việc là tool `[THỐNG NHẤT · ADR-010]`

```mermaid
flowchart TB
  U[Người dùng] --> PM["PM agent<br/>delegate → teams"]
  PM --> AM["Analysis manager"]
  PM --> CM["Code manager<br/>delegate → workers"]
  PM --> TM["Test manager<br/>delegate → testers"]
  CM --> W0[worker_0]
  CM --> W1[worker_1]
  CM --> WN[worker_N]
  TM --> T0[tester_0]
```

- Mọi nút trong sơ đồ đều là cùng một Agent Core, chỉ khác AgentSpec.
- Manager là agent có `delegate_targets`.
- Hình dạng tổ chức (bao nhiêu tầng, bao nhiêu team) do team plugin và cấu hình quyết định, không do lõi.

### 4.2 Team plugin `[ĐỀ XUẤT]`

Manifest của team (`contracts.md` §5) khai báo:
- `summary`: PM dùng để định tuyến.
- Các vai trò: prompt, tier model, nhóm tool, skill, quyền ghi.
- Loại artifact nhận vào và trả ra.
- Số instance tối đa của mỗi worker (`workers[].max_instances`) và ngân sách mặc định (`default_budget`).

Team dự kiến: `analysis`, `code`, `test`, `review`. Tên cuối cùng do chủ dự án quyết định.

Lõi không cứng hoá PM, team hay worker. Shiro chỉ cung cấp template cấu hình (AgentSpec và team manifest mẫu) cho các vai trò này `[THỐNG NHẤT · ADR-010]`.

### 4.3 Cấp điều phối `[ĐỀ XUẤT · ADR-011]`

Mặc định dùng cấp thấp nhất đủ cho công việc (`planning-engine.md` §4.2). Lý do (nguồn: `research/reference-systems.md`):
- Hệ đa tác nhân tốn token hơn nhiều: Anthropic báo khoảng 15 lần so với chat.
- Phần lớn tác vụ coding có ít phần thật sự song song hoá được.
- Các agent con có thể đưa ra quyết định ngầm mâu thuẫn nhau.

### 4.4 Chọn model cho vai trò `[ĐỀ XUẤT · ADR-008]`

PM chọn model cho từng vai trò **từ Model Registry**, không dựa trên hiểu biết nội tại. Thứ tự ưu tiên: OQ-16.

### 4.5 Hợp đồng job `[ĐỀ XUẤT · ADR-012]`

- `JobSpec` gồm: mục tiêu, tiêu chí hoàn thành, tham chiếu context, phạm vi file được sửa, nhóm tool, ngân sách, gate.
- `JobResult` gồm: trạng thái, thay đổi, bằng chứng, vấn đề còn mở.
- Manager truyền **tham chiếu tới artifact** thay vì diễn giải lại nội dung, để giảm thất thoát thông tin qua mỗi tầng.

### 4.6 Worker không xung đột `[ĐỀ XUẤT · ADR-013]`

Cần hai lớp bảo vệ:

1. **Xung đột văn bản:** mỗi job ghi có một worktree riêng (`execution-engine.md`).
2. **Xung đột ngữ nghĩa** (ví dụ worker A đổi interface mà worker B đang gọi):
   - TaskGraph phải có phụ thuộc và tập file sở hữu cho từng task.
   - Chỉ chạy song song các job không phụ thuộc nhau và có tập file không giao nhau.
   - Bắt buộc chạy integration gate sau khi merge.

### 4.7 Giao tiếp

Các agent chỉ giao tiếp qua job và artifact. MVP không có kênh nhắn tin tự do giữa các agent (OQ-23).

### 4.8 Giới hạn, truyền context và kế thừa quyền `[ĐỀ XUẤT · ADR-010 "cần bổ sung"]`

**Giới hạn:**
- `max_depth`: độ sâu tối đa của cây job (job gốc có độ sâu 0). Đề xuất mặc định 2, đủ cho PM → manager → worker.
- `max_children`: số job con trực tiếp tối đa của một job.
- `max_active_jobs`: tổng số job đang chạy trong một session (liên quan OQ-14).
- Vượt giới hạn thì `delegate` trả ToolResult lỗi có cấu trúc, không tạo job. Giá trị mặc định chốt theo OQ-12 và OQ-14.

**Truyền context:**
- Job con chỉ nhận `JobSpec` (mục tiêu, tiêu chí, phạm vi, gate, ngân sách) và `context_refs` (tham chiếu tới artifact hoặc file). Job con không nhận lịch sử hội thoại của job cha.
- Context của job con do Context Manager lắp mới: L0–L2 theo AgentSpec của con, L3 từ JobSpec.
- Kết quả trả về cho cha là `JobResult` cùng tham chiếu artifact, không phải toàn bộ lịch sử của con.

**Kế thừa quyền:**
- Quyền hiệu lực của job con là phần giao của: quyền của job cha, quyền ghi trong JobSpec, và quyền trong AgentSpec của con.
- `scope.write` của con ⊆ `scope.write` của cha. Effects được phép của con ⊆ của cha.
- Chế độ tự chủ của con không cao hơn của cha.
- Luật "duyệt cho cả phiên" do người dùng tạo áp cho mọi job trong session, nhưng vẫn bị giới hạn bởi phạm vi của từng job.
- Ngân sách của con không vượt phần còn lại của cha (`agent-runtime.md` §4.6).
- Quyền khác với tool: agent điều phối (PM, manager) không có tool ghi nhưng vẫn cần quyền ghi trong phạm vi job (ví dụ `permissions.write: from_job`) để giao được việc ghi cho job con, vì quyền của con là phần giao với quyền của cha.

## 5. Interfaces

- Tool điều khiển `delegate(job_spec) -> job_id` và `await_jobs(ids) -> [JobResult]`, thuộc plugin đi kèm `tool-group:jobs`; logic tạo và theo dõi job con là dịch vụ của lõi (ADR-037).
- `TeamRegistry.list()`, `TeamRegistry.get(name)`.
- `RuntimeHandle.spawn_child(job_spec, agent_spec)`: kiểm tra quyền con không vượt cha và cấp ngân sách cho job con.

## 6. Dependencies

Agent Core, Runtime, Planning Engine, Execution Engine, Model Registry, Evaluation Engine.

## 7. Data Flow

`design/lifecycle-and-data-flow.md` §5.

## 8. Failure Handling

| Tình huống | Xử lý |
|---|---|
| Worker fail | Manager chọn: thử lại (có failure memory), giao lại, hoặc báo fail lên PM |
| Vòng code ↔ test không tiến triển | Dừng theo giới hạn vòng; escalate kèm bằng chứng |
| Hết ngân sách của job cha | Hủy các job con; giữ nguyên worktree |
| TaskGraph không hợp lệ | Planning Engine trả lỗi validate |

## 9. Security Considerations

- Quyền của job con ⊆ quyền của job cha.
- Team chỉ đọc không có effects ghi (OQ-19).
- Giới hạn độ sâu cây job và số job con.

## 10. Implementation Considerations

- Làm theo hai bước: Phase 6a là delegate một tầng; Phase 6b là team và PM.
- Trước khi bật đa tác nhân làm mặc định, đo cấp 0 so với cấp 1 và 2 trên cùng tập task.
- JobSpec có thể khai `output_schema`; kết quả job con được validate theo schema. Có interface để agent bên ngoài (ví dụ Claude Code, Codex qua ACP) làm job con; chỉ là interface, hiện thực sau `[ĐỀ XUẤT · ADR-034]`.
- Nhóm công việc là plugin `team`: ban đầu có `code`, `test`, `analysis`; bật, tắt bằng `plugins.disabled`, thêm team mới bằng một thư mục có `manifest.json` `[THỐNG NHẤT · ADR-035]`. Giai đoạn B chỉ có `delegate` một cấp chạy tuần tự (Step 093); điều phối đầy đủ ở giai đoạn E `[THỐNG NHẤT · ADR-036]`.

## 11. Open Questions

OQ-14, OQ-16, OQ-19, OQ-21, OQ-23. (OQ-03 đã đóng bằng ADR-010.)