# Step 028 – Process runner trên Windows (P2-09 phần 1)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-09; [execution-engine](../../architecture/execution-engine.md) §3, §4.4, §8; ADR-022; ADR-026 (đóng OQ-04); ADR-036
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Shiro chạy được process trên Windows một cách có kiểm soát: lệnh ngắn qua shell profile đã cấu hình, với timeout, huỷ được, kill được cả cây bằng Job Object, giới hạn output, decode đúng encoding, phát hiện lệnh chờ nhập từ bàn phím; và process sống lâu (MCP server, dev server) qua `spawn`, đọc output tăng dần, tự bị kill khi đóng handle. Output đầy đủ thành artifact, caller nhận bản rút gọn, lệnh (đã che secret) vào event log. Process con không nhận key provider của Shiro trừ biến được người dùng cấu hình rõ, và không bao giờ nhận token của HTTP API. Step 029, 033, 034, 035, 049, 054 và 087 chạy process qua runner này.

## 2. Description

**Theo ADR-036:** Step 007 (nghiên cứu bảo mật Windows) ở giai đoạn C; giới hạn Job Object dùng mặc định thận trọng, Step 007 xác nhận sau.

[execution-engine](../../architecture/execution-engine.md) §4.4: lõi trừu tượng hoá shell thành "shell profile"; mọi lời gọi phụ thuộc OS (spawn, kill cây process, encoding, đường dẫn) nằm trong `platforms/windows/` (ADR-022); mỗi lệnh ghi `cwd`, env theo allowlist, timeout, giới hạn output, mã thoát, thời gian chạy; process nền đọc output tăng dần và tự dừng khi job kết thúc. §8: timeout → kill cả cây, trả output một phần; lệnh chờ nhập → kill, báo `interactive_prompt_detected`. §10: kill cây process trên Windows cần Job Object; chuẩn hoá encoding (UTF-8 và code page); ghi lệnh đầy đủ vào event log.

Shell theo ADR-026 (đóng OQ-04 ở [Step 002](STEP_002_owner_decisions.md)): profile `powershell` là mặc định và chạy `powershell.exe` 5.1 có sẵn trên Windows, không phải cài thêm gì, Shiro không yêu cầu `pwsh` 7; `git_bash` là profile tuỳ chọn (tên profile theo quy ước `[a-z0-9_]` của contracts, giống Step 030, 034, 041); mô tả của tool `shell` nêu rõ shell đang dùng ([tool-system](../../architecture/tool-system.md) §4.6). Đường dẫn executable vẫn ghi đè được trong cấu hình người dùng (`execution.shell.executables.<profile>`, Step 018) cho máy đặc biệt. Hai đặc điểm của PowerShell 5.1 mà Step này phải xử lý: output mặc định không phải UTF-8, nên runner đặt `[Console]::OutputEncoding` và `$OutputEncoding` về UTF-8 trước khi chạy lệnh; và 5.1 không có `&&`, `||`, toán tử ba ngôi, `??`, nên mô tả profile nhắc model dùng `;` và `if ($?) { … }`. Đặc thù Windows và mẫu lệnh lấy từ [Step 007](STEP_007_research_security_windows.md).

