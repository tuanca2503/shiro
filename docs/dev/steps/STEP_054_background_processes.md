# Step 054 – Quản lý process nền

> **Giai đoạn:** B — Plugin hoá và nhóm công việc · **Khối:** P3 — Tool System & Skills · **Phân loại:** Important · **Ánh xạ:** [tool-system](../../architecture/tool-system.md) §4.6 (`shell`); [execution-engine](../../architecture/execution-engine.md) §4.4, §5, §8; ADR-026 (đóng OQ-04); ADR-034; ADR-036; ADR-038
> **Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Agent chạy được process sống lâu (dev server, watcher) bằng `shell.start_background`, đọc output tăng dần bằng `shell.read_output(handle, since)` và dừng bằng `shell.stop(handle)`. Số process nền mỗi job có giới hạn. Mọi process nền tự dừng khi job kết thúc, bị huỷ, hoặc khi Shiro crash (Job Object). Sau resume, process nền không được khởi động lại mà được đánh dấu `stopped`.

## 2. Description

[execution-engine](../../architecture/execution-engine.md) §4.4: process nền đăng ký với engine, đọc output tăng dần, tự dừng khi job kết thúc; §5 có sẵn interface `start_background`, `read_output(handle, since)`, `stop(handle)`. [tool-system](../../architecture/tool-system.md) §4.6 đặt ba tool này trong group `shell`, cùng shell profile với `shell.run` (ADR-026: mặc định `powershell` chạy `powershell.exe` 5.1, `git_bash` tuỳ chọn).

