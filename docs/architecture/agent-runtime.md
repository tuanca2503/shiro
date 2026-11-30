# Agent Runtime

> Draft 0.1 · 2026-11-28 · Liên quan: ADR-006, ADR-015, ADR-019

## 1. Purpose

Môi trường chạy bao quanh Agent Core: quản lý session và job, lưu trạng thái, nạp plugin, lập lịch, áp ngân sách, phát event cho hook và cho việc quan sát.

## 2. Scope

- **Trong:** session, cây job, event log, cấu hình, plugin loader, scheduler, budget manager, Hook Bus, API cho client (hiện qua HTTP, ADR-022).
- **Ngoài:** vòng lặp agent, nội dung workflow, chạy process.

## 3. Responsibilities

1. Tạo session, nhận yêu cầu, tạo job gốc.
2. Quản lý vòng đời job và cây job (cha–con qua delegate).
3. Ghi event log append-only; tái dựng trạng thái; resume.
4. Nạp cấu hình nhiều lớp.
5. Phát hiện, validate và đăng ký plugin; chỉ kích hoạt khi cần (lazy).
6. Lập lịch theo DAG, giới hạn đồng thời, giới hạn theo provider.
7. Phân bổ và theo dõi ngân sách.
8. Chuyển yêu cầu phê duyệt tới client qua HTTP API; phát event cho Hook Bus.

## 4. Architecture

### 4.1 Session và Job

- Session gắn với một workspace (repo) và một thư mục state `~/.shiro/sessions/<id>/` ở phía agent; Shiro không ghi state vào repo đích (ADR-025).
- Mỗi job chạy bởi đúng một agent và có thể sinh job con.
- Trạng thái job: `pending → ready → running ⇄ waiting_approval → succeeded | failed | cancelled | escalated | blocked` (state machine: `design/lifecycle-and-data-flow.md`).

### 4.2 Event log `[ĐỀ XUẤT · ADR-015]`

- Là nguồn sự thật duy nhất. Event bất biến, có `seq` tăng dần và schema có version.
- Trạng thái session, job và lịch sử agent đều là hàm của chuỗi event.
- Output lớn được lưu thành artifact; event chỉ chứa tham chiếu và tóm tắt.
- Lưu trữ: `[CHƯA QUYẾT · OQ-08]`.

### 4.3 Cấu hình `[ĐỀ XUẤT]`

Thứ tự ưu tiên (lớp sau ghi đè lớp trước):

1. Mặc định
2. Người dùng (`~/.shiro/`), gồm cả thiết lập riêng theo từng dự án đặt ở phía agent `[ĐỀ XUẤT về cách định danh dự án]`
3. Biến môi trường
4. Tuỳ chọn gửi kèm request qua HTTP API (`options` của `submit`). Khi có CLI, cờ CLI thuộc lớp này.

Shiro không đọc cấu hình từ repo đích (ADR-025). Thông tin của dự án như lệnh test và quy ước lấy từ `AGENTS.md`, đọc như dữ liệu.

Định dạng: JSON (ADR-031). File cấu hình người dùng là `~/.shiro/config.json`; API key nằm riêng trong `~/.shiro/secrets.json`, cấu hình chỉ ghi tham chiếu `env:NAME` hoặc `secret:NAME` (ADR-032). Shiro ghi file cấu hình bằng cách ghi file tạm rồi đổi tên.

### 4.4 Plugin loader `[yêu cầu THỐNG NHẤT · cơ chế ĐỀ XUẤT ADR-006]`

- Quét các thư mục plugin được phép → đọc manifest → validate schema và version (`shiro_api`) → đăng ký metadata vào registry.
- Không import code, không khởi động MCP server cho tới lần dùng đầu tiên.
- Các loại plugin: `tool-group`, `team`, `provider`, `skill`, `hook`, `workflow`.
- Plugin có manifest lỗi bị bỏ qua kèm cảnh báo; lõi vẫn chạy bình thường.

### 4.5 Scheduler `[ĐỀ XUẤT]`

- Job ở trạng thái `ready` khi mọi phụ thuộc đã `succeeded`.
- Giới hạn số job chạy đồng thời theo ba mức: toàn cục, theo provider, theo team (OQ-14).
- Job có hiệu ứng ghi chỉ chạy song song khi có worktree riêng và tập file sở hữu không giao nhau (`multi-agent.md`).

### 4.6 Budget manager `[ĐỀ XUẤT]`

- Theo dõi: token vào/ra, chi phí ước tính, thời gian thực, số lượt.
- Job cha cấp phần ngân sách cho job con; tổng phần của các con không vượt phần còn lại của cha.
- Phát event cảnh báo ở 80%; hết ngân sách thì dừng job.

### 4.7 Hook Bus `[ĐỀ XUẤT]`

- Các điểm hook: `pre_tool_call` (có thể chặn), `post_tool_call`, `job_started`, `job_finished`, `session_end`.
- Hook là lệnh ngoài hoặc plugin Python, có timeout.
- Lỗi của hook không làm sập job, trừ hook được cấu hình là bắt buộc.

