# Step 018 – Cấu hình nhiều lớp (P2-03)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-03; [agent-runtime](../../architecture/agent-runtime.md) §4.3; OQ-09; ADR-023 (mục `providers`); ADR-024 (mục `http`); ADR-025; ADR-026, ADR-028, ADR-029 (giá trị mặc định và tên); ADR-034; ADR-036
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Runtime có một đối tượng `Config` bất biến, gộp từ 4 lớp ở phía agent, được validate theo schema và biết lớp (và file) nào đặt từng khoá. Shiro không đọc file cấu hình nào trong repo đích. Cấu hình chứa danh sách provider do người dùng khai báo (ADR-023) và provider được chọn cho session; options gửi kèm request chỉ đổi được các khoá trong allowlist; không lớp nào chứa giá trị secret, kể cả `api_key` và token của HTTP API. Step 026, 030, 036, 038, 041 và 047 đọc cấu hình qua đối tượng này.

## 2. Description

**Theo ADR-036:** Step 010 ở giai đoạn D; định dạng JSON đã chốt ở ADR-031, khoá cấu hình theo contracts.md bản hiện tại và ADR-032, Step 010 đối chiếu lại sau.

ADR-025: cấu hình và state chỉ nằm ở phía agent, trong `~/.shiro/` (tên thư mục, tên package `shiro` và tiền tố env `SHIRO_` theo ADR-029). Shiro không đọc cấu hình từ repo đích, nên không còn lớp `<repo>/.shiro/`. Thứ tự lớp ([agent-runtime](../../architecture/agent-runtime.md) §4.3, lớp sau ghi đè lớp trước):

1. Mặc định (file trong package).
2. Người dùng: `~/.shiro/config.json`, rồi file theo từng dự án `~/.shiro/projects/<project_id>/config.json` (vẫn ở phía agent; cách định danh dự án `[ĐỀ XUẤT · I-23]`).
3. Biến môi trường `SHIRO_<SECTION>__<KEY>`.
4. `options` của request qua HTTP API.

Thông tin của dự án (lệnh test, build, quy ước) lấy từ `AGENTS.md` như dữ liệu, không phải cấu hình ([Step 036](STEP_036_context_manager_v0.md)). Vì không có lớp nào trong repo, repo đích không đặt được provider, quyền, thư mục plugin, `http` hay mẫu file bí mật, và Shiro không cần thêm gì vào `.gitignore` của repo đích.

Định dạng là JSON (ADR-031, đóng OQ-09): đọc bằng module `json` của thư viện chuẩn, không thêm dependency; `null` xoá khoá khi gộp lớp `[ĐỀ XUẤT]`. File sai cú pháp → `ConfigError(parse_error)` kèm đường dẫn, dòng và cột. Theo ADR-032, key thật không nằm trong cấu hình: `api_key` chỉ là tham chiếu, giá trị nằm trong biến môi trường hoặc `~/.shiro/secrets.json` (đọc ở Step 017); `secrets.json` không phải một lớp cấu hình.

