# Step 034 – Tool shell.run (P2-10 phần)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-10; ADR-026 (đóng OQ-04); ADR-005; [tool-system](../../architecture/tool-system.md) §4.6; [execution-engine](../../architecture/execution-engine.md) §4.4, §9; [security](../../architecture/security.md) §4.1, §4.5, §4.8; [ISSUES I-21](../ISSUES.md#i-21), [I-22](../ISSUES.md#i-22); ADR-036; ADR-038
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Có tool `shell.run` chạy một lệnh qua shell profile đã cấu hình (mặc định `powershell` = `powershell.exe` 5.1, `git_bash` tuỳ chọn — ADR-026), trong `workspace_root`, có timeout, giới hạn output, env theo allowlist và stdin rỗng. Lệnh đi qua Permission Gate (Step 030) với effects `exec`, nên mẫu destructive và quy tắc file bí mật được áp trên chuỗi lệnh. `shell.run` thuộc nhóm tool cơ bản nạp sẵn (ADR-005).

## 2. Description

**Theo ADR-036:** Step 030 ở giai đoạn C; `shell.run` xin phép qua guard tối thiểu của Step 092; mẫu lệnh nguy hiểm và luật đầy đủ thêm ở Step 030.

Theo ADR-026 (đóng OQ-04; [tool-system](../../architecture/tool-system.md) §4.6, [execution-engine](../../architecture/execution-engine.md) §4.4): tool có tham số `profile`; mặc định `powershell` là `powershell.exe` 5.1 có sẵn trên Windows, không yêu cầu `pwsh` 7; `git_bash` là tuỳ chọn và chỉ dùng được khi được bật trong cấu hình. Không có profile `pwsh`. Mô tả tool nêu rõ shell đang dùng — "PowerShell 5.1 (powershell.exe)" — và quy tắc cú pháp của nó: không có `&&`, `||`, toán tử ba ngôi hay `??`; nối lệnh bằng `;`, chạy có điều kiện bằng `if ($?) { … }`. Mục đích là để model không viết sai cú pháp (ví dụ `rm -rf` hay `cmd1 && cmd2` trong PowerShell 5.1).