## 5. Interfaces

- **Client → Runtime (qua HTTP API, ADR-022):** `start_session`, `submit(request, options)`, `approve` / `deny(request_id, reason)`, `cancel(job_id)`, `resume(session_id)`, `status()`, `subscribe_events()`.
  - Tập thao tác này độc lập với transport. Lớp HTTP chỉ ánh xạ thao tác sang endpoint; CLI sau này dùng lại đúng tập này.
  - Ánh xạ endpoint, xác thực và cách stream event: ADR-024; đặc tả chi tiết ở `design/http-api.md` (viết ở Step 003 của `docs/dev/`).
  - `status()` trả cả provider và model đang dùng (ADR-023).
- **Runtime → Core:** `run(job, agent_spec, handle)`.
- **`RuntimeHandle`:** `emit`, `request_approval`, `spawn_child`, `budget_remaining`.

## 6. Dependencies

Agent Core, Planning Engine, Execution Engine, các registry, filesystem cho state.

## 7. Data Flow

- **Chạy bình thường:** yêu cầu → event `request_received` → job gốc → scheduler → Core → event → client nhận qua HTTP API.
- **Resume:** đọc event log → dựng lại cây job → job đang `running` dở dang được đưa về `ready` từ lượt cuối cùng.

## 8. Failure Handling

| Tình huống | Xử lý |
|---|---|
| Crash khi một tool call có hiệu ứng chưa có kết quả | Đánh dấu `unknown`. Agent được yêu cầu kiểm tra lại trạng thái; không tự chạy lại lệnh |
| Plugin không khởi động được | Group bị đánh dấu `unavailable` trong phiên; model nhận ToolResult lỗi |
| Không ghi được event | Dừng session an toàn |

## 9. Security Considerations

- Thư mục plugin là ranh giới tin cậy (OQ-15).
- Cấu hình và state (event log, artifact, log, cache, memory theo OQ-10) nằm trong `~/.shiro/`, không nằm trong repo đích, nên không cần thêm gì vào `.gitignore` của repo (ADR-025). Ngoại lệ do git quản lý: ref checkpoint và metadata worktree trong `.git` của repo. Secrets được lọc trước khi ghi.
- Yêu cầu phê duyệt không bao giờ tự động "đồng ý" khi hết thời gian chờ.

## 10. Implementation Considerations

- Event schema là API nội bộ quan trọng nhất: cần đánh version ngay từ đầu.
- Mô hình đồng thời: asyncio phù hợp với tải I/O (gọi API, chạy process). `[ĐỀ XUẤT]`
- Không dùng trạng thái toàn cục; mọi thứ đi qua session.
- Session nhận tin theo ba kiểu: `followup` (chạy ở lượt sau), `steer` (nhận ở ranh giới bước kế tiếp của job đang chạy), `inject` (thêm context, không đánh thức session đang rỗi). Mỗi tin được ghi event trước khi model thấy `[THỐNG NHẤT · ADR-034]`.
- Event có cờ `ignorable`: reader gặp loại event lạ có cờ thì bỏ qua, không có thì từ chối đọc. Event log có version định dạng; đổi không tương thích thì tạo file thế hệ mới, không sửa file cũ. Khôi phục sau crash ghi thêm event đóng `interrupted`, không xoá event nào `[THỐNG NHẤT · ADR-034]`.
- Tin gửi cho session có `message_id` do client đặt: gửi lại cùng id là idempotent; tin chưa giao huỷ được; mục điều khiển giữ thứ tự, `steer` gửi sau không được giao trước nó `[THỐNG NHẤT · ADR-038]`.
- `cancel` dừng hợp tác trước, sau `runtime.cancel_grace_s` (mặc định 5 giây) mới dừng cứng cây process. Resume đếm số lần cho cùng một lượt; quá `runtime.max_resume_per_turn` (mặc định 3) thì job `blocked` với lý do `resume_limit` `[THỐNG NHẤT · ADR-038]`.
- HTTP API có `openapi.json` sinh từ định nghĩa route, commit trong repo; test báo lỗi khi file lệch với code, để giao diện dùng chung một hợp đồng `[THỐNG NHẤT · ADR-038]`.
- Plugin loader nạp mọi loại plugin của ADR-035 từ thư mục đi kèm và `plugins.dirs`. Mỗi plugin là một thư mục có `manifest.json` (`kind`, `name`, `version`, `shiro_api`, `enabled_by_default`, `depends_on`); `plugins.enabled` và `plugins.disabled` (tên dạng `<kind>:<name>`, ví dụ `team:analysis`) ghi đè giá trị mặc định. Danh sách plugin cố định trong một session `[THỐNG NHẤT · ADR-035]`.

## 11. Open Questions

OQ-08, OQ-12, OQ-14, OQ-15. (Đã đóng: OQ-25 bằng ADR-024, OQ-18 bằng ADR-029, OQ-09 bằng ADR-031.)