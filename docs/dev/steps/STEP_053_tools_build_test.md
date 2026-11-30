# Step 053 – Tool group build_test (P3-08)

> **Giai đoạn:** B — Plugin hoá và nhóm công việc · **Khối:** P3 — Tool System & Skills · **Phân loại:** Important · **Ánh xạ:** P3-08; ADR-027 (đóng OQ-05), ADR-026 (đóng OQ-04); [tool-system](../../architecture/tool-system.md) §4.6; [evaluation-engine](../../architecture/evaluation-engine.md) §10; ADR-036
> **Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Agent build, test và lint được dự án theo các stack ưu tiên mà không phải tự đoán lệnh hay đọc log thô: `build_test.detect_commands` tìm lệnh (thiết lập dự án của người dùng trong `~/.shiro/` và `AGENTS.md` trước, suy luận sau); `run_tests` trả kết quả có cấu trúc `{passed, failed[{id, message, file?}], skipped, duration}`; `run_build`, `run_lint` chạy lệnh tương ứng. Parser kết quả test là module dùng chung, để Evaluation Engine (Step 065) đọc cùng định dạng.

## 2. Description

**Theo ADR-036:** Step 035 ở giai đoạn D; parser kết quả test do Step này viết, Step 035 dùng lại.

[tool-system](../../architecture/tool-system.md) §4.6 xếp `build_test` là tool group Important, effects `exec`, không pinned. [evaluation-engine](../../architecture/evaluation-engine.md) §10: lệnh test chuẩn lấy từ cấu hình hoặc `AGENTS.md` trước, chỉ tự suy khi không có.

Stack theo ADR-027 (đóng OQ-05), theo thứ tự ưu tiên: C#/.NET (`*.sln`, `*.csproj` → `dotnet`), Python (`pyproject.toml`, `pytest.ini` → pytest, ruff), PL/SQL Oracle (stack đặc thù của team; công cụ chạy test, ví dụ utPLSQL, được chọn khi hiện thực Step này). Stack hoãn (PostgreSQL, React/React Native, C++): chỉ làm khi có ADR mới đưa vào; khi đó mới thêm suy luận từ `package.json` và parser Jest JSON. Lệnh chạy theo shell profile của ADR-026: mặc định `powershell` (`powershell.exe` 5.1, không có `&&`/`||`), `git_bash` tuỳ chọn.