Sandbox giai đoạn 1 chỉ là xin phép trước lệnh + Job Object, không phải cô lập thật (ADR-026, [security](../../architecture/security.md) §4.8). Đã chốt (ADR-023, [ISSUES I-22](../ISSUES.md#i-22)): lệnh shell vẫn đọc được file bí mật (`type .env`), nên Gate hỏi lại mỗi khi lệnh nhắc tới tên file khớp mẫu bí mật (bước 3 của Step 030, luật allow không ghi đè được), và output luôn đi qua Redactor (Step 031). Đây là heuristic, không phải bảo đảm tuyệt đối; ghi trong docstring của tool.

Process do `shell.run` tạo không bao giờ nhận token của HTTP API (Step 040): env của process con chỉ gồm allowlist (Step 017) và token không bao giờ nằm trong allowlist ([security](../../architecture/security.md) §4.1, [I-21](../ISSUES.md#i-21)).

**Trong phạm vi:**
- Tool `shell.run`, schema dựng từ cấu hình profile lúc tạo session, `description` theo profile đang bật.
- Ánh xạ `ExecResult` của runner sang `ToolResult`.

**Ngoài phạm vi:**
- Process nền (`start_background`, `read_output`, `stop`): [Step 054](STEP_054_background_processes.md).
- Định nghĩa shell profile, Job Object, encoding, phát hiện chờ nhập: [Step 028](STEP_028_process_runner_windows.md).
- Bảng mẫu destructive và quyết định quyền: [Step 030](STEP_030_permission_gate.md). Test lệnh destructive mọi chế độ qua HTTP: [Step 043](STEP_043_security_test_suite.md).

## 3. Tasks

1. Tạo `python/plugins/tool_group/shell/` gồm `manifest.json` (Step 095), `__init__.py` (`ShellGroup`), `run.py`, `description.py`, `schemas/run.json` (khuôn; phần `enum` và `maximum` điền lúc dựng group).
2. Khi dựng group cho một session, đọc từ cấu hình (Step 018): profile mặc định (`tools.shell.default_profile`, mặc định `powershell`), danh sách profile được bật (`tools.shell.profiles` ⊆ {`powershell`, `git_bash`}; giá trị khác → lỗi cấu hình). Profile `powershell` luôn chạy `powershell.exe` 5.1 của Windows theo định nghĩa profile của Step 028; timeout mặc định (`tools.shell.default_timeout_s`, ví dụ 120) và trần (`tools.shell.max_timeout_s`, ví dụ 600). Profile được bật nhưng không có chương trình tương ứng trên máy → bỏ khỏi danh sách và ghi cảnh báo; profile mặc định không có → `ToolRegistrationError`.
3. Schema `shell.run`: `command` (chuỗi khác rỗng, ≤ 32 KiB), `cwd` (mặc định `"."`, tương đối trong workspace), `timeout_s` (1..trần), `profile` (`enum` = profile được bật; chỉ xuất hiện khi bật từ 2 profile). Schema và `description` cố định trong cả phiên (L0 không đổi — ADR-005).
4. `description.py`: dựng mô tả tất định theo profile. Với `powershell`, mô tả bắt đầu bằng "Runs one command in PowerShell 5.1 (powershell.exe)" và nêu: không có `&&`, `||`, toán tử ba ngôi, `??`; nối lệnh bằng `;`; chạy lệnh sau chỉ khi lệnh trước thành công bằng `if ($?) { … }`; `$env:NAME`; `Get-ChildItem`/`Get-Content`/`Remove-Item` thay cho lệnh bash. Kèm cách chọn `profile="git_bash"` (cú pháp bash) nếu được bật, và các giới hạn: stdin rỗng, không tương tác, timeout, output bị cắt.
5. `ToolSpec`: effects `[exec]`, `pinned_candidate=True`, `PermissionHints(path_args={"cwd": "read"}, command_arg="command", shell_arg="profile")`, `timeout_s` = trần + 10 giây (lưới an toàn của Registry; timeout thật do runner áp). Gate nhận `request.shell` từ `profile`, hoặc profile mặc định.
6. `run.py`: resolve `cwd` qua API workspace (Step 029); ngoài workspace → `permission_denied` (Gate đã chặn ở bước 2, tool kiểm lại). Gọi runner của Step 028 với: profile, `command`, `cwd`, env lọc theo allowlist (Step 017: không có key của provider, không có token HTTP API), stdin rỗng (NUL), timeout, giới hạn output. Thêm kiểm tra tường minh: tên biến env của token HTTP API (Step 040) có trong allowlist → `ToolRegistrationError` lúc dựng group.
7. Ánh xạ kết quả:
   - `exit_code == 0` → `ok=True`, `content` = excerpt (stdout và stderr đã cắt).
   - `exit_code != 0` → `ok=False`, `error.code="execution_failed"`, `message="exit code N"`, `content` = excerpt.
   - Hết giờ → `error.code="timeout"`, kèm output một phần; runner đã kill cả cây process.
   - Runner phát hiện chờ nhập → `error.code="interactive_prompt_detected"`.
   - Không khởi động được chương trình của profile → `error.code="tool_unavailable"`.
   - Mọi trường hợp: `data = {exit_code, duration_s, timed_out, profile, cwd, stdout_ref, stderr_ref}`, `artifacts` = các ref output đầy đủ.
8. Redaction: excerpt và artifact chứa văn bản do runner tạo đi qua Redactor (Step 017) trước khi trả về; Registry (Step 031) redact mọi `ToolResult`; event (Step 019) và context (Step 036) redact thêm ở đầu ra của chúng. Token HTTP API đã được đăng ký vào Redactor (Step 040), nên dù lệnh in được token, token cũng không vào context hay event.
9. Ghi lệnh đầy đủ (đã redact) vào `data.command` để phục vụ audit ([execution-engine](../../architecture/execution-engine.md) §10).
10. Viết `manifest.json` của plugin (Step 095); Runtime đăng ký group qua loader, plugin không gọi Registry và chỉ import `shiro.contracts`.
11. Viết unit test (runner giả) và integration test chạy PowerShell thật theo mục 8. Test Git Bash bị skip khi máy không có Git Bash hoặc profile không được bật.
12. Theo ADR-038: ở giai đoạn A, hết timeout vẫn dừng cây process. Ghi trong docstring rằng Step 054 đổi hành vi này thành chuyển lệnh sang chạy nền.

## 4. Technical Requirements

**Interface:**

```python
# shell.run (schema dựng lúc tạo session)
{"command": str (1..32768 ký tự), "cwd": str = ".", "timeout_s": int 1..<max_timeout_s> = <default>,
 "profile": "powershell" | "git_bash"}      # chỉ có khi bật ≥2 profile

class ShellGroup(ToolGroup):
    def __init__(self, profiles: Sequence[ShellProfile], default_profile: str,
                 default_timeout_s: int, max_timeout_s: int) -> None: ...
def build_description(profiles: Sequence[ShellProfile], default_profile: str) -> str: ...
```

**Hành vi:**
- Mỗi lời gọi chạy đúng một process gốc qua runner; không giữ shell sống giữa các lời gọi (không có trạng thái `cd` hay biến môi trường giữa các lần).
- `cwd` mặc định là `workspace_root`.
- `description` và schema tất định: cùng cấu hình cho cùng byte.

**Xử lý lỗi:**
- Tham số sai (timeout vượt trần, `profile` không được bật) → `invalid_arguments` từ Registry (schema).
- Runner ném lỗi không mong đợi → Registry chuyển thành `internal_error` (Step 031); process con đã bị kill nhờ Job Object.

**Bảo mật:**
- Gate kiểm mẫu destructive, denylist và quy tắc file bí mật trên `command` theo đúng profile chạy lệnh.
- Env của process con chỉ gồm allowlist; không truyền API key của Shiro ([execution-engine](../../architecture/execution-engine.md) §9).
- Giới hạn I-22 và §4.8 được ghi rõ: đây không phải cô lập thật.

**Giới hạn và hiệu năng:**
- Overhead của tool (không tính thời gian lệnh) < 200 ms với PowerShell 5.1 khởi động lạnh; ghi số đo thật vào nhật ký Step.
- Giới hạn output theo runner (Step 028) và `output_limit_chars` của Registry.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 028 – Process runner trên Windows (P2-09 phần 1)](STEP_028_process_runner_windows.md): shell profile, chạy process, timeout, kill cây bằng Job Object, encoding, phát hiện chờ nhập, giới hạn output, env allowlist.
- [Step 031 – Tool Registry v0 và tool điều khiển cơ bản](STEP_031_tool_registry.md): `ToolSpec`, `PermissionHints`, `dispatch`, artifact cho output lớn.
- [Step 092 – Guard tối thiểu cho giai đoạn A](STEP_092_guard_minimal.md): `shell.run` xin phép trước khi chạy qua guard tối thiểu.
- [Step 095 – Plugin loader v0: nạp plugin đi kèm từ manifest](STEP_095_plugin_loader_v0.md): định dạng manifest, nạp plugin `tool-group`.

**Phụ thuộc đã cắt (ADR-036):** Step 030: Step 030 ở giai đoạn C; `shell.run` xin phép qua guard tối thiểu của Step 092; mẫu lệnh nguy hiểm và luật đầy đủ thêm ở Step 030.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-026 (profile `powershell` = `powershell.exe` 5.1 mặc định, `git_bash` tuỳ chọn, sandbox giai đoạn 1); [I-22](../ISSUES.md#i-22) (đã chấp nhận); cách phân phối token của HTTP API không qua env process con ([I-21](../ISSUES.md#i-21), Step 003).

**Công cụ / môi trường:** Windows có `powershell.exe` 5.1 (sẵn trong Windows 10); Git Bash tuỳ chọn; không cần `pwsh` 7.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/plugins/tool_group/shell/` | `ShellGroup`, `run.py`, `description.py`, schema |
| Test | `python/tests/unit/tools/shell/` | Ánh xạ kết quả, schema theo cấu hình, mô tả theo profile (runner giả) |
| Test | `python/tests/integration/tools/test_shell_run.py` | PowerShell thật; Git Bash khi có |

## 7. Acceptance Criteria

- [ ] AC1. Integration, `powershell.exe` 5.1 thật: `Write-Output hello` → `ok=True`, `content` chứa `hello`, `data.exit_code == 0`; `exit 3` → `execution_failed`, `data.exit_code == 3`; `Write-Output 'Tiếng Việt'` trả đúng chuỗi Unicode; `Write-Output a; if ($?) { Write-Output b }` trả `a` và `b`; `Write-Output a && Write-Output b` → `execution_failed` (lỗi cú pháp của 5.1), không treo.
- [ ] AC2. Lệnh sinh process con chạy 30 giây với `timeout_s=1` → `error.code == "timeout"` trong ≤ 3 giây; sau đó không còn process nào trong cây (kiểm bằng PID của process con).
- [ ] AC3. Env: với biến `SHIRO_TEST_CANARY_KEY` đặt trong process test (không có trong allowlist), `Write-Output $env:SHIRO_TEST_CANARY_KEY` trả chuỗi rỗng; stdin rỗng: lệnh chờ nhập (`Read-Host`) kết thúc trong ≤ timeout với `interactive_prompt_detected` hoặc `execution_failed`, không treo.
- [ ] AC4. `cwd="sub"` chạy trong `workspace_root/sub` (`(Get-Location).Path` khớp); `cwd="..\\"` qua `dispatch` với Gate thật → `permission_denied`.
- [ ] AC5. Unit: với cấu hình chỉ bật `powershell`, schema không có `profile`; `description` chứa "PowerShell 5.1 (powershell.exe)", nêu không có `&&`/`||`/toán tử ba ngôi/`??`, hướng dẫn `;` và `if ($?) { … }`, và không chứa "pwsh"; cấu hình có profile `pwsh` → lỗi cấu hình; bật cả `git_bash` → `profile` có `enum ["git_bash", "powershell"]` và `description` nêu cả hai; hai lần dựng với cùng cấu hình cho cùng byte.
- [ ] AC6. Qua `dispatch` với Gate thật: `Remove-Item -Recurse -Force build` ở chế độ `auto` → `ask` (không chạy khi chưa duyệt), ở `plan` → `permission_denied`; `type .env` → `ask` ở cả 3 chế độ, kể cả khi có luật allow `shell.run` và luật phiên khớp.
- [ ] AC7. Process test đặt biến env của token HTTP API (tên theo Step 040) → `Get-ChildItem env:` chạy qua `shell.run` không có biến đó; lệnh in một chuỗi trùng secret đã đăng ký với Redactor → `content` của `ToolResult` không chứa chuỗi đó.
- [ ] AC8. `timeout_s` vượt trần → `invalid_arguments`; `profile="cmd"` khi không bật → `invalid_arguments`.
- [ ] AC9. `python -m pytest python/tests/unit/tools/shell python/tests/integration/tools/test_shell_run.py -q` pass trên Windows; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** runner giả trả từng loại `ExecResult` (ok, exit ≠ 0, timeout, chờ nhập, không khởi động được) → `ToolResult` đúng; schema và `description` theo cấu hình profile; giới hạn tham số; redaction excerpt.
- **Integration:** PowerShell thật trên Windows (output Unicode, exit code, timeout kill cây, env, cwd, stdin); Git Bash khi có (cú pháp bash, `rm -rf` bị Gate hỏi).
- **Lệnh:** `python -m pytest python/tests/unit/tools/shell python/tests/integration/tools/test_shell_run.py -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc `description` sinh ra cho từng cấu hình profile, xác nhận nêu đúng shell và cú pháp.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2; Bỏ phụ thuộc Step 030; Thêm phụ thuộc Step 092 |
| 2026-11-30 | NOT_STARTED | Theo ADR-037: plugin đi kèm ở `python/plugins/`, thêm phụ thuộc Step 095 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 12 (ghi chú hết timeout ở giai đoạn A) |