Sandbox giai đoạn đầu theo ADR-026 ([security](../../architecture/security.md) §4.8): xin phép trước lệnh (Permission Gate, Step 030) + Job Object (giới hạn tài nguyên, kill cả cây). **Đây không phải cô lập thật**: process con chạy với quyền của người dùng, đọc ghi được mọi thứ người dùng đọc ghi được và gọi được mạng. Process con gọi HTTP API cục bộ sẽ bị từ chối vì thiếu token (token bắt buộc theo ADR-024, không bao giờ nằm trong env của process con — [ISSUES I-21](../ISSUES.md#i-21)); rủi ro còn lại là process cùng user cố ý đọc file hoặc bộ nhớ của server. Restricted token hoặc tài khoản riêng để [Step 087](STEP_087_sandbox_windows.md).

Phân lớp: `python/platforms/` (L1) chỉ có cơ chế (spawn, Job Object, decode), không có chính sách; `python/execution/runner.py` (L2) áp chính sách (lọc env bằng `child_env` của Step 017, redaction, giới hạn, artifact, event). Platform không import security vì hai package cùng lớp.

**Trong phạm vi:**
- Interface nền tảng `python/platforms/base.py`; hiện thực Windows: spawn treo + Job Object (ctypes), decode output, shell profile.
- `ProcessRunner.run` (lệnh qua shell, có artifact và event), `run_argv` (argv cố định cho lệnh nội bộ như git), `spawn` (process sống lâu, trả `ProcessHandle`).
- Timeout, huỷ, kill cây, giới hạn output, excerpt, phát hiện chờ nhập, env đã lọc.

**Ngoài phạm vi:**
- Tool process nền (`shell.start_background`, `read_output`, `stop`) và giới hạn số process mỗi job: [Step 054](STEP_054_background_processes.md). Client MCP qua stdio: [Step 049](STEP_049_mcp_runtime.md). Hai Step này dùng `spawn` của Step này, không tự viết hàm spawn khác.
- Tool `shell.run` và mô tả tool: [Step 034](STEP_034_tools_shell_run.md). Quyết định quyền: [Step 030](STEP_030_permission_gate.md). Đường dẫn và workspace: [Step 029](STEP_029_workspace_path_checkpoint.md). Cô lập thật: [Step 087](STEP_087_sandbox_windows.md).

## 3. Tasks

1. `python/platforms/base.py`: Protocol `Platform`, `SpawnedProcess`, dataclass `ShellProfile`, `DecodedText`; `get_platform()` trả `WindowsPlatform` khi `sys.platform == "win32"`, ngược lại ném `UnsupportedPlatformError` (ADR-022).
2. `python/platforms/windows/jobobject.py` (ctypes, không thêm dependency): `CreateJobObjectW`; `SetInformationJobObject` với `JOBOBJECT_EXTENDED_LIMIT_INFORMATION`, cờ `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE` và `JOB_OBJECT_LIMIT_DIE_ON_UNHANDLED_EXCEPTION` (tránh hộp thoại lỗi treo process); `AssignProcessToJobObject`; `TerminateJobObject`; đóng handle. Mỗi lời gọi kiểm giá trị trả và đổi lỗi thành `OSError` có `GetLastError`.
3. `python/platforms/windows/process.py`, `spawn(argv, cwd, env, stdin)`:
   - `asyncio.create_subprocess_exec` (event loop Proactor, mặc định trên Windows; loop khác → `RuntimeError` rõ ràng) với `creationflags = CREATE_SUSPENDED | CREATE_NEW_PROCESS_GROUP | CREATE_NO_WINDOW`; mỗi process một Job Object riêng.
   - Gán process vào Job Object khi còn bị treo, rồi resume thread chính (`CreateToolhelp32Snapshot` + `Thread32First`/`Thread32Next` + `OpenThread` + `ResumeThread`), để process không kịp sinh process cháu trước khi vào job. Resume thất bại → `TerminateJobObject` và ném lỗi.
   - `stdin`: `"null"` → NUL; `"pipe"` → pipe giữ mở cho caller ghi; `bytes` → ghi rồi đóng (dùng cho `run_argv`).
   - `kill_tree()` = `TerminateJobObject(job, 1)`; `close()` đóng handle job (cờ KILL_ON_JOB_CLOSE kill nốt process còn lại, kể cả khi Shiro chết).
4. `python/platforms/windows/encoding.py`: `decode_output(data) -> DecodedText` (BOM UTF-8/UTF-16; UTF-8 strict; code page OEM `GetOEMCP` strict; code page ANSI `GetACP` strict; cuối cùng UTF-8 `errors="replace"`, `lossy=True`; trả tên encoding đã dùng) và `IncrementalDecoder` cho output đọc tăng dần (UTF-8 tăng dần, không vỡ ký tự ở ranh giới chunk; gặp byte không hợp lệ thì chuyển sang code page OEM cho phần còn lại của stream và ghi lại encoding).
5. `python/platforms/windows/shell.py`, profile:
   - `powershell` (mặc định, ADR-026): executable mặc định là `powershell.exe` 5.1 tìm qua `%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe`, ghi đè được bằng `execution.shell.executables.powershell`; argv `[exe, "-NoLogo", "-NoProfile", "-NonInteractive", "-EncodedCommand", <base64 UTF-16LE của prelude + lệnh>]`. `-EncodedCommand` tránh lỗi quoting của dòng lệnh Windows.
   - Prelude UTF-8 cho PowerShell 5.1 (bắt buộc, vì output của 5.1 mặc định theo code page OEM): `$enc = New-Object System.Text.UTF8Encoding $false; [Console]::OutputEncoding = $enc; $OutputEncoding = $enc;` đặt trước lệnh của người dùng trong cùng chuỗi `-EncodedCommand`. Hằng `POWERSHELL_UTF8_PRELUDE` để test kiểm được. Runner không dịch cú pháp: lệnh dùng `&&`/`||` thất bại đúng như khi chạy trực tiếp trên 5.1.
   - `git_bash` (tuỳ chọn): `bash.exe` của Git for Windows, tìm từ cấu hình hoặc từ thư mục cài git (`<git>\bin\bash.exe`); không bao giờ dùng `C:\Windows\System32\bash.exe` (WSL, ngoài phạm vi ADR-022). argv `[bash, "--noprofile", "--norc", "-c", lệnh]`.
   - Profile không được bật trong cấu hình, hoặc executable không tồn tại → `ShellUnavailableError` nêu profile và đường dẫn đã thử.
   - `describe()` trả chuỗi như `"PowerShell 5.1 (powershell.exe). Không có && và ||: nối lệnh bằng ; và kiểm kết quả bằng if ($?) { ... }"`, đọc version (`$PSVersionTable.PSVersion`) một lần lúc khởi động, để Step 034 đưa vào mô tả tool (ADR-026).
6. Env cho mọi process (`run`, `run_argv`, `spawn`): `child_env(os.environ, allowlist, redactor=..., deny_names=secrets.referenced_names(), pass_through=..., overrides=...)` (Step 017), với `overrides` gồm `env` của caller và giá trị bắt buộc `PYTHONIOENCODING=utf-8`, `PYTHONUTF8=1`, `GIT_TERMINAL_PROMPT=0`, `GCM_INTERACTIVE=never`. Theo [execution-engine](../../architecture/execution-engine.md) §9: key provider của Shiro bị loại theo mặc định; `pass_through` chỉ lấy từ `security.env_pass_through` của cấu hình người dùng ở phía agent (ADR-025; Runtime truyền vào khi dựng runner), không nhận từ tham số của tool hay manifest plugin; token của HTTP API đăng ký với `exportable=False` nên không bao giờ tới process con, dù cấu hình thế nào.
7. `python/execution/runner.py`, `ProcessRunner.run(command, cwd, env, timeout, limits, *, job=None) -> ExecResult` theo mục 4:
   - Kiểm `cwd` tồn tại và là thư mục (`cwd` đã được Step 029 phân giải khi gọi từ tool).
   - Đọc stdout và stderr đồng thời; giữ tối đa `limits.max_capture_bytes` mỗi stream, phần vượt vẫn được đọc rồi bỏ (để process không treo vì pipe đầy), đánh dấu `truncated`; tổng vượt `limits.kill_on_output_bytes` → kill cây, `termination="output_limit"`.
   - Timeout → kill cây, `termination="timeout"`, `timed_out=True`, giữ output đã nhận. Task asyncio bị cancel → kill cây trong ≤ 2 giây, lưu output một phần, phát event với `termination="cancelled"`, rồi ném lại `CancelledError`.
   - Process chính thoát mà pipe chưa đóng (process cháu giữ pipe) → chờ tối đa `limits.drain_grace_s`, sau đó `TerminateJobObject`.
8. Phát hiện chờ nhập (chỉ cho `run`): khi không có byte mới trong `limits.idle_prompt_s` giây, process còn sống và đoạn cuối output (dòng cuối chưa xuống dòng, hoặc 200 ký tự cuối) khớp `PROMPT_PATTERNS` `[ĐỀ XUẤT, bổ sung theo Step 007]`: `\[y/n\]`, `\(y/n\)`, `\[Y\] Yes`, `\(yes/no\)`, `password\s*:`, `passphrase`, `press any key`, `are you sure`, `username for`, `continue\?` (không phân biệt hoa thường) → kill cây, `termination="interactive_prompt"`, mã lỗi `interactive_prompt_detected`. Im lặng mà không khớp mẫu thì chỉ timeout mới dừng.
9. Output của `run`: decode (Task 4), lưu văn bản đầy đủ mỗi stream bằng `ArtifactStore.put(text, kind="stdout"|"stderr", source="process", job=job, ext="log")` (Step 019; redaction chạy trong store); stream rỗng thì không tạo artifact. Excerpt: `excerpt_head_lines` dòng đầu, `excerpt_tail_lines` dòng cuối, tối đa `excerpt_error_lines` dòng ở giữa khớp `ERROR_LINE_PATTERNS` (`error`, `exception`, `traceback`, `failed`, `fatal:`, `error CS\d+`, `ORA-\d+`) kèm số dòng; đánh dấu phần bị lược (`[... N dòng ...]`); cắt còn `excerpt_max_chars`; chạy `Redactor.redact` trước khi trả.
10. `run_argv(argv, cwd, *, timeout, input=None, env=None, max_output_bytes=64 MiB) -> CaptureResult`: không qua shell, cùng Job Object, timeout, env đã lọc; trả bytes thô; không tạo artifact và không phát event (caller như Step 029 ghi event ở mức thao tác). Vượt `max_output_bytes` → kill, lỗi rõ.
11. `spawn(...) -> ProcessHandle` cho process sống lâu (dùng chung cho Step 049 và 054):
    - Đúng một trong `argv` (không qua shell, ví dụ MCP server) hoặc `command` (qua shell profile, ví dụ dev server); `stdin` là `"null"` hoặc `"pipe"`; `stdout` là `"buffered"` hoặc `"raw"`.
    - `buffered`: hai task asyncio đọc stdout và stderr, decode bằng `IncrementalDecoder`, che bằng `Redactor.stream()` (Step 017) theo từng stream, rồi nối theo thứ tự đến vào bộ đệm vòng `buffer_chars` (offset là số ký tự tuyệt đối từ đầu) và vào file log tạm trong thư mục session `~/.shiro/sessions/<id>/` (ADR-025; không ghi gì vào repo đích; đầy đủ, tối đa `max_capture_bytes`). `read_output(since, max_chars)` trả phần mới từ `since`, `next`, `dropped` (số ký tự đã rơi khỏi bộ đệm khi `since` quá cũ), `running`, `exit_code`.
    - `raw`: caller đọc stdout bằng `read_line()` (bytes, dành cho giao thức như JSON-RPC của MCP) và tự che phần đưa ra ngoài; stderr vẫn đi đường `buffered`.
    - `write(data)` / `close_stdin()` khi `stdin="pipe"`; `wait(timeout)`; `terminate()` kill cả cây bằng `TerminateJobObject` và trả mã thoát.
    - `close()` idempotent: `terminate()` nếu còn chạy, đóng handle Job Object, flush `StreamRedactor`, lưu file log thành artifact (`kind="process_log"`) và xoá file tạm, trả `SpawnResult{exit_code, termination, duration, output_ref}`. `async with` gọi `close()` khi thoát; `ProcessRunner.aclose()` đóng mọi handle còn mở; Shiro chết thì Windows kill cả cây nhờ KILL_ON_JOB_CLOSE.
    - Không áp phát hiện chờ nhập và timeout tổng (process sống lâu là chủ đích); caller tự quyết thời gian sống.
12. Event: mỗi lần `run` phát đúng một event khi kết thúc; mỗi `spawn` phát một event khi khởi động và một khi kết thúc `[ĐỀ XUẤT]`. Payload: `command` hoặc `argv` (đã che), `shell`, `cwd`, `pid`, và khi kết thúc `exit_code`, `termination`, `duration_s`, tham chiếu artifact, `truncated`, `encoding`; gửi qua `EventSink` (Step 016). Dùng loại event của contracts v1; nếu chưa có loại phù hợp, đề xuất bổ sung contracts (tăng `schema`) trước khi code, không tự thêm loại event.
13. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True, slots=True)
class ExecLimits:
    max_capture_bytes: int = 50 * 2**20       # mỗi stream; khớp giới hạn artifact của Step 019
    kill_on_output_bytes: int = 200 * 2**20
    excerpt_max_chars: int = 8000
    excerpt_head_lines: int = 40
    excerpt_tail_lines: int = 80
    excerpt_error_lines: int = 40
    idle_prompt_s: float = 10.0
    drain_grace_s: float = 2.0

@dataclass(frozen=True, slots=True)
class ExecResult:                              # execution-engine §5, thêm 4 trường cuối
    exit_code: int | None                      # None khi bị kill
    excerpt: str
    stdout_ref: ArtifactRef | None
    stderr_ref: ArtifactRef | None
    duration: float                            # giây
    timed_out: bool
    termination: Literal["exited", "timeout", "cancelled", "interactive_prompt", "output_limit"]
    truncated: bool
    encoding: str
    shell: str

class ProcessRunner:
    def __init__(self, *, platform: Platform, artifacts: ArtifactStore, events: EventSink,
                 redactor: Redactor, secrets: SecretStore, env_allowlist: Iterable[str],
                 env_pass_through: Iterable[str] = (),      # security.env_pass_through của người dùng
                 shell: str, clock: Clock, session_dir: Path) -> None: ...
    async def run(self, command: str, cwd: Path, env: Mapping[str, str] | None, timeout: float,
                  limits: ExecLimits = ExecLimits(), *, job: str | None = None) -> ExecResult: ...
    async def run_argv(self, argv: Sequence[str], cwd: Path, *, timeout: float, input: bytes | None = None,
                       env: Mapping[str, str] | None = None,
                       max_output_bytes: int = 64 * 2**20) -> CaptureResult: ...
    async def spawn(self, *, argv: Sequence[str] | None = None, command: str | None = None, cwd: Path,
                    env: Mapping[str, str] | None = None, extra_allowlist: Iterable[str] = (),
                    stdin: Literal["null", "pipe"] = "null", stdout: Literal["buffered", "raw"] = "buffered",
                    buffer_chars: int = 2**20, job: str | None = None) -> ProcessHandle: ...
    async def aclose(self) -> None: ...

class ProcessHandle:
    pid: int
    running: bool
    exit_code: int | None
    def read_output(self, since: int = 0, max_chars: int = 8000) -> OutputChunk: ...  # text, next, dropped, running, exit_code
    async def read_line(self) -> bytes | None: ...         # chỉ khi stdout="raw"; None khi EOF
    async def write(self, data: bytes) -> None: ...        # chỉ khi stdin="pipe"
    async def close_stdin(self) -> None: ...
    async def wait(self, timeout: float | None = None) -> int | None: ...
    async def terminate(self) -> int | None: ...
    async def close(self) -> SpawnResult: ...              # idempotent; exit_code, termination, duration, output_ref
```

**Hành vi:**
- Không dùng `shell=True` của Python: argv luôn dựng tường minh theo profile.
- Mọi process do runner tạo nằm trong một Job Object; đóng handle, `aclose()` hoặc Shiro thoát đều kill cả cây.
- Giá trị trả và event không bao giờ chứa secret: lệnh, excerpt và output `buffered` đi qua Redactor, artifact được che trong store. Output `raw` là dữ liệu giao thức; caller che trước khi đưa vào context hay event.
- Đọc `read_output` theo `next` liên tiếp cho lại đúng toàn bộ output (sau khi che), không lặp, không thiếu, trừ phần được báo trong `dropped`.

**Xử lý lỗi:**
- `ShellUnavailableError`, `UnsupportedPlatformError`, `OSError` từ Win32 (kèm mã lỗi), `CwdError` (`cwd` không tồn tại); `ValueError` khi `spawn` nhận cả `argv` lẫn `command` hoặc gọi `write`/`read_line` sai chế độ. Lệnh trả mã khác 0 không phải lỗi của runner: `termination="exited"` với `exit_code` thật.

**Bảo mật:**
- Env của mọi process con đã lọc theo allowlist; key provider của Shiro bị loại trừ biến được người dùng cấu hình rõ, token HTTP API không bao giờ có mặt (Task 6). `extra_allowlist` của `spawn` (ví dụ `env_allowlist` trong manifest MCP, Step 049) chỉ mở rộng allowlist, vẫn qua mọi bước lọc secret. stdin mặc định là NUL; `-NonInteractive` và `GIT_TERMINAL_PROMPT=0` làm prompt thất bại sớm.
- Job Object và xin phép trước lệnh không phải cô lập thật (mục 2); docstring của `runner.py` ghi rõ giới hạn này và trỏ tới Step 087.

**Giới hạn và hiệu năng:**
- Kill cây hoàn tất trong ≤ 2 giây sau timeout, huỷ, `terminate` hoặc `close`. Overhead của `run` (không tính thời gian chạy lệnh) dưới 150 ms trên máy dev, ghi số đo vào docstring. `buffer_chars` mặc định 1 Mi ký tự mỗi handle.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)](STEP_002_owner_decisions.md): ADR-026 đóng OQ-04 (profile `powershell` chạy `powershell.exe` 5.1, `git_bash` tuỳ chọn, sandbox giai đoạn đầu).
- [Step 016 – Contracts as code và quy tắc phân lớp package](STEP_016_contracts_as_code.md): `ArtifactRef`, Protocol `ArtifactStore`/`EventSink`/`Clock`, quy tắc phân lớp.
- [Step 017 – Secrets, redaction và logging có cấu trúc](STEP_017_secrets_redaction_logging.md): `child_env`, `Redactor`, `StreamRedactor`, `SecretStore.referenced_names()`.
- [Step 019 – Session store: event log, artifact store và replay (P2-02)](STEP_019_session_store.md): `ArtifactStore.put` lưu output đầy đủ, thư mục session cho file log tạm, event store.

**Phụ thuộc đã cắt (ADR-036):** Step 007: Step 007 (nghiên cứu bảo mật Windows) ở giai đoạn C; giới hạn Job Object dùng mặc định thận trọng, Step 007 xác nhận sau.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-026 (đã chốt: `powershell.exe` 5.1 mặc định, `git_bash` tuỳ chọn, sandbox giai đoạn đầu là phê duyệt + Job Object); ADR-024 (token HTTP bắt buộc, không bao giờ tới process con); ADR-025 (file tạm và state trong `~/.shiro/`); loại event cho process trong contracts v1.

**Công cụ / môi trường:** Windows 10 trở lên (Job Object lồng nhau); Windows PowerShell 5.1 có sẵn; Git for Windows cho profile `git_bash`; không cần quyền admin, không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/platforms/base.py` | `Platform`, `SpawnedProcess`, `ShellProfile`, `DecodedText`, `get_platform` |
| Module | `python/platforms/windows/process.py`, `jobobject.py`, `encoding.py`, `shell.py` | Spawn treo + Job Object, decode (cả tăng dần), profile `powershell`/`git_bash` |
| Module | `python/execution/runner.py` | `ProcessRunner` (`run`, `run_argv`, `spawn`), `ProcessHandle`, `ExecLimits`, `ExecResult`, excerpt, phát hiện chờ nhập |
| Test | `python/tests/unit/execution/test_excerpt.py`, `python/tests/unit/platforms/test_encoding.py`, `test_shell.py` | Unit test |
| Test | `python/tests/integration/execution/test_runner.py`, `test_spawn.py` | Process thật: kill cây, timeout, huỷ, prompt, encoding, env, process sống lâu |

## 7. Acceptance Criteria

- [ ] AC1. Lệnh sinh 2 tầng process con (mỗi process ghi PID vào file rồi ngủ 60 giây), `timeout=2` → `timed_out=True`, `termination="timeout"`, `duration < 5` giây, và mọi PID trong file không còn sống (kiểm bằng `OpenProcess` + `GetExitCodeProcess`).
- [ ] AC2. Process con tạo process cháu ngay ở câu lệnh đầu tiên; sau khi kill, process cháu cũng không còn sống; lặp 20 lần đều đạt.
- [ ] AC3. `python -c "import sys; print(repr(sys.stdin.read()))"` in `''` và thoát 0 trong dưới 5 giây.
- [ ] AC4. Process in `Continue? [Y/N] ` (không xuống dòng) rồi ngủ 60 giây, `idle_prompt_s=2` → bị kill trong 5 giây, `termination="interactive_prompt"`; process im lặng 5 giây không có mẫu prompt rồi thoát 0 → `termination="exited"`.
- [ ] AC5. Encoding: process Python ghi UTF-8 `Tiếng Việt có dấu` → excerpt đúng chuỗi đó; process ghi bytes theo code page OEM → decode đúng, `encoding` là `cp<OEM>`.
- [ ] AC6. PowerShell 5.1 (ADR-026): lệnh `Write-Output 'Tiếng Việt có dấu: ắ ằ ẳ ẵ ặ đ'` chạy qua profile `powershell` với executable `powershell.exe` 5.1 → excerpt và artifact đúng từng ký tự, `encoding` là `utf-8`; giải mã base64 của `-EncodedCommand` trong argv cho chuỗi bắt đầu bằng `POWERSHELL_UTF8_PRELUDE`. Lệnh `echo a && echo b` → `exit_code` khác 0 (5.1 không có `&&`; runner không dịch cú pháp).
- [ ] AC7. Output 5 MiB có dòng `ERROR: x` ở dòng 50 000: artifact có toàn bộ văn bản (sha256 khớp), excerpt ≤ `excerpt_max_chars` và chứa dòng lỗi đó; vượt `max_capture_bytes` → `truncated=True`; vượt `kill_on_output_bytes` → `termination="output_limit"`.
- [ ] AC8. Process con của cả `run` và `spawn` in toàn bộ env. Mặc định: không có `OPENAI_API_KEY` (đặt ở process cha, đã đăng ký là secret), có `PYTHONIOENCODING=utf-8` và `SystemRoot`. Runner dựng với `security.env_pass_through = ["OPENAI_API_KEY"]`: có `OPENAI_API_KEY`, không có `ANTHROPIC_API_KEY`. Biến chứa token HTTP API (`exportable=False`) không có trong cả hai trường hợp, kể cả khi tên biến nằm trong `env_pass_through`.
- [ ] AC9. Lệnh chứa một secret đã đăng ký: event của lần `run` và excerpt đều có `[REDACTED:…]`, không có giá trị.
- [ ] AC10. Cancel task đang chạy `run` → `CancelledError` trong ≤ 2 giây, không còn PID nào của cây, có một event với `termination="cancelled"`.
- [ ] AC11. `spawn` một process in một dòng mỗi giây trong 20 giây: sau 3 giây `read_output(0)` có ít nhất 2 dòng; các lần đọc tiếp bằng `next` chỉ trả dòng mới, nối lại bằng đúng log cuối cùng (không lặp, không thiếu); gọi `close()` ở giây thứ 6 → process và process con nó tạo không còn sống trong 2 giây, `output_ref` chứa đúng các dòng đã in. Một dòng chứa secret đã đăng ký và một secret bị in thành hai lần ghi rời nhau đều chỉ xuất hiện dạng `[REDACTED:…]` trong `read_output` và artifact.
- [ ] AC12. `spawn(argv=[python, echo_server.py], stdin="pipe", stdout="raw")`: `write(b'{"id":1}\n')` → `read_line()` trả đúng dòng đó; `close_stdin()` → process thoát, `read_line()` trả `None`. Một process Python con mở 3 handle `spawn` rồi bị `TerminateProcess` → trong 5 giây mọi PID của 3 cây không còn sống.
- [ ] AC13. Profile: `git_bash` không bao giờ phân giải tới `System32\bash.exe` (test với PATH giả có file đó); profile tắt trong cấu hình → `ShellUnavailableError`; `describe()` của `powershell` có `5.1` và nhắc dùng `;` và `if ($?)`; `execution.shell.executables.powershell` trỏ tới một file khác → runner dùng đúng file đó.
- [ ] AC14. `python -m pytest python/tests/unit/execution python/tests/unit/platforms python/tests/integration/execution -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/platforms` không import `shiro.security` hay `shiro.execution`).

## 8. Testing

- **Unit:** excerpt (đầu, cuối, dòng lỗi, cắt, che); `decode_output` và `IncrementalDecoder` (ký tự nhiều byte bị cắt giữa hai chunk, chuyển sang code page OEM); dựng argv của từng profile (gồm `-EncodedCommand` round-trip); tìm `bash.exe`; `PROMPT_PATTERNS`; bộ đệm vòng của `read_output` (`next`, `dropped`).
- **Integration (Windows, process thật):** AC1–AC12 dùng script Python nhỏ trong `python/tests/fixtures/processes/` làm process con (in theo nhịp, tạo process cháu, echo stdin, in env); profile `git_bash` bị skip kèm lý do nếu máy không có Git for Windows.
- **Lệnh:** `python -m pytest python/tests/unit/execution python/tests/unit/platforms python/tests/integration/execution -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** chạy một lệnh dài và một process `spawn` qua runner, mở Task Manager xác nhận cả cây biến mất khi huỷ hoặc `close()`; mở artifact output và event, xác nhận không có secret.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2; Bỏ phụ thuộc Step 007 |