Ba điểm thiết kế `[ĐỀ XUẤT]`:
- **Vị trí parser:** `python/tools` và `python/evaluation` cùng lớp nên không import nhau (Step 016). Parser đặt ở `python/execution/test_reports.py` (lớp thấp hơn), kiểu kết quả `TestReport` đặt ở `python/contracts` ([ISSUES I-05](../ISSUES.md#i-05)).
- **Gate thấy lệnh thật:** tham số của tool (`selector`, `timeout_s`) không cho biết lệnh sẽ chạy, nên `PermissionHints.command_arg` tĩnh của Step 031 không đủ. Mở rộng `PermissionHints` bằng hàm động `resolve_command(args, ctx) -> str` để Registry điền lệnh đã phân giải vào `PermissionRequest.command` trước khi gọi Gate. Registry vẫn là nơi duy nhất gọi Gate; mẫu destructive áp lên lệnh đó.
- **Lệnh từ `AGENTS.md`:** Context Manager (Step 036) đã trích lệnh từ `AGENTS.md`; Runtime đưa dữ liệu này vào `ToolContext` (`ctx.project.commands`), `build_test` không import `python/context`.

**Trong phạm vi:**
- Manifest `python/plugins/tool_group/build_test/` với 4 tool, ví dụ cho từng tool.
- Phát hiện và chạy lệnh cho .NET, Python và PL/SQL Oracle (công cụ chạy test của Oracle chọn khi hiện thực).
- Parser JUnit XML (pytest; utPLSQL hoặc công cụ Oracle khác có reporter JUnit) và TRX (dotnet).
- Fixture dự án mẫu theo stack.

**Ngoài phạm vi:**
- Baseline gate, regression gate, test flaky: [Step 065](STEP_065_baseline_regression_gates.md). Chọn test liên quan: [Step 067](STEP_067_test_selection.md).
- Cài dependency trước khi build: [Step 055](STEP_055_tools_package.md).
- Tool truy vấn database cho agent: [Step 081](STEP_081_tools_database_mcp.md). Step này chỉ chạy bộ test PL/SQL bằng công cụ dòng lệnh đã chọn.

## 3. Tasks

1. Đọc ADR-027 (stack MVP), ADR-026 (profile `powershell` = `powershell.exe` 5.1 mặc định, `git_bash` tuỳ chọn; 5.1 không có `&&`/`||`), Step 035 (nguồn gate, lệnh trích từ `AGENTS.md`). Ghi bảng stack được hỗ trợ vào docstring đầu `python/plugins/tool_group/build_test/__init__.py`.
2. Tạo manifest `python/plugins/tool_group/build_test/manifest.json` và `schemas/`: `detect_commands()` effects `[read]`; `run_tests(selector?, timeout_s?)`, `run_build(timeout_s?)`, `run_lint(timeout_s?)` effects `[exec]`; mỗi tool ≥1 ví dụ (định dạng `examples` của contracts v1). `run_lint` chỉ kiểm, không sửa file (sửa thì agent dùng `edit` hoặc `shell.run`), để effects tĩnh vẫn đúng.
3. Hiện thực `detect_commands` trong `detect.py`, thứ tự nguồn: thiết lập riêng của dự án do người dùng khai ở phía agent (`~/.shiro/`, ví dụ `~/.shiro/projects/<project>/`, khoá `build_test.commands.{test,build,lint}`; cách định danh dự án theo ADR-025 `[ĐỀ XUẤT]`) → `ctx.project.commands` (trích từ `AGENTS.md`, đọc như dữ liệu) → suy luận. Shiro không đọc cấu hình từ repo đích (ADR-025). Kết quả: `{stacks, commands: {test: [...], build: [...], lint: [...]}, notes}`, mỗi lệnh có `command`, `source` (`user_project` | `agents_md` | `inferred`), `cwd` tương đối.
4. Suy luận (chỉ đọc file qua workspace API, không chạy lệnh):
   - .NET: `*.sln` ở gốc (nhiều file → liệt kê hết, ghi `notes`), nếu không có thì `*.csproj`; test project nhận ra qua tham chiếu `Microsoft.NET.Test.Sdk`. Lệnh: `dotnet test <sln>`, `dotnet build <sln>`, `dotnet format <sln> --verify-no-changes`.
   - Python: `[tool.pytest.ini_options]` trong `pyproject.toml` (đọc bằng `tomllib`), `pytest.ini`, `[pytest]` trong `tox.ini`, `[tool:pytest]` trong `setup.cfg`, hoặc thư mục `tests/` có `test_*.py` → `python -m pytest`; interpreter là `.venv\Scripts\python.exe` nếu có, không thì interpreter cấu hình. Lint: `ruff check .` và `ruff format --check .` khi có `[tool.ruff]` hoặc `ruff.toml`.
   - PL/SQL Oracle: nhận ra qua file `*.pks`, `*.pkb`, `*.pls` hoặc file `.sql` có `CREATE OR REPLACE PACKAGE`; suite utPLSQL nhận ra qua annotation `--%suite` trong package spec. Công cụ chạy test (ví dụ utPLSQL-cli với reporter JUnit) được chọn khi hiện thực Step này, ghi lý do vào docstring (cần ADR mới nếu kéo thêm dependency vào lõi). Chỉ đưa ra lệnh test khi thiết lập dự án trong `~/.shiro/` có đường dẫn công cụ và tham chiếu kết nối dạng `env:NAME` hoặc `secret:NAME`; thiếu thì `notes` nêu rõ cần khai gì. Ở MVP chưa có lint cho PL/SQL.
5. Thêm trường `resolve_command: Callable[[Mapping[str, Any], ToolContext], str] | None` vào `PermissionHints` (`python/tools/spec.py`, Step 031); ở bước 3 của dispatch, Registry gọi hàm này (nếu có) để điền `command` của `PermissionRequest`, lỗi khi phân giải → `invalid_arguments` hoặc `execution_failed`, không gọi Gate. `run_tests`, `run_build`, `run_lint` khai báo hàm trả lệnh đã phân giải (kèm `cwd`, `selector`).
6. Hiện thực `run_tests` trong `run.py`:
   - Lệnh nhận ra được thì thêm tham số xuất báo cáo: pytest `--junitxml=<file>`; `dotnet test` `--logger "trx;LogFilePrefix=shiro" --results-directory <dir>` (mỗi project một file TRX).
   - `selector`: pytest là node id hoặc đường dẫn; dotnet là biểu thức `--filter`. Kiểm bằng regex, không cho ký tự điều khiển shell.
   - File báo cáo ghi vào thư mục tạm của session trong `~/.shiro/` (ví dụ `~/.shiro/sessions/<id>/tmp/`, theo bố cục của Step 019), không ghi vào repo đích; sau khi đọc xong lưu vào artifact store và xoá file tạm.
   - Lệnh dạng chuỗi từ thiết lập dự án hoặc `AGENTS.md` chạy qua shell profile của session (như `shell.run`); lệnh suy luận chạy dạng argv không qua shell.
   - Lệnh dạng chuỗi có `&&` hoặc `||` mà profile là `powershell`: không tự chuyển cú pháp; trả `execution_failed` với hint viết lại bằng `;` và `if ($?) { … }`, hoặc dùng profile `git_bash` (ADR-026) `[ĐỀ XUẤT]`.
   - Công cụ test của Oracle: thêm tham số reporter JUnit ghi ra file báo cáo như trên; chuỗi kết nối chỉ truyền cho process con qua `pass_through` (Step 017) từ tham chiếu `env:NAME` hoặc `secret:NAME`, không nằm trong args, `command` của event hay log.
   - Không nhận ra lệnh hoặc không có file báo cáo → `structured: false`, trả exit code + excerpt.
7. Hiện thực parser trong `python/execution/test_reports.py`:
   - `parse_junit_xml(data) -> TestReport`: `testcase` → id `classname::name` (dùng `file` nếu có ở định dạng xunit1); `failure`/`error` → failed với `message`; `skipped` → skipped; `time` → duration.
   - `parse_trx(data) -> TestReport`: namespace TeamTest 2010, `UnitTestResult` theo `outcome`, `ErrorInfo/Message`, `duration`; gộp nhiều file.
   - An toàn: từ chối dữ liệu có `<!DOCTYPE`, giới hạn 20 MiB, dùng `xml.etree.ElementTree` của stdlib; lỗi parse → `ReportParseError` (caller chuyển thành `structured: false` + cảnh báo).
   - `failed` tối đa 50 mục trong `ToolResult`, `message` cắt 2.000 ký tự; danh sách đầy đủ nằm trong artifact.
8. `run_build`, `run_lint`: chạy lệnh đã phát hiện; trả `{ok, exit_code, duration, excerpt, output_ref}`; với `dotnet build`, trích các dòng `error CS....` vào `data.errors` (tối đa 50).
9. Output lớn → artifact qua runner (Step 028); `content` của `ToolResult` gồm một dòng tóm tắt và danh sách lỗi đã cắt.
10. Tạo fixture: `python/tests/fixtures/projects/python_pytest/` (2 pass, 1 fail, 1 skip; có `[tool.ruff]`), `python/tests/fixtures/projects/dotnet_xunit/` (một sln, 1 test project, 2 pass 1 fail), `python/tests/fixtures/projects/plsql_utplsql/` (package spec/body và một package test có `--%suite`, chỉ để phát hiện), `python/tests/fixtures/test_reports/` (JUnit xunit1 và xunit2, JUnit theo định dạng reporter của utPLSQL, TRX một file và nhiều file, XML hỏng, XML có DOCTYPE, file quá lớn sinh trong test).
11. Cập nhật tool-system §4.6 (tham số, `PermissionHints.resolve_command`) và evaluation-engine §10 (parser dùng chung); viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True, slots=True)
class FailedTest:
    id: str
    message: str
    file: str | None = None

@dataclass(frozen=True, slots=True)
class TestReport:                          # python/contracts
    passed: int
    failed: tuple[FailedTest, ...]
    skipped: int
    duration: float                        # giây
    structured: bool = True

def parse_junit_xml(data: bytes) -> TestReport: ...      # python/execution/test_reports.py
def parse_trx(files: Sequence[bytes]) -> TestReport: ...
```

**Hành vi:**
- `detect_commands` không chạy process; cùng workspace cho cùng kết quả.
- Mọi lệnh chạy trong `workspace_root`, env theo allowlist của Step 017 (không bao giờ có key provider hay token của HTTP API), timeout ≤ trần cấu hình, qua runner (Job Object).
- `run_tests` không bao giờ báo pass khi không có bằng chứng: `structured: false` thì `ok` theo exit code và nói rõ là chưa đọc được báo cáo.

**Xử lý lỗi:**
- Không phát hiện được lệnh → `ToolResult` `execution_failed` với hint "khai báo `build_test.commands` trong thiết lập dự án ở `~/.shiro/` hoặc ghi lệnh trong `AGENTS.md`".
- Timeout → `timeout` kèm output một phần. Công cụ không có trên PATH (`dotnet`) → `tool_unavailable` có hint.

**Bảo mật:**
- Gate nhận lệnh đã phân giải qua `PermissionHints.resolve_command`; lệnh lấy từ `AGENTS.md` có thể độc hại (repo lạ): đó là dữ liệu, không phải cấu hình, nên vẫn chịu đủ denylist và bảng chế độ (ADR-025). Vì Gate thấy lệnh thật, luật hỏi lại khi lệnh nhắc tới tên file bí mật (ADR-023, I-22) cũng áp cho lệnh của group này; output luôn qua Redactor.
- Parser từ chối DOCTYPE (chống entity expansion) và giới hạn kích thước.

**Giới hạn và hiệu năng:**
- Parse báo cáo 10.000 testcase < 2 s; `failed` trong context ≤50 mục.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 034 – Tool shell.run (P2-10 phần)](STEP_034_tools_shell_run.md): chạy lệnh qua shell profile, timeout, giới hạn output, kiểm destructive qua Gate.
- [Step 047 – Plugin loader và validate manifest (P3-01)](STEP_047_plugin_loader.md): manifest của group builtin, kích hoạt lười.

**Phụ thuộc đã cắt (ADR-036):** Step 035: Step 035 ở giai đoạn D; parser kết quả test do Step này viết, Step 035 dùng lại.

**Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md).

**Quyết định cần có:** ADR-027 (stack MVP: C#/.NET, PL/SQL Oracle, Python); ADR-026 (shell profile, `powershell.exe` 5.1 mặc định); lệnh trích từ `AGENTS.md` của Context Manager (Step 036, có từ giai đoạn A); ADR-025 (thiết lập dự án chỉ ở `~/.shiro/`, cách định danh dự án còn ở mức đề xuất).

**Công cụ / môi trường:** Windows; Python + pytest; .NET SDK cho fixture `dotnet_xunit` (test đánh dấu `requires_dotnet`, bỏ qua khi máy không có SDK); Oracle Database dev và công cụ test đã chọn cho test chạy thật của PL/SQL (đánh dấu `requires_oracle`, bỏ qua mặc định); không cần mạng nếu fixture .NET đã restore sẵn hoặc dùng feed cục bộ.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/plugins/tool_group/build_test/` (`manifest`, `schemas/`, `detect.py`, `run.py`) | Tool group `build_test` |
| Module | `python/execution/test_reports.py` | Parser JUnit XML và TRX dùng chung |
| Module | `python/contracts/` | `TestReport`, `FailedTest` |
| Module | `python/tools/spec.py`, `python/tools/registry.py` | `PermissionHints.resolve_command` và bước gọi trong dispatch |
| Fixture | `python/tests/fixtures/projects/python_pytest/`, `python/tests/fixtures/projects/dotnet_xunit/`, `python/tests/fixtures/projects/plsql_utplsql/`, `python/tests/fixtures/test_reports/` | Dự án mẫu và báo cáo mẫu |
| Test | `python/tests/unit/tools/build_test/`, `python/tests/unit/execution/test_test_reports.py`, `python/tests/integration/tools/test_build_test.py` | Unit và integration |
| Tài liệu | `docs/architecture/tool-system.md` §4.6, `evaluation-engine.md` §10 | Tham số, parser dùng chung |

## 7. Acceptance Criteria

- [ ] AC1. `detect_commands` trên `python_pytest` trả lệnh test `python -m pytest` với `source: inferred` và lệnh lint ruff; khai `build_test.commands.test` trong thiết lập dự án ở `~/.shiro/` của test (thư mục home giả) → lệnh đó với `source: user_project` đứng đầu; file cấu hình đặt trong repo (ví dụ `<workspace>/.shiro/config.*`) không có tác dụng; chỉ có lệnh trong `ctx.project.commands` → `source: agents_md` đứng trước lệnh suy luận.
- [ ] AC2. `detect_commands` trên `dotnet_xunit` trả `dotnet test`, `dotnet build`, `dotnet format ... --verify-no-changes` với đường dẫn sln; bộ đếm spawn của runner = 0 trong lúc phát hiện.
- [ ] AC3. `detect_commands` trên `plsql_utplsql`: `stacks` có `plsql_oracle`; khi thiết lập dự án chưa khai công cụ và tham chiếu kết nối thì không có lệnh test và `notes` nêu rõ cần khai gì; khi đã khai (đường dẫn công cụ + `env:NAME` hoặc `secret:NAME`) thì có lệnh test với `source: user_project`, và giá trị của biến kết nối không xuất hiện trong `command`, event hay log.
- [ ] AC4. Parser với các báo cáo mẫu trong `python/tests/fixtures/test_reports/` (gồm file JUnit của utPLSQL) cho đúng `passed`, `skipped`, danh sách `failed` (id và message) như file kết quả mong đợi đi kèm; hai file TRX của hai project được gộp đúng tổng.
- [ ] AC5. `run_tests` trên `python_pytest` → `passed: 2`, `failed` có 1 mục với `id` chứa tên test fail và `message` không rỗng, `skipped: 1`, `structured: true`, có `output_ref` và artifact báo cáo; `git status --porcelain` của workspace sau khi chạy rỗng.
- [ ] AC6. `run_tests` trên `dotnet_xunit` (khi có .NET SDK) → `passed: 2`, `failed` 1 mục, `structured: true`.
- [ ] AC7. Lệnh test không nhận ra (ví dụ script tuỳ chỉnh) → `structured: false`, có `exit_code` và excerpt; XML hỏng, XML có `<!DOCTYPE`, XML 25 MiB → `structured: false` + cảnh báo; không trường hợp nào ném exception ra Registry.
- [ ] AC8. Spy trên Gate: `PermissionRequest.command` của `run_tests` là lệnh đã phân giải (có `--junitxml` hoặc `--logger`); lệnh test lấy từ `AGENTS.md` chứa mẫu destructive (ví dụ `Remove-Item -Recurse -Force build`) → Gate trả `ask` (chế độ `ask`/`auto`) hoặc `deny` (`plan`).
- [ ] AC9. `python -m pytest python/tests/unit/tools/build_test python/tests/unit/execution/test_test_reports.py python/tests/integration/tools/test_build_test.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/tools` và `python/evaluation` không import nhau).

## 8. Testing

- **Unit:** từng quy tắc suy luận (.NET nhiều sln, csproj không sln, Python theo từng file cấu hình, venv có/không, PL/SQL có/không thiết lập dự án); lệnh chuỗi có `&&` với profile `powershell`; thứ tự nguồn; regex `selector`; `resolve_command`; parser (xunit1, xunit2, TRX, gộp, DOCTYPE, quá lớn, hỏng); cắt `failed` và `message`.
- **Integration:** chạy thật pytest trên fixture Python; `dotnet test`/`build`/`format` trên fixture .NET (đánh dấu `requires_dotnet`); bộ test utPLSQL trên database dev (đánh dấu `requires_oracle`); timeout với test treo.
- **Lệnh:** `python -m pytest python/tests/unit/tools/build_test python/tests/unit/execution/test_test_reports.py python/tests/integration/tools/test_build_test.py -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** gửi việc để agent chạy `run_tests` trên một repo .NET nội bộ, so số test pass/fail với kết quả `dotnet test` chạy tay.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn B, khối P3; Bỏ phụ thuộc Step 035 |