ADR-023 (cùng phần cập nhật chốt [ISSUES I-19](../ISSUES.md#i-19), [I-20](../ISSUES.md#i-20)): danh sách provider, mỗi provider có `base_url`, `model`, đúng một `api_key` dạng `env:NAME` hoặc `secret:NAME` (ADR-032; giá trị literal bị từ chối ở mọi lớp) và trường `adapter` mặc định `openai_compatible`; không có `data_policy`. ADR-024: server HTTP bind `127.0.0.1`, token bắt buộc cho mọi endpoint; mục `http` mô tả bind, port và cách phân phối token theo đặc tả của [Step 003](STEP_003_http_api_design.md), không bao giờ chứa giá trị token. Options của request đến qua HTTP, nên chỉ đổi được một tập khoá nhỏ, để không ai leo thang quyền qua API.

Theo quy tắc phân lớp (Step 016), `python/runtime/config.py` ở L6. Thành phần lớp dưới (providers, execution, security) không import `Config`; Runtime truyền section hoặc giá trị cần thiết vào. Thao tác ACL của Windows nằm ở `python/platforms/windows/` (ADR-022).

**Trong phạm vi:**
- Đọc 4 lớp (gồm file theo dự án ở phía agent), gộp, chuyển đổi biến env, áp options của request, validate theo schema, nguồn gốc từng khoá (`explain`).
- Mục `providers`, `session.*`, `http`, mẫu file bí mật (Step 017), shell profile (Step 028), `security.env_pass_through` (Step 017).
- Chặn giá trị secret ở mọi lớp; tạo `~/.shiro/` với quyền chỉ cho user hiện tại; file mặc định và schema cho các section dùng ở P2.

**Ngoài phạm vi:**
- Đọc `AGENTS.md`: [Step 036](STEP_036_context_manager_v0.md). Kiểm ngữ nghĩa provider, gộp hồ sơ từ catalog, dự phòng: [Step 026](STEP_026_model_registry.md). Ngữ nghĩa luật quyền: [Step 030](STEP_030_permission_gate.md). Sinh, lưu và kiểm token HTTP: [Step 040](STEP_040_http_api_v0.md) theo đặc tả Step 003.
- Ghi `config.json` và `secrets.json` khi giao diện thêm provider hay đặt key (ADR-031, ADR-032), và nạp lại cấu hình cho session mới sau khi ghi: [Step 040](STEP_040_http_api_v0.md). Cờ CLI (ADR-022).

## 3. Tasks

1. Đọc ADR-031 và ADR-032. Ghi vào docstring đầu `python/runtime/config.py`: JSON đọc bằng module `json`, tên file (`config.json`, `projects/<project_id>/config.json`), cách xoá khoá bằng `null`; không thêm dependency.
2. Tạo `python/runtime/defaults/config.json` và `python/runtime/defaults/config.schema.json` (JSON Schema 2020-12, `additionalProperties: false` ở mọi cấp; mỗi mục của `providers` tham chiếu `provider_config.json` của Step 016, nên chỉ `id`, `base_url`, `model`, `api_key` là bắt buộc). Khoá ban đầu `[ĐỀ XUẤT]`; Step sau thêm khoá vào schema và file mặc định trong cùng thay đổi:

   | Khoá | Nội dung | Dùng ở |
   |---|---|---|
   | `providers` | danh sách provider theo contracts §7: `id`, `base_url`, `model`, `api_key` (`env:NAME` hoặc `secret:NAME`), `adapter` (mặc định `openai_compatible`), `tier`, `roles`, `context_window`, `max_output`, `pricing`, `capabilities`, `pinned_extra`, `adapter_options`. File mặc định không có provider nào | Step 026 |
   | `session.provider`, `session.fallback_providers` | id provider dùng cho session; id các provider người dùng cho phép dùng thay khi lỗi (mặc định rỗng). Tên khoá `session.*` chốt cùng contracts v1 ([ISSUES I-23](../ISSUES.md#i-23)) | Step 026, 038 |
   | `model_catalog` | danh sách hồ sơ mặc định theo tên model (dữ liệu Step 008): `model`, `tier`, `roles`, `context_window`, `max_output`, `pricing`, `capabilities` | Step 026 |
   | `security` | `mode` (`plan`/`ask`/`auto`, mặc định `ask` — ADR-028), `unattended`, `env_allowlist`, `env_pass_through` (tên biến secret được cấu hình rõ để truyền cho process con, execution-engine §9; token HTTP không bao giờ được truyền), `rules.allow`, `rules.deny`, `secret_files.extra_patterns`, `secret_files.exceptions` | Step 017, 028, 030, 032, 033, 036 |
   | `budget` | `max_tokens`, `max_cost_usd`, `timeout_s`, `max_turns` (giá trị theo OQ-12) | Step 027 |
   | `limits` | `event_payload_bytes`, `artifact_bytes`, `session_artifacts_bytes` | Step 019 |
   | `execution` | `shell.profile` (`powershell` mặc định, `git_bash` tuỳ chọn — ADR-026; tên profile theo quy ước `[a-z0-9_]`), `shell.executables.<profile>` (mặc định của `powershell` là `powershell.exe` 5.1 có sẵn trên Windows; người dùng ghi đè được cho máy đặc biệt), `timeout_s`, `idle_prompt_s`, `max_capture_bytes`, `checkpoint.retention_days` | Step 028, 029, 034 |
   | `transport` | `retry.max_attempts`, `retry.base_delay_s`, `retry.max_delay_s`, `timeouts.*` | Step 021 |
   | `http` | `bind` (mặc định `127.0.0.1`), `port`, `token_delivery` (cách phân phối token theo đặc tả Step 003, ví dụ đường dẫn file trong `~/.shiro/`); không có khoá nào chứa giá trị token | Step 040 |
   | `logging`, `plugins` | `level`; `dirs` | Step 017, 047 |

3. Trong `python/runtime/config.py`, hiện thực interface ở mục 4. Đọc từng lớp:
   - Mặc định: file trong package.
   - Người dùng: `user_dir / "config.json"` (mặc định `user_dir = Path.home() / ".shiro"`, trên Windows là `%USERPROFILE%\.shiro`), rồi `user_dir / "projects" / project_id(workspace) / "config.json"` khi có `workspace`. `user_dir` inject được để test.
   - Env: biến dạng `SHIRO_<SECTION>__<KEY>`, nhiều cấp tách bằng `__` (ví dụ `SHIRO_TRANSPORT__RETRY__MAX_ATTEMPTS`), tên quy về chữ thường. Biến `SHIRO_*` không có `__` (ví dụ `SHIRO_LIVE_TESTS`) không phải cấu hình và bị bỏ qua; vì vậy `providers` và `model_catalog` (list các object) chỉ khai báo được bằng file, còn chọn provider qua env dùng `SHIRO_SESSION__PROVIDER`.
   - Request: mapping lồng nhau, qua `with_request_options`.
   - Không mở file nào nằm trong `workspace` (kể cả `<workspace>/.shiro/`); `workspace` chỉ dùng để tính `project_id`.
   - File thiếu → bỏ qua. File lớn hơn 1 MiB → `ConfigError(file_too_large)`.
4. `project_id(workspace) -> str` `[ĐỀ XUẤT · I-23]`: `final_path` của workspace (resolve symlink và junction), chuẩn hoá `casefold`, rồi `<tên thư mục, chỉ giữ [a-z0-9_-]>-<12 ký tự hex đầu của sha256 đường dẫn>`. Cùng repo viết khác hoa thường cho cùng id; hai repo khác nhau cho id khác nhau. Giới hạn ghi trong docstring: chuyển repo sang đường dẫn khác thì id đổi (phương án khác như dùng remote URL được ghi ở I-23).
5. Gộp: map gộp sâu; list (và mọi giá trị không phải map) thay toàn bộ; `null` xoá khoá. Mỗi khoá lá có `Provenance`; khi một map bị thay hoặc xoá, bỏ provenance của mọi khoá con. Mẫu file bí mật hiệu lực = mẫu mặc định của Step 017 + `security.secret_files.extra_patterns` − `security.secret_files.exceptions` `[ĐỀ XUẤT]`, nên thêm mẫu không làm mất mẫu mặc định.
6. Chuyển kiểu giá trị env theo kiểu của schema tại đường dẫn đó: boolean (`true`/`false`/`1`/`0`, không phân biệt hoa thường), integer, number, string; array/object phải là JSON hợp lệ. Sai kiểu → `ConfigError(invalid_env_value)` nêu tên biến. Đường dẫn không có trong schema → `ConfigError(unknown_key)`. Env không hỗ trợ xoá khoá.
7. Options của request: allowlist cứng trong code (hằng `REQUEST_OPTION_ALLOWLIST`) `[ĐỀ XUẤT]`:
   - `session.provider`: id phải có trong `providers` đã gộp, nếu không → `ConfigError(unknown_provider)`.
   - `budget.max_tokens`, `budget.max_cost_usd`, `budget.timeout_s`, `budget.max_turns`: chỉ được nhỏ hơn hoặc bằng giá trị đã gộp từ 3 lớp đầu.
   - `security.mode`: chỉ được chặt hơn hoặc bằng (`plan` < `ask` < `auto`); `security.unattended`.
   - Denylist cứng mà allowlist không mở được: `security.rules`, `security.env_allowlist`, `security.env_pass_through`, `security.secret_files`, `plugins`, `http`, `providers`, `session.fallback_providers`, `model_catalog` (đổi `base_url` hay `api_key` có thể đẩy code hoặc key tới máy chủ khác). Vi phạm → `ConfigError(option_not_allowed, key)`; `Config` gốc không đổi.
8. Validate kết quả gộp bằng `validate` của Step 016 với `config.schema.json`. Lỗi → `ConfigError(schema_violation)` kèm khoá, lớp và file của giá trị gây lỗi (lấy từ provenance).
9. Chặn giá trị secret ở mọi lớp:
   - `providers[*].api_key` phải là tham chiếu theo cú pháp `SecretRef` của Step 017 (`env:NAME` hoặc `secret:NAME`); literal → `ConfigError(secret_literal)` (ADR-023). Mỗi provider chỉ có một secret là `api_key`: header trong `adapter_options.headers` có tên chứa `key`, `token`, `secret` hoặc `authorization`, hoặc có giá trị mà Redactor che được → `secret_literal`.
   - Khoá tên `token`, `password`, `secret` hoặc kết thúc bằng `_key`, `_token`, `_password`, `_secret` phải là tham chiếu; mọi chuỗi mà `Redactor()` (không đăng ký giá trị, chỉ dùng mẫu) che được bị từ chối → `secret_literal`.
   - Mục `http` không có khoá nào nhận giá trị token; mọi chuỗi trong `http` mà Redactor che được (mẫu key, hoặc token đã đăng ký) → `secret_literal`.
   - Thông báo lỗi có khoá và đường dẫn file, không bao giờ có giá trị.
10. `ensure_user_dir(user_dir) -> UserDirReport`: tạo `user_dir`, `user_dir/projects/` và `user_dir/sessions/` nếu chưa có, với DACL được bảo vệ chỉ gồm SID của user hiện tại (hàm `create_private_dir` mới trong `python/platforms/windows/acl.py`, ctypes: `GetTokenInformation(TokenUser)`, `SetEntriesInAclW`, `SetNamedSecurityInfoW` với `PROTECTED_DACL_SECURITY_INFORMATION`) `[ĐỀ XUẤT]`. Thư mục đã có mà DACL cho phép principal khác đọc → cảnh báo, không tự sửa. Không bao giờ tạo thư mục hay file nào trong repo đích.
11. Cập nhật overview §10 cho thư mục mới `python/runtime/defaults/` ([ISSUES I-06](../ISSUES.md#i-06)).
12. Viết test theo mục 8.
13. Theo ADR-024 và ADR-034: khi nạp, `http.bind` không phải địa chỉ loopback (ví dụ `0.0.0.0`, `::`, IP của card mạng) ở bất kỳ lớp nào → `ConfigError(non_loopback_bind)`. Ghi thêm khoá `transport.timeouts.stream_idle_s` (mặc định 300 `[ĐỀ XUẤT]`) và `execution.background.max_per_session` (mặc định 10 `[ĐỀ XUẤT]`) vào schema.

## 4. Technical Requirements

**Interface:**

```python
class Layer(StrEnum):
    DEFAULT = "default"; USER = "user"; ENV = "env"; REQUEST = "request"

@dataclass(frozen=True, slots=True)
class Provenance:
    key: str                  # "budget.max_turns"
    layer: Layer
    source: str               # đường dẫn file (config chung hoặc file theo dự án), tên biến env, hoặc "request"
    deleted: bool = False

class Config:
    def get(self, key: str, default: Any = MISSING) -> Any: ...     # khoá dạng "a.b.c"
    def section(self, name: str) -> Mapping[str, Any]: ...          # chỉ đọc
    def explain(self, key: str) -> Provenance: ...
    def as_dict(self) -> dict[str, Any]: ...                        # bản sao sâu
    def with_request_options(self, options: Mapping[str, Any]) -> Config: ...
    @property
    def warnings(self) -> tuple[ConfigWarning, ...]: ...

def load_config(workspace: Path | None, *, environ: Mapping[str, str] | None = None,
                user_dir: Path | None = None) -> Config: ...
def project_id(workspace: Path) -> str: ...
def ensure_user_dir(user_dir: Path) -> UserDirReport: ...          # created, private, warnings
```

**Hành vi:**
- `Config` bất biến: `section()` trả `MappingProxyType` lồng nhau; `with_request_options` trả đối tượng mới, đối tượng gốc giữ nguyên. Không có cấu hình toàn cục; mỗi session giữ `Config` của mình.
- `get` khoá không tồn tại và không có `default` → `KeyError` nêu khoá. `explain` khoá chưa từng được đặt → `KeyError`.
- Cùng các file và cùng env thì cho cùng `Config` (tất định). Nội dung của repo đích không ảnh hưởng tới `Config`.

**Xử lý lỗi:**
- `ConfigError(code, key, layer, source, message)` với `code` ∈ {`invalid_syntax`, `schema_violation`, `unknown_key`, `invalid_env_value`, `secret_literal`, `option_not_allowed`, `unknown_provider`, `file_too_large`}. `invalid_syntax` kèm số dòng khi parser cung cấp.
- Thông báo lỗi đi qua Redactor (Step 017) và không bao giờ chứa giá trị nghi là secret.

**Bảo mật:**
- Chỉ file ở phía agent được đọc (ADR-025); allowlist và denylist của options là hằng trong code; không lớp nào chứa giá trị `api_key` hay token HTTP (ADR-023, ADR-024).
- `~/.shiro/` và các thư mục con chỉ user hiện tại đọc được. Không thực thi gì từ file cấu hình (không include, không biểu thức).

**Giới hạn và hiệu năng:**
- Mỗi file cấu hình tối đa 1 MiB. `load_config` dưới 50 ms trên máy dev, không tính lần biên dịch schema đầu tiên.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 016 – Contracts as code và quy tắc phân lớp package](STEP_016_contracts_as_code.md): `validate` JSON Schema, schema `provider_config.json`, quy tắc phân lớp.
- [Step 017 – Secrets, redaction và logging có cấu trúc](STEP_017_secrets_redaction_logging.md): cú pháp `SecretRef` (`env:NAME`, `secret:NAME`), mẫu của `Redactor`, mẫu file bí mật mặc định, logging.

**Phụ thuộc đã cắt (ADR-036):** Step 010: Step 010 ở giai đoạn D; định dạng JSON đã chốt ở ADR-031, khoá cấu hình theo contracts.md bản hiện tại và ADR-032, Step 010 đối chiếu lại sau.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-031 (JSON, đóng OQ-09) và ADR-032 (`secret:NAME`, bố cục `~/.shiro/`), đã chốt; ADR-023 (gồm I-19, I-20), ADR-024, ADR-025, ADR-026 (shell mặc định `powershell.exe` 5.1), ADR-028 (chế độ mặc định `ask`), ADR-029 (tên `shiro`, `~/.shiro/`, tiền tố env `SHIRO_`) đều đã chốt. Các điểm `[ĐỀ XUẤT]` (allowlist options, cách định danh dự án và tên khoá `session.*` theo I-23, `extra_patterns`, ACL của `~/.shiro/`) cần chủ dự án chấp nhận.

**Công cụ / môi trường:** Windows (tên biến env không phân biệt hoa thường, `os.environ` trả tên viết hoa; ACL NTFS); không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/runtime/config.py` | `load_config`, `Config`, `Provenance`, `ConfigError`, `project_id`, `ensure_user_dir` |
| Module | `python/platforms/windows/acl.py` | `create_private_dir`, kiểm DACL (ctypes) |
| Dữ liệu | `python/runtime/defaults/config.json` | Giá trị mặc định cho các khoá P2 (không có provider nào) |
| Schema | `python/runtime/defaults/config.schema.json` | Schema cấu hình, tham chiếu `provider_config.json` của Step 016 |
| Test | `python/tests/unit/runtime/test_config.py`, `python/tests/integration/runtime/test_user_dir_acl.py` | Thứ tự lớp, gộp, env, options, secret, bỏ qua cấu hình trong repo; ACL thật |
| Fixture | `python/tests/fixtures/config/` | File cấu hình mẫu cho từng lớp, một repo giả có `.shiro/config.json` |
| Tài liệu | `docs/architecture/overview.md` §10 | Thư mục `python/runtime/defaults/` |

## 7. Acceptance Criteria

- [ ] AC1. Cùng một khoá được đặt ở cả 4 lớp → giá trị của lớp request; bỏ lần lượt từng lớp trên cùng → giá trị của lớp kế tiếp; `explain` trả đúng lớp và nguồn ở mỗi trường hợp. File `~/.shiro/projects/<project_id>/config.json` thắng `~/.shiro/config.json`, và `explain` trả đường dẫn của file theo dự án.
- [ ] AC2. Gộp: khoá anh em từ lớp dưới vẫn còn sau khi lớp trên ghi đè một khoá trong cùng map; list ở lớp trên thay toàn bộ list ở lớp dưới; giá trị xoá làm khoá biến mất và `explain` báo `deleted=True` kèm lớp đã xoá.
- [ ] AC3. `SHIRO_BUDGET__MAX_TURNS=7` → `7` (int); `SHIRO_SECURITY__MODE=plan` → `"plan"`; `SHIRO_BUDGET__MAX_TURNS=abc` → `invalid_env_value` có tên biến; `SHIRO_FOO__BAR=1` → `unknown_key`; `SHIRO_LIVE_TESTS=1` bị bỏ qua.
- [ ] AC4. `with_request_options({"session": {"provider": "<id có trong providers>"}})` đổi provider của bản mới; id không có → `unknown_provider`. Chấp nhận `security.mode` chặt hơn và `budget.max_turns` nhỏ hơn; từ chối với `option_not_allowed` các khoá `security.rules.allow`, `security.secret_files.extra_patterns`, `security.env_pass_through`, `plugins.dirs`, `http.bind`, `providers`, `session.fallback_providers`, `security.mode` lỏng hơn, `budget.max_turns` lớn hơn. Sau mỗi lần từ chối, `as_dict()` của `Config` gốc không đổi.
- [ ] AC5. `providers[0].api_key: "sk-..."` ở file mặc định, file người dùng hoặc file theo dự án → `secret_literal`; `api_key: "env:OPENAI_API_KEY"` hợp lệ; provider thiếu `api_key` → `schema_violation`; provider không khai `adapter` vẫn hợp lệ (Step 026 dùng mặc định `openai_compatible`). Header `adapter_options.headers.X-Api-Key` → `secret_literal`; `note: "sk-ant-..."` ở bất kỳ file nào → `secret_literal`. Không thông báo lỗi nào chứa chuỗi `sk-`.
- [ ] AC6. `http` mặc định có `bind = "127.0.0.1"`; một chuỗi giống token (chuỗi `Bearer` + 32 ký tự) ở bất kỳ khoá nào của `http`, ở bất kỳ lớp nào → `secret_literal`.
- [ ] AC7. Cấu hình trong repo bị bỏ qua: repo giả có `<repo>/.shiro/config.json` đặt `providers`, `session.provider`, `security.mode: auto`, `http.bind: 0.0.0.0`, `plugins.dirs` → `load_config(workspace=repo)` cho `as_dict()` bằng đúng kết quả khi file đó không tồn tại; không `Provenance` nào có `source` nằm trong repo; cây thư mục của repo (liệt kê đệ quy kèm thời điểm sửa) không đổi sau khi gọi.
- [ ] AC8. Mẫu file bí mật: `extra_patterns: ["*.secret"]` → danh sách hiệu lực có cả mẫu mặc định lẫn `*.secret`; `exceptions: [".env.local"]` bỏ đúng tên đó khỏi kết quả của `is_secret_path`.
- [ ] AC9. Khoá lạ ở file người dùng → `schema_violation` nêu khoá và file; sai kiểu → `schema_violation`; file mặc định validate thành công, có `security.mode = "ask"` (ADR-028), `execution.shell.profile = "powershell"` với executable `powershell.exe` (ADR-026), và không có khoá `data_policy` ở bất kỳ đâu trong schema.
- [ ] AC10. `project_id` cho cùng id với `D:\Work\Repo` và `d:\work\repo`, id khác cho hai repo khác nhau, chỉ chứa `[a-z0-9_-]`. `ensure_user_dir` trên thư mục tạm tạo `projects/` và `sessions/`; DACL được bảo vệ và chỉ có SID của user hiện tại (đọc lại bằng `GetNamedSecurityInfoW` trong test integration).
- [ ] AC11. Gán vào kết quả của `section("budget")` → `TypeError`.
- [ ] AC12. `python -m pytest python/tests/unit/runtime/test_config.py python/tests/integration/runtime/test_user_dir_acl.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC13. `http.bind` là `0.0.0.0` hoặc `::` ở lớp `~/.shiro/config.json`, env hay request → `ConfigError(non_loopback_bind)`; `127.0.0.1` và `::1` hợp lệ (ADR-034).

## 8. Testing

- **Unit:** thứ tự 4 lớp và file theo dự án (bảng tình huống); gộp map, list, xoá; provenance sau khi thay và xoá map; chuyển kiểu env; allowlist, denylist và `session.provider` của options; `api_key` literal ở từng file; header chứa secret; mục `http`; mẫu file bí mật hiệu lực; `project_id`; cấu hình trong repo bị bỏ qua (AC7); giới hạn kích thước file; cú pháp hỏng có số dòng.
- **Integration (Windows):** `ensure_user_dir` trên thư mục tạm, đọc lại DACL thật.
- **Lệnh:** `python -m pytest python/tests/unit/runtime/test_config.py python/tests/integration/runtime/test_user_dir_acl.py -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** khai hai provider trong `~/.shiro/config.json` và một file theo dự án cho một repo thật, gọi `load_config` trong REPL, in `explain("session.provider")` và vài khoá khác, chạy `icacls %USERPROFILE%\.shiro` để xem quyền.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-28 | NOT_STARTED | Theo ADR-031 (JSON) và ADR-032 (`secret:NAME`, `~/.shiro/config.json`): bỏ bảng chọn định dạng, tên file là `config.json` |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 13 và AC13 (từ chối bind khác loopback; khoá stream_idle_s và giới hạn process nền) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2; Bỏ phụ thuộc Step 010 |