Process sống lâu dùng API `spawn(...)` của process runner (Step 028): process nằm trong Job Object, đọc output tăng dần, `terminate`, tự kill khi handle bị đóng. Runtime MCP (Step 049) dùng cùng API ([ISSUES I-23](../ISSUES.md#i-23)).

Mỗi process nền là một handle `spawn` riêng (một Job Object): `stop` kill đúng cây của process đó; Shiro chết thì handle bị đóng và Windows kill cả cây.

**Trong phạm vi:**
- `BackgroundManager` trong `python/execution/background.py`: handle, buffer vòng, log đầy đủ thành artifact, giới hạn số process, dừng theo job/session.
- Ba tool trong group `shell`, khai báo trong manifest của group (Step 047).
- Nối với Runtime: dừng khi job vào trạng thái cuối, khi huỷ, khi session đóng; đánh dấu `stopped` khi resume.
- Event `background_started`, `background_stopped`.

**Ngoài phạm vi:**
- Chạy browser và kiểm thử UI cùng dev server: [Step 082](STEP_082_tools_browser.md).
- Chờ cổng mạng sẵn sàng, quản lý xung đột cổng: không làm ở Step này.
- Cô lập process thật (sandbox): [Step 087](STEP_087_sandbox_windows.md).

## 3. Tasks

1. Khởi động process bằng API `spawn(...)` của runner (Step 028): stdin là NUL, đọc stdout/stderr tăng dần, mỗi process một Job Object; env (`child_env`, Step 017), redaction và event do runner áp. Lệnh được bọc theo shell profile của session giống `shell.run` (Step 034). Nếu API thiếu một lựa chọn cần cho Step này, đề xuất bổ sung vào Step 028, không tự spawn process.
2. Trong `python/execution/background.py`, hiện thực `BackgroundManager` (một instance mỗi session) với interface ở mục 4. Id handle `bg_0001`, tăng dần trong session, sinh bằng `IdGenerator` (Step 016).
3. Đọc output: hai task asyncio đọc stdout và stderr, giải mã tăng dần bằng module encoding của Step 028 (UTF-8, fallback code page OEM/ANSI), gom theo dòng (hoặc 4 KiB nếu không có xuống dòng) rồi chạy `Redactor.redact` (Step 017) trước khi ghi vào:
   - buffer vòng trong bộ nhớ (mặc định 1 MiB mỗi process);
   - file log nối tiếp `~/.shiro/sessions/<id>/tmp/<handle>.log` (thư mục session trong `~/.shiro/` theo ADR-025 và bố cục của Step 019), đăng ký thành artifact khi process dừng.
   Offset `since` tính theo ký tự trên luồng đã gộp và đã redact.
4. `read_output(handle, since, max_chars)`: trả phần mới từ `since`, tối đa `max_chars` (mặc định 8.000); nếu `since` nhỏ hơn đầu buffer vòng thì trả `dropped` > 0 và hint đọc artifact (hoặc file log khi process còn chạy) theo dải dòng. Handle không thuộc job đang gọi → `invalid_arguments`.
5. `stop(handle)`: gọi `terminate` của handle `spawn` (kill cả cây qua Job Object, Step 028), chờ tối đa 5 s cho process thoát; đóng log, `ArtifactStore.put` file log, xoá file tạm; trả `{exit_code, output_ref}`. Process tự thoát trước đó → ghi `exit_code`, `running: false`, phát event.
6. Giới hạn: `background.max_per_job` (mặc định 3) và `background.max_per_session` (mặc định 6) trong config `[ĐỀ XUẤT]`; vượt → `ToolResult` `execution_failed` với hint dừng bớt handle.
7. Thêm 3 tool vào manifest của group `shell` (`python/plugins/tool_group/shell/`, Step 047), có schema và ví dụ:
   - `shell.start_background(command, cwd?)` effects `[exec]` → `{handle, pid}`; Gate kiểm mẫu destructive trên `command` như `shell.run`.
   - `shell.read_output(handle, since?, max_chars?)` effects `[read]`.
   - `shell.stop(handle)` effects `[exec]` `[ĐỀ XUẤT]`.
   - Mô tả nêu shell profile đang dùng (với `powershell` 5.1: không có `&&`/`||`, dùng `;` và `if ($?) { … }`) và việc process bị dừng khi job kết thúc.
8. Nối với Runtime (Step 038): khi job vào trạng thái cuối (`succeeded`, `failed`, `cancelled`, `escalated`) gọi `stop_job(job, reason)`; khi huỷ job, dừng process nền cùng lúc với process của runner; khi session đóng gọi `stop_all()`. Job ở `blocked` giữ process nền (vẫn tính vào giới hạn) `[ĐỀ XUẤT]`.
9. Event `background_started{handle, job, pid, command (đã redact)}` và `background_stopped{handle, reason: stopped | job_finished | cancelled | exited | resumed, exit_code, output_ref}`. Nếu contracts v1 chưa có hai loại event này, đề xuất bổ sung contracts §9 (tăng `schema`) trước khi code; đề xuất đã ghi ở [ISSUES I-23](../ISSUES.md#i-23) để Step 010 chốt.
10. Resume (`python/runtime/resume.py` của Step 039): handle có `background_started` mà chưa có `background_stopped` → phát `background_stopped{reason: "resumed"}`, đăng ký file log còn lại (nếu có) thành artifact, không spawn lại. `read_output` trên handle đó trả `running: false` và hint chạy lại `start_background`.
11. Viết `python/tests/fixtures/dev_server_fake.py` (chỉ stdlib): in `listening on <port>` rồi một dòng mỗi 100 ms; tuỳ chọn tạo process con, thoát sau N dòng với exit code cho trước, in chuỗi canary, in một khối 5 MiB, `dump_env` (ghi tên và giá trị env nhận được vào file do test chỉ định).
12. Cập nhật execution-engine §4.4, §5 và tool-system §4.6 theo hành vi đã làm; viết test theo mục 8.
13. Theo ADR-034, đặt giới hạn mặc định `[ĐỀ XUẤT]`: tối đa 10 process nền mỗi session (`execution.background.max_per_session`); giữ 256 KiB output gần nhất khi đang chạy và 16 KiB sau khi kết thúc, phần còn lại vào artifact; người xem đọc theo offset, không làm lệch vị trí đọc của model; process của session bị dừng khi session đóng.
14. Theo ADR-038: `shell.run` hết `timeout_s` mà lệnh còn chạy thì chuyển lệnh thành process nền thay vì dừng: giữ Job Object, đăng ký handle như `start_background`, `ToolResult` trả output tới lúc đó, `handle` và câu báo đã chuyển nền. Khi process đó kết thúc, Runtime chèn một tin `followup` có mã thoát và phần cuối output vào job, đánh thức job nếu đang chờ. Mô tả của `shell.run` và `start_background` dặn model không gọi `read_output` liên tục để chờ. Process chuyển nền tính vào giới hạn số process nền của job; đã đủ giới hạn thì dừng lệnh như Step 034.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True, slots=True)
class BackgroundHandle:
    id: str                    # "bg_0001"
    job: str
    pid: int
    command: str               # đã redact

@dataclass(frozen=True, slots=True)
class OutputChunk:
    text: str
    next: int                  # offset cho lần đọc sau
    dropped: int               # số ký tự trước `since` đã rời buffer vòng
    running: bool
    exit_code: int | None

class BackgroundManager:
    async def start(self, job: str, command: str, cwd: Path, env: Mapping[str, str],
                    *, profile: ShellProfile) -> BackgroundHandle: ...
    def read_output(self, handle_id: str, job: str, since: int = 0,
                    max_chars: int = 8000) -> OutputChunk: ...
    async def stop(self, handle_id: str, job: str, *, reason: str = "stopped") -> StopResult: ...
    async def stop_job(self, job: str, *, reason: str) -> list[StopResult]: ...
    async def stop_all(self, *, reason: str) -> None: ...
```

**Hành vi:**
- Đọc liên tiếp bằng `next` không lặp và không thiếu: nối các `text` bằng đúng log đã redact.
- stdin của process nền là NUL. `cwd` phải nằm trong `workspace_root` (workspace API của Step 029). Env theo `child_env` (Step 017): key provider và token của HTTP API không bao giờ có trong env của process nền.
- Không có trạng thái toàn cục; mỗi session một manager.

**Xử lý lỗi:**
- Spawn lỗi (lệnh không tồn tại) → `execution_failed` kèm output đã có. Handle lạ → `invalid_arguments`. `stop` trên handle đã dừng → trả kết quả cũ, không lỗi (idempotent).
- Lỗi khi đọc pipe hoặc ghi log không làm crash session: process bị dừng, `background_stopped{reason: "exited"}` kèm lý do.

**Bảo mật:**
- `start_background` đi qua Gate như `shell.run` (effects `exec`, denylist, bảng chế độ; chế độ `plan` → `deny`).
- Output được redact trước khi vào buffer, file log, artifact, event và context.
- Process nền là process cục bộ nên gọi được HTTP API của Shiro, nhưng mọi endpoint bắt buộc token và token không có trong env của process nền (allowlist của Step 017 luôn loại), nên process không tự duyệt được hành động đang chờ ([ISSUES I-21](../ISSUES.md#i-21)).

**Giới hạn và hiệu năng** (cấu hình được):
- Buffer vòng 1 MiB mỗi process; file log tối đa theo giới hạn artifact của Step 019 (vượt thì cắt đầu log và ghi chú `truncated`).
- Process nền bị dừng trong ≤5 s sau khi job kết thúc hoặc bị huỷ.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 028 – Process runner trên Windows (P2-09 phần 1)](STEP_028_process_runner_windows.md): API `spawn(...)` cho process sống lâu (Job Object, đọc output tăng dần, `terminate`, tự kill khi đóng handle), giải mã output, shell profile.
- [Step 034 – Tool shell.run (P2-10 phần)](STEP_034_tools_shell_run.md): group `shell`, cách bọc lệnh theo profile, kiểm destructive qua Gate.
- [Step 038 – Agent Runtime v0: session, job và phê duyệt](STEP_038_agent_runtime_v0.md): state machine job, huỷ, đóng session để dừng process nền.
- [Step 047 – Plugin loader và validate manifest (P3-01)](STEP_047_plugin_loader.md): manifest của group `shell` trong `python/plugins/tool_group/shell/` để khai báo 3 tool mới.

**Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md).

**Quyết định cần có:** ADR-026 (shell profile: `powershell.exe` 5.1 mặc định, `git_bash` tuỳ chọn); loại event `background_started`/`background_stopped` trong contracts §9.

**Công cụ / môi trường:** Windows; Python chạy dev server giả; không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/execution/background.py` | `BackgroundManager`, buffer vòng, log thành artifact |
| Manifest | `python/plugins/tool_group/shell/` | `start_background`, `read_output`, `stop` |
| Module | `python/runtime/` (session, jobs, resume) | Dừng process nền theo vòng đời job/session; đánh dấu `stopped` khi resume |
| Fixture | `python/tests/fixtures/dev_server_fake.py` | Dev server giả |
| Test | `python/tests/integration/execution/test_background.py`, `python/tests/unit/execution/test_background_buffer.py` | Integration với process thật, unit buffer/offset |
| Tài liệu | `docs/architecture/execution-engine.md` §4.4, §5 | Hành vi đã làm |

## 7. Acceptance Criteria

- [ ] AC1. `start_background` dev server giả → trong 5 s `read_output(since=0)` có dòng `listening`; 10 lần đọc tiếp theo bằng `next` không có dòng lặp, nối lại bằng đúng log; `stop` → PID của server và PID process con không còn chạy (kiểm bằng `OpenProcess` + `GetExitCodeProcess` như AC1 của Step 028).
- [ ] AC2. Kịch bản ScriptedProvider: job chạy `start_background` rồi `finish` → trong 5 s sau khi job `succeeded` không còn PID nào của dev server; có event `background_stopped{reason: "job_finished"}` kèm `output_ref`.
- [ ] AC3. Huỷ job khi dev server đang chạy → process dừng trong 5 s, `reason: "cancelled"`.
- [ ] AC4. Chạy `BackgroundManager` trong một process Python con, khởi động dev server, rồi kill process con bằng `TerminateProcess` → trong 5 s PID của dev server không còn chạy.
- [ ] AC5. Với `max_per_job: 3`, lần `start_background` thứ 4 trong cùng job → `execution_failed` có hint; job khác trong session vẫn start được.
- [ ] AC6. Dev server in 5 MiB với buffer 1 MiB → `read_output(since=0)` có `dropped > 0` và hint; sau `stop`, sha256 của artifact log bằng sha256 của nội dung mong đợi (sau redaction).
- [ ] AC7. Chuỗi canary do dev server in ra không xuất hiện trong kết quả `read_output`, artifact log, event log. Với token HTTP API giả đặt trong env của Shiro (đăng ký là secret như Step 017), env mà dev server ghi thô ra file (chế độ `dump_env`, không qua Redactor) không có tên lẫn giá trị của token.
- [ ] AC8. Event log có `background_started` mà không có `background_stopped` → sau `resume`, có `background_stopped{reason: "resumed"}`, `read_output` trả `running: false` kèm hint, bộ đếm spawn = 0.
- [ ] AC9. Job B gọi `read_output`/`stop` với handle của job A → `invalid_arguments`. `start_background` với lệnh khớp mẫu destructive → Gate trả `ask` (chế độ `ask`) và `deny` (chế độ `plan`).
- [ ] AC10. `python -m pytest python/tests/integration/execution/test_background.py python/tests/unit/execution -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC11. Process nền thứ 11 trong một session bị từ chối với lỗi rõ; output vượt 256 KiB vẫn đọc đủ qua artifact; hai người đọc ở hai offset không ảnh hưởng nhau; đóng session thì không còn process nền nào (ADR-034).
- [ ] AC12. `shell.run` một lệnh ngủ 5 giây với `timeout_s=1` → kết quả có `handle`, process còn sống; lệnh xong thì job nhận tin có mã thoát và phần cuối output; khi đã đủ số process nền → lệnh bị dừng như Step 034 (ADR-038).

## 8. Testing

- **Unit:** buffer vòng và offset (`since` trước đầu buffer, đúng biên, vượt cuối); gom dòng và redaction qua biên chunk; giới hạn số process; quyền sở hữu handle; `stop` idempotent.
- **Integration (process thật):** AC1–AC8 với dev server giả; process tự thoát với exit code khác 0; dev server không tự thoát sau `stop` vẫn bị kill cả cây trong 5 s.
- **Lệnh:** `python -m pytest python/tests/integration/execution/test_background.py python/tests/unit/execution -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** gửi việc để agent chạy một dev server thật (ví dụ `dotnet watch` trên repo mẫu), đọc log, kết thúc job, xác nhận bằng Task Manager không còn process.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 13 và AC11 (giới hạn mặc định cho process nền) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn B, khối P3 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 14 và AC12 (hết timeout thì chuyển nền) |
