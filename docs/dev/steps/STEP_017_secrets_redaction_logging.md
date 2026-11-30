# Step 017 – Secrets, redaction và logging có cấu trúc

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** [security](../../architecture/security.md) §4.5; [agent-runtime](../../architecture/agent-runtime.md) §9; ADR-023 (file bí mật); ADR-024 (token); ADR-025 (vị trí log); [ISSUES I-19](../ISSUES.md#i-19), [I-21](../ISSUES.md#i-21), [I-22](../ISSUES.md#i-22); ADR-036
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Secret chỉ được đọc từ biến môi trường hoặc từ `~/.shiro/secrets.json` (ADR-032) qua `SecretStore`, và mọi giá trị đã đọc đều được đăng ký với `Redactor`. Không đường đầu ra nào (log, event, artifact, context) mang giá trị secret; env của process con chỉ có key provider khi người dùng cấu hình rõ từng biến, và không bao giờ có token của HTTP API. File bí mật (`.env`, khoá riêng…) được nhận diện bằng một hàm dùng chung để tool mặc định bỏ qua. Log được ghi thành JSON lines có session và job, luôn qua bộ lọc redaction. Step 018, 019, 021, 028 và 049 dùng trực tiếp các phần này; Step 030, 032, 033, 034 và 036 dùng phần nhận diện file bí mật.

## 2. Description

[security](../../architecture/security.md) §4.5: key lấy từ biến môi trường hoặc `~/.shiro/secrets.json` (ADR-032), không nằm trong file cấu hình; process con chỉ nhận biến môi trường trong allowlist; redaction chạy trước khi ghi event và trước khi đưa nội dung vào context. [agent-runtime](../../architecture/agent-runtime.md) §9 và [model-provider](../../architecture/model-provider.md) §9 nhắc lại rằng API key không bao giờ xuất hiện trong context, event log hay artifact; [testing/strategy](../../testing/strategy.md) §6 coi đây là bất biến phải luôn được kiểm thử.

ADR-023 (đóng OQ-01) để người dùng chọn provider và giữ hai biện pháp, trong đó có "mặc định bỏ qua file bí mật": tool đọc, liệt kê, tìm kiếm không trả nội dung của file khớp danh sách mẫu bí mật. Mỗi provider có đúng một `api_key` dạng tham chiếu `env:NAME` hoặc `secret:NAME` (ADR-032), giá trị literal bị từ chối ở mọi lớp cấu hình (ADR-023, [ISSUES I-19](../ISSUES.md#i-19) đã chốt); `SecretRef` của Step này là cú pháp chung cho tham chiếu đó. Bỏ qua file bí mật ở tool không chặn được lệnh shell như `type .env` ([ISSUES I-22](../ISSUES.md#i-22)); Gate (Step 030) dùng cùng hàm `is_secret_path` của Step này trên từng token của lệnh để hỏi lại, và luật allow không ghi đè được (ADR-023, I-22 đã chốt); output của mọi tool luôn đi qua Redactor.

Token của HTTP API (bắt buộc cho mọi endpoint theo ADR-024; [ISSUES I-21](../ISSUES.md#i-21)) cũng là một secret: được đăng ký với Redactor, không bao giờ nằm trong env của process con hay trong workspace; nếu lưu ra file thì file nằm trong `~/.shiro/`, chỉ user hiện tại đọc được, và tên file nằm trong danh sách mẫu file bí mật mặc định.

Theo ADR-025, cấu hình và state nằm ở phía agent trong `~/.shiro/`, nên file log của session nằm ở `~/.shiro/sessions/<id>/logs/`, không nằm trong repo đích.

Vị trí theo quy tắc phân lớp (Step 016): `secrets.py`, `redaction.py`, `env.py`, `secret_files.py` ở `python/security/` (L1) để mọi lớp trên dùng được. `python/runtime/logging.py` (L6) chỉ cấu hình handler; module ở lớp dưới chỉ gọi `logging.getLogger(__name__)` và không import `shiro.runtime`. Tên module `logging.py` trùng tên module stdlib, nên luôn dùng import tuyệt đối.

Theo ADR-032, `secret:NAME` đọc khoá `NAME` trong `~/.shiro/secrets.json` (object JSON `{tên: key}`); không dùng kho bí mật chỉ có trên một hệ điều hành (Credential Manager, Keychain…). Ghi `secrets.json` khi giao diện đặt key và đặt quyền chỉ cho user hiện tại thuộc [Step 040](STEP_040_http_api_v0.md), vì cần lớp `shiro.platforms` của Step 028.

**Trong phạm vi:**
- `SecretRef`, `SecretValue`, Protocol `SecretStore`, `EnvSecretStore`, `FileSecretStore` (đọc `secrets.json`).
- `Redactor`: giá trị đã đăng ký (gồm token HTTP API) và mẫu key phổ biến (gồm khối khoá riêng PEM), trong một regex hợp nhất; `StreamRedactor` cho output đọc tăng dần.
- `child_env`: env cho process con theo allowlist; key provider của Shiro bị loại trừ khi được cấu hình rõ từng biến; token HTTP API không bao giờ được truyền.
- `is_secret_path` và `SecretFileMatcher`: nhận diện file bí mật theo danh sách mẫu cấu hình được.
- Logging JSON lines, bộ lọc redaction bắt buộc, contextvars session/job, file theo session, stderr.

**Ngoài phạm vi:**
- Gọi Redactor khi ghi event và artifact: [Step 019](STEP_019_session_store.md); khi lắp context: [Step 036](STEP_036_context_manager_v0.md); khi ghi log transport và cassette: [Step 021](STEP_021_provider_transport.md).
- Kiểm secret và tham chiếu `api_key` trong cấu hình; nơi đặt danh sách mẫu file bí mật: [Step 018](STEP_018_layered_config.md). Dùng `child_env` khi chạy process: [Step 028](STEP_028_process_runner_windows.md), [Step 049](STEP_049_mcp_runtime.md).
- Bỏ qua file bí mật khi đọc, liệt kê, tìm kiếm và lắp context: [Step 032](STEP_032_tools_operating_system.md), [Step 033](STEP_033_tools_search_git_read.md), [Step 036](STEP_036_context_manager_v0.md). Hỏi người khi lệnh shell nhắc tới file bí mật: [Step 030](STEP_030_permission_gate.md), [Step 034](STEP_034_tools_shell_run.md).
- Bộ test bảo mật xuyên module: [Step 043](STEP_043_security_test_suite.md).

## 3. Tasks

1. `python/security/secrets.py`:
   - `SecretRef.parse(ref)` chấp nhận đúng hai dạng `env:NAME` và `secret:NAME` (ADR-032) với `NAME` khớp `[A-Za-z_][A-Za-z0-9_]*`. Scheme khác (ví dụ `keychain:`) → `UnsupportedSecretScheme`; chuỗi sai cú pháp → `ValueError`.
   - `SecretValue`: giữ giá trị và nhãn; `reveal()` trả chuỗi thật; `__repr__` và `__str__` trả `[REDACTED:<nhãn>]` để giá trị không lọt qua f-string hay traceback.
   - Protocol `SecretStore` với `get(ref) -> SecretValue` và `referenced_names() -> frozenset[str]`.
   - `EnvSecretStore(environ, redactor)`: đọc biến (Windows không phân biệt hoa thường tên biến). Biến thiếu hoặc rỗng → `SecretNotFoundError(name)`, thông báo chỉ có tên. Trước khi trả về, đăng ký giá trị với `redactor` dưới nhãn là tên biến.
   - `FileSecretStore(path, redactor)` cho `secret:NAME` (mặc định `path = ~/.shiro/secrets.json`): đọc lại file mỗi lần `get` (có thể bỏ qua khi `mtime` và kích thước không đổi), nên key giao diện vừa đặt có hiệu lực ngay, không cần khởi động lại. File thiếu, JSON hỏng, không phải object hoặc thiếu tên → `SecretNotFoundError(name)`, thông báo không chứa nội dung file. Đăng ký giá trị với `redactor` dưới nhãn `secret:<tên>`. Một `SecretStore` gộp chọn store theo scheme, và `referenced_names()` chỉ trả tên biến môi trường.
2. `python/security/redaction.py`, lớp `Redactor`:
   - `register(value, *, label, exportable=True) -> bool`: chuỗi dưới 8 ký tự không được đăng ký (trả `False`, ghi cảnh báo chỉ có nhãn, không có giá trị). `exportable=False` đánh dấu secret không bao giờ được đưa vào env của process con.
   - `scan(text) -> tuple[SecretHit, ...]`: các đoạn khớp kèm nhãn và cờ `exportable` (mẫu dựng sẵn tính là `exportable=True`), cho `child_env` dùng.
   - Mẫu dựng sẵn `[ĐỀ XUẤT]`, bổ sung theo Step 007: `sk-ant-[A-Za-z0-9_-]{20,}`, `sk-[A-Za-z0-9_-]{20,}`, `AIza[0-9A-Za-z_-]{35}`, `(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{36}`, `github_pat_[A-Za-z0-9_]{22,}`, `AKIA[0-9A-Z]{16}`, `(?i)bearer\s+[A-Za-z0-9._~+/=-]{8,}`, và khối khoá riêng PEM `-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----` tới `-----END [A-Z0-9 ]*PRIVATE KEY-----` (nhiều dòng; gồm RSA, EC, OPENSSH, ENCRYPTED; không có dòng END thì che tới hết văn bản, vì output có thể bị cắt).
   - Token của HTTP API là một secret đã đăng ký: Step 040 gọi `register(token, label="http_token", exportable=False)` ngay khi sinh hoặc đọc token, trước khi ghi bất kỳ log nào.
   - Một regex hợp nhất: giá trị đã đăng ký (escape, dài trước ngắn) đứng trước các mẫu, nên khi một secret là chuỗi con của secret khác thì secret dài được che trọn. Biên dịch lại khi `register`; hoán đổi regex dưới một `threading.Lock`.
   - `redact(text) -> str`: thay mỗi đoạn khớp bằng `[REDACTED:<nhãn>]` (nhãn = tên đăng ký hoặc tên mẫu, ví dụ `anthropic_key`).
   - `redact_obj(obj)`: đệ quy dict, list, tuple; che cả khoá và giá trị kiểu `str`, trả bản sao, không sửa input; kiểu khác giữ nguyên; độ sâu tối đa 100 (vượt → `ValueError`); phát hiện vòng tham chiếu → `ValueError`.
   - `stream() -> StreamRedactor` cho output đọc tăng dần (process sống lâu của Step 028, SSE của Step 040): `feed(text) -> str` chỉ trả phần đã che chắc chắn; giữ lại đuôi dài bằng secret đăng ký dài nhất trừ 1 ký tự (một secret có thể bị cắt giữa hai chunk); đang ở trong khối PEM thì giữ lại tới dòng END; `flush() -> str` che và trả phần còn lại khi stream kết thúc.
3. `python/security/env.py`:
   - `DEFAULT_ENV_ALLOWLIST` `[ĐỀ XUẤT]`, chốt theo Step 007: `SYSTEMROOT`, `WINDIR`, `SYSTEMDRIVE`, `COMSPEC`, `PATH`, `PATHEXT`, `TEMP`, `TMP`, `USERPROFILE`, `HOMEDRIVE`, `HOMEPATH`, `USERNAME`, `USERDOMAIN`, `COMPUTERNAME`, `APPDATA`, `LOCALAPPDATA`, `PROGRAMDATA`, `PROGRAMFILES`, `PROGRAMFILES(X86)`, `PROGRAMW6432`, `COMMONPROGRAMFILES`, `COMMONPROGRAMFILES(X86)`, `NUMBER_OF_PROCESSORS`, `PROCESSOR_ARCHITECTURE`, `PROCESSOR_IDENTIFIER`, `OS`, `PSMODULEPATH`.
   - `ALWAYS_DENY_PATTERNS` (glob, không phân biệt hoa thường): `SHIRO_*`, `*_API_KEY`, `*_APIKEY`, `*_TOKEN`, `*_SECRET`, `*_SECRET_*`, `*PASSWORD*`, `*_PASSWD`. Token của HTTP API không bao giờ tới process con: tên biến chứa nó (theo đặc tả Step 003) thuộc `SHIRO_*`, và giá trị của nó đăng ký với `exportable=False` nên bị loại ở bước 3 bên dưới, không có ngoại lệ.
   - `child_env(base_env, allowlist, *, redactor=None, deny_names=(), pass_through=(), overrides=None) -> dict[str, str]` theo [execution-engine](../../architecture/execution-engine.md) §9: key provider của Shiro mặc định bị loại; một key chỉ được truyền khi được cấu hình rõ cho từng biến; token HTTP API không bao giờ được truyền. So khớp tên không phân biệt hoa thường và giữ nguyên cách viết của `base_env`; mục allowlist là tên hoặc `PREFIX_*`. Thứ tự áp dụng:
     1. Lấy biến khớp `allowlist` hoặc có tên trong `pass_through`.
     2. Bỏ biến khớp `ALWAYS_DENY_PATTERNS`, biến trong `deny_names` (gồm `SecretStore.referenced_names()`: các biến chứa key provider của Shiro) và biến có giá trị chứa secret (`redactor.scan(v)` có kết quả); biến có tên trong `pass_through` được giữ lại ở bước này.
     3. Bỏ **luôn** biến có giá trị chứa secret đăng ký với `exportable=False` (token HTTP API), kể cả khi tên nằm trong `pass_through`, và ghi cảnh báo nêu tên biến.
     4. Thêm `overrides`: giá trị chứa secret không xuất được → `ValueError`; chứa secret khác → `ValueError` trừ khi tên nằm trong `pass_through`.
   - `pass_through` là danh sách tên biến do người dùng cấu hình rõ (`security.env_pass_through` của Step 018, nằm trong cấu hình ở phía agent — ADR-025), không bao giờ lấy từ manifest plugin hay tham số của tool; mỗi biến secret được truyền thì ghi một cảnh báo nêu tên biến (không có giá trị). Biến của người dùng không phải secret của Shiro đi qua `allowlist` (ví dụ `ORACLE_DSN` khai trong `env_allowlist` của manifest MCP); tên khớp mẫu cấm (ví dụ `NPM_TOKEN`) cần có trong `pass_through`.
4. `python/security/secret_files.py`:
   - `DEFAULT_SECRET_FILE_PATTERNS` `[ĐỀ XUẤT]`: `.env`, `.env.*`, `*.pem`, `*.key`, `*.pfx`, `*.p12`, `id_rsa*`, `id_ed25519*`, `*.kdbx`, `credentials*.json`, `secrets.json` (file key của Shiro, ADR-032); `DEFAULT_SECRET_FILE_EXCEPTIONS`: `.env.example`, `.env.sample`. Nếu đặc tả HTTP API (Step 003, có trước cổng Step 013) chọn lưu token ra file (nằm dưới `~/.shiro/`, ACL chỉ cho user), thêm tên file đó vào `DEFAULT_SECRET_FILE_PATTERNS` dưới dạng mẫu không có `/`, để Gate hỏi lại khi lệnh shell nhắc tới nó. Danh sách thật lấy từ cấu hình (Step 018); các hằng này là giá trị mặc định.
   - `SecretFileMatcher(patterns, exceptions)` (biên dịch một lần, dùng lại) và hàm `is_secret_path(path, *, patterns=None, exceptions=None) -> bool` (`None` thì dùng mặc định). Chuẩn hoá trước khi so: đổi `\` thành `/`, bỏ `./` đầu, `casefold()` (Windows không phân biệt hoa thường), bỏ dấu chấm và khoảng trắng ở cuối mỗi thành phần khác `.` và `..` (Windows coi `.env.` là `.env`), bỏ hậu tố alternate data stream (`.env::$DATA`, `.env:x`).
   - Mẫu không chứa `/` khớp với tên của bất kỳ thành phần nào trong đường dẫn (cả thư mục, cho an toàn); mẫu chứa `/` khớp với cả đường dẫn tương đối. Mẫu ngoại lệ khớp với tên file và thắng mẫu bí mật. So khớp bằng `fnmatch.fnmatchcase` trên chuỗi đã `casefold`.
   - Docstring ghi rõ: caller truyền đường dẫn **sau** `resolve_path` của Step 029 (tên dài, không phải tên 8.3 như `ENV~1`).
   - Thành phần cuối có ký tự đại diện (`*`, `?`, `[`) được so theo hai chiều: đúng khi một mẫu bí mật khớp nó như một tên thường, hoặc khi nó (dùng như glob) khớp chính chuỗi của một mẫu bí mật. Ví dụ `*.pem` đúng (mẫu `*.pem`), `.env*` đúng (khớp chuỗi `.env`), `*` đúng (thận trọng, vì có thể chọn cả `.env`), `*.md` sai. Nhờ vậy Gate ([Step 030](STEP_030_permission_gate.md), hàm `mentions_secret_file`) tự tách token của lệnh shell theo profile rồi gọi `is_secret_path` cho từng token ([ISSUES I-22](../ISSUES.md#i-22)); Step này không tách lệnh shell.
5. `python/runtime/logging.py`:
   - `JsonLineFormatter`: mỗi record là một dòng JSON (`ensure_ascii=False`), thứ tự trường `ts` (ISO-8601 có múi giờ, mili giây), `level`, `logger`, `session`, `job`, `msg`, `fields` (từ `extra={"fields": {...}}`), `exc` (traceback đã định dạng, nếu có).
   - `RedactionFilter(redactor)`: định dạng message (`record.getMessage()`) rồi che, đặt `record.args = None`; định dạng exception thành `record.exc_text` rồi che và xoá `exc_info`; che `stack_info` và `fields`. Gắn filter vào **từng handler**, không gắn vào logger, vì filter của logger không áp dụng cho record lan truyền từ logger con.
   - `session_var`, `job_var` (`contextvars.ContextVar`, mặc định `None`) và context manager `log_context(session=..., job=...)`. Task asyncio tạo trong ngữ cảnh kế thừa giá trị.
   - `SessionLogRouter(logging.Handler)`: ghi record có `session` đã đăng ký vào `~/.shiro/sessions/<id>/logs/shiro.log` (ADR-025; tạo thư mục `logs/` khi cần, mở file `encoding="utf-8"`, `newline="\n"`); `register_session_log(session_id, logs_dir)` và `unregister_session_log(session_id)` (đóng file). Xoay file khi vượt 20 MiB, giữ 3 bản `[ĐỀ XUẤT]`; lỗi đổi tên file do Windows khoá file → `handleError`, không làm sập tiến trình.
   - `configure_logging(*, redactor, level="INFO", stderr=True)`: gắn handler stderr và router, mỗi handler có `RedactionFilter`. Đặt logger của thư viện HTTP ở mức `WARNING` `[ĐỀ XUẤT]`, vì ở mức DEBUG chúng ghi URL và header. Gọi lại hàm này thì không nhân đôi handler.
   - `install_exception_hooks()`: `sys.excepthook`, `threading.excepthook` và handler exception của event loop asyncio đều ghi qua logger `shiro`.
6. Quy tắc cho mọi Step sau, ghi trong docstring của `python/runtime/logging.py`: ở mức INFO không ghi toàn bộ prompt, response hay nội dung file, chỉ ghi siêu dữ liệu (kích thước, số token, id). Nội dung chỉ được ghi ở mức DEBUG, đã che và cắt còn tối đa 4 KiB.
7. Ghi giới hạn của redaction trong docstring `redaction.py`: chỉ khớp chuỗi nguyên văn và mẫu; secret đã biến đổi (base64, URL-encode, bị xuống dòng giữa chừng) và secret dưới 8 ký tự không được che.
8. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
class SecretStore(Protocol):
    def get(self, ref: str | SecretRef) -> SecretValue: ...
    def referenced_names(self) -> frozenset[str]: ...

class Redactor:
    def register(self, value: str, *, label: str, exportable: bool = True) -> bool: ...
    def scan(self, text: str) -> tuple[SecretHit, ...]: ...   # label, exportable, start, end
    def redact(self, text: str) -> str: ...
    def redact_obj(self, obj: Any) -> Any: ...
    def stream(self) -> StreamRedactor: ...

class StreamRedactor:
    def feed(self, text: str) -> str: ...     # phần đã che chắc chắn; giữ lại đuôi có thể là secret dở
    def flush(self) -> str: ...

def child_env(base_env: Mapping[str, str], allowlist: Iterable[str], *,
              redactor: Redactor | None = None, deny_names: Iterable[str] = (),
              pass_through: Iterable[str] = (), overrides: Mapping[str, str] | None = None) -> dict[str, str]: ...

class SecretFileMatcher:
    def __init__(self, patterns: Iterable[str] = DEFAULT_SECRET_FILE_PATTERNS,
                 exceptions: Iterable[str] = DEFAULT_SECRET_FILE_EXCEPTIONS) -> None: ...
    def is_secret_path(self, path: str | PurePath) -> bool: ...

def is_secret_path(path: str | PurePath, *, patterns: Iterable[str] | None = None,
                   exceptions: Iterable[str] | None = None) -> bool: ...

def configure_logging(*, redactor: Redactor, level: str = "INFO", stderr: bool = True) -> None: ...
def log_context(*, session: str | None = None, job: str | None = None) -> ContextManager[None]: ...
```

**Hành vi:**
- Một `Redactor` cho mỗi process, do Runtime tạo và truyền vào. Không có instance toàn cục ở cấp module ([agent-runtime](../../architecture/agent-runtime.md) §10).
- `redact` là idempotent: che hai lần cho cùng kết quả. Nối các phần trả về của `StreamRedactor.feed` và `flush` bằng đúng `redact` của toàn bộ văn bản, với mọi cách cắt chunk.
- `child_env` theo [execution-engine](../../architecture/execution-engine.md) §9: mặc định không trả biến nào có giá trị chứa secret; biến chứa key provider chỉ được trả khi tên của nó có trong `pass_through` do người dùng cấu hình rõ; biến chứa secret `exportable=False` (token HTTP API) không bao giờ được trả, dù cấu hình thế nào.
- `SecretFileMatcher` và `is_secret_path` chỉ xử lý chuỗi, không đọc đĩa; mẫu rỗng hoặc chứa `..` → `ValueError` khi dựng.

**Xử lý lỗi:**
- `SecretNotFoundError`, `UnsupportedSecretScheme`: thông báo chỉ có tên biến hoặc scheme.
- Lỗi trong formatter hoặc filter → `Handler.handleError`, không làm sập tiến trình và không in record gốc chưa che.

**Bảo mật:**
- Không ghi giá trị secret ở bất kỳ mức log nào, kể cả khi đăng ký thất bại.
- File log nằm trong `~/.shiro/sessions/<id>/logs/` ở phía agent (ADR-025); `~/.shiro/` chỉ user hiện tại đọc được (Step 018). Không có file nào được ghi vào repo đích.

**Giới hạn và hiệu năng:**
- `redact` 1 MiB văn bản với 10 secret đã đăng ký và các mẫu dựng sẵn: dưới 1 giây trên máy dev (ghi số đo thật vào docstring).
- `redact_obj`: độ sâu tối đa 100.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 014 – Khung project và công cụ phát triển (P2-01)](STEP_014_project_skeleton.md): package `python/security`, `python/runtime`, công cụ test.
- [Step 016 – Contracts as code và quy tắc phân lớp package](STEP_016_contracts_as_code.md): quy tắc phân lớp (security L1, runtime L6), `canonical_json`, `RecordingEventSink` cho test.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-023 (đã chốt: mặc định bỏ qua file bí mật; output của mọi tool đi qua Redactor; I-22); quy tắc truyền key cho process con theo execution-engine §9 (mặc định loại, cấu hình rõ từng biến, token HTTP không bao giờ); nguồn của `pass_through` chỉ là cấu hình người dùng ở phía agent (ADR-025); token bắt buộc của HTTP API (ADR-024; cách lưu và phân phối token ở đặc tả của Step 003); vị trí log và state trong `~/.shiro/` (ADR-025). Danh sách mẫu file bí mật mặc định và cách mở ngoại lệ còn `[ĐỀ XUẤT]` ([security](../../architecture/security.md) §4.5). Danh sách allowlist env và mẫu key bổ sung lấy từ kết quả Step 007 khi có. Theo ADR-032, key thứ hai đến từ `~/.shiro/secrets.json` (`secret:NAME`); không dùng kho bí mật chỉ có trên một hệ điều hành.

**Công cụ / môi trường:** Windows (tên biến môi trường không phân biệt hoa thường); không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/security/secrets.py` | `SecretRef`, `SecretValue`, `SecretStore`, `EnvSecretStore`, `FileSecretStore`, các lỗi |
| Module | `python/security/redaction.py` | `Redactor`, mẫu dựng sẵn |
| Module | `python/security/env.py` | `DEFAULT_ENV_ALLOWLIST`, `ALWAYS_DENY_PATTERNS`, `child_env` |
| Module | `python/security/secret_files.py` | Mẫu mặc định, `SecretFileMatcher`, `is_secret_path` |
| Module | `python/runtime/logging.py` | Formatter, filter, contextvars, router file theo session, hook exception |
| Test | `python/tests/unit/security/test_secrets.py`, `test_redaction.py`, `test_env.py`, `test_secret_files.py` | Unit test |
| Test | `python/tests/unit/runtime/test_logging.py` | Định dạng, redaction, định tuyến file |

## 7. Acceptance Criteria

- [ ] AC1. Một secret đã đăng ký (≥8 ký tự), đặt trong message, trong `args`, trong message và traceback của exception, trong `fields` lồng nhau, trong khoá dict và giữa một chuỗi dài, không xuất hiện ở bất kỳ byte nào của output stderr và của file `shiro.log` (test đọc file thô); vị trí của nó là `[REDACTED:<nhãn>]`.
- [ ] AC2. Mỗi mẫu dựng sẵn có ít nhất 2 mẫu dương bị che và 2 mẫu âm giữ nguyên (ví dụ `sk-` đứng một mình, `skeleton`, `AKIA` quá ngắn, từ `Bearer` không kèm token, dòng `-----BEGIN PUBLIC KEY-----`). Khối `-----BEGIN OPENSSH PRIVATE KEY-----` 30 dòng và khối RSA không có dòng END đều bị che trọn, không còn dòng base64 nào của khối.
- [ ] AC3. `StreamRedactor`: một secret đã đăng ký và một khối PEM được cắt ở mọi vị trí có thể thành 2 chunk (và thành chunk 1 ký tự) → nối output của `feed` và `flush` bằng `redact` của toàn văn, không có lúc nào một phần secret lọt ra khỏi `feed`.
- [ ] AC4. `register("abc1234")` (7 ký tự) trả `False`, chuỗi không bị che, log cảnh báo không chứa chuỗi đó.
- [ ] AC5. Secret A là chuỗi con của secret B: văn bản chứa B được che trọn, không còn đuôi nào của B.
- [ ] AC6. `EnvSecretStore.get("env:X")` trả `SecretValue`; `repr`, `str` và f-string của nó không chứa giá trị; sau lời gọi, `redactor.redact` che giá trị đó. Biến thiếu → `SecretNotFoundError` có `X` nhưng không có giá trị; `get("keychain:x")` → `UnsupportedSecretScheme`. `FileSecretStore.get("secret:openai")` trả giá trị trong file tạm; sửa file rồi gọi lại → giá trị mới mà không tạo lại store; file thiếu hoặc JSON hỏng → `SecretNotFoundError` không chứa nội dung file.
- [ ] AC7. Mặc định: `base_env` gồm `Path`, `SystemRoot`, `OPENAI_API_KEY` (đã đọc qua `EnvSecretStore` nên có trong `referenced_names()`) và một biến tên lạ có giá trị là secret đã đăng ký; `allowlist` có cả `OPENAI_API_KEY` → kết quả có `Path`, `SystemRoot`, không có hai biến còn lại.
- [ ] AC8. Cấu hình rõ từng biến: cùng đầu vào với `pass_through=["OPENAI_API_KEY"]` → kết quả có `OPENAI_API_KEY` với đúng giá trị, có một cảnh báo nêu tên biến và không có giá trị; `ANTHROPIC_API_KEY` (cũng là secret của Shiro, không có trong `pass_through`) vẫn bị loại.
- [ ] AC9. Token HTTP API: biến `SHIRO_*` chứa token đăng ký với `exportable=False` không có trong kết quả, kể cả khi tên biến nằm trong cả `allowlist` lẫn `pass_through`, và có cảnh báo; đưa token vào `overrides` → `ValueError`.
- [ ] AC10. Process con thật (`subprocess.run` chạy `python -c` in `json.dumps(dict(os.environ))`) nhận env từ `child_env`: output không chứa tên và giá trị của các secret bị loại ở AC7 và AC9, và có `OPENAI_API_KEY` khi chạy với `pass_through` của AC8.
- [ ] AC11. `is_secret_path` với mẫu mặc định, bảng ít nhất 20 trường hợp: đúng với `.env`, `.ENV`, `config\.env.local`, `.env.` (dấu chấm cuối), `.env::$DATA`, `certs/server.PEM`, `keys\deploy.key`, `id_ed25519`, `vault.kdbx`, `credentials-prod.json`, `C:/Users/u/.shiro/secrets.json`; sai với `.env.example`, `.Env.Sample`, `src/main.py`, `monkey.keyboard`, `docs/env.md`. Có ký tự đại diện: `*.pem`, `.env*`, `*` → đúng; `*.md`, `src/*.py` → sai. `patterns=("*.secret",)` thay danh sách mặc định: `a.secret` đúng, `.env` sai.
- [ ] AC12. Mỗi dòng log là JSON hợp lệ có `ts`, `level`, `logger`, `session`, `job`, `msg`. Record trong `log_context(session="s1", job="job_0001")`, kể cả từ task asyncio tạo bên trong, có đúng hai giá trị đó; ngoài ngữ cảnh thì là `null`.
- [ ] AC13. Record của session `s1` chỉ có trong file của `s1`; record của `s2` không xuất hiện ở đó; record không có session chỉ ra stderr.
- [ ] AC14. `redact` 1 MiB văn bản với 10 secret đã đăng ký mất dưới 1 giây; số đo được ghi trong docstring.
- [ ] AC15. `python -m pytest python/tests/unit/security python/tests/unit/runtime/test_logging.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/security` không import `shiro.runtime`).

## 8. Testing

- **Unit:** parse `SecretRef`; `SecretValue` không lộ giá trị; bảng mẫu dương/âm (gồm khối PEM có và không có dòng END); secret chồng nhau; idempotent; `StreamRedactor` với mọi điểm cắt chunk; `redact_obj` không sửa input, có giới hạn độ sâu, phát hiện vòng; `child_env` với tên khác hoa thường, wildcard và ba trường hợp mặc định / cấu hình rõ / token; bảng `is_secret_path` (AC11), mẫu tuỳ biến, ngoại lệ, token có ký tự đại diện; formatter, filter, contextvars, router, xoay file.
- **Integration:** process con thật nhận env đã lọc (AC10); ghi log từ nhiều task asyncio và hai session đồng thời.
- **Lệnh:** `python -m pytest python/tests/unit/security python/tests/unit/runtime/test_logging.py -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** chạy một script nhỏ ghi log có secret giả, mở `shiro.log` bằng trình soạn thảo, xác nhận mỗi dòng là JSON đọc được và không có secret.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-28 | NOT_STARTED | Theo ADR-032: thêm `secret:NAME` và `FileSecretStore` đọc `~/.shiro/secrets.json`; bỏ hướng keychain của hệ điều hành |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2 |
