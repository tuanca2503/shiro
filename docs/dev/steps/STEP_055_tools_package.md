# Step 055 – Tool group package

> **Giai đoạn:** E — Nâng cao · **Khối:** P3 — Tool System & Skills · **Phân loại:** Important · **Ánh xạ:** [tool-system](../../architecture/tool-system.md) §4.6; [security](../../architecture/security.md) §4.1 (supply chain), §4.3; ADR-027 (đóng OQ-05); ADR-019; ADR-036
> **Cổng giai đoạn:** [Step 045 – Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2)](STEP_045_phase2_exit_m2.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Agent cài và khôi phục dependency của dự án qua tool có cấu trúc thay vì gõ lệnh tự do: `package.install(manager, packages, dev?)` và `package.restore(manager)`. Hai tool có effects `[exec, network]` nên luôn qua Permission Gate (chế độ `plan` bị chặn, `ask` và `auto` phải hỏi), tôn trọng lockfile/requirements, không chạy với quyền nâng cao, và lưu output thành artifact. Manager được hỗ trợ: pip và dotnet/NuGet; npm chỉ khi có ADR mới thêm stack JavaScript (ADR-027 hoãn React/React Native).

## 2. Description

[tool-system](../../architecture/tool-system.md) §4.6 xếp `package` là tool group Important, effects `exec / network`. Bảng chế độ của [security](../../architecture/security.md) §4.3: `network` là `ask` ở cả `ask` và `auto`, `deny` ở `plan`. Supply chain là một mối đe doạ trong bảng §4.1 (sự cố LiteLLM 3/2026): tool phải nhắc rủi ro này trong mô tả và không cài gói ngoài yêu cầu của job.

Stack theo ADR-027: C#/.NET (NuGet qua `dotnet`), Python (pip); PL/SQL Oracle không có trình quản lý gói chung nên không thuộc Step này. JavaScript/React đang hoãn: chỉ khi có ADR mới đưa vào thì mới thêm `npm` theo cùng mẫu (`npm ci` khi có `package-lock.json`).

Tham số do tool tự dựng thành argv; model không truyền được cờ dòng lệnh. Gate cần thấy lệnh thật: dùng `PermissionHints.resolve_command(args, ctx)` (thiết kế ở Step 053; nếu chưa có thì bổ sung vào `PermissionHints` của Step 031 trong `python/tools/spec.py` theo cùng thiết kế) để Registry điền lệnh đã phân giải vào `PermissionRequest.command` trước khi gọi Gate.

**Trong phạm vi:**
- Manifest `python/plugins/tool_group/package/` với `install`, `restore`; manager `pip`, `dotnet`.
- Kiểm tên/version gói, chặn cờ nguy hiểm, bắt buộc venv cho pip, chặn khi chạy với quyền nâng cao.
- Tôn trọng requirements có hash và `packages.lock.json`.
- Test offline với index/feed cục bộ.

**Ngoài phạm vi:**
- `npm`, `pnpm`, `yarn`: chỉ khi có ADR mới thêm stack JavaScript (khi đó cập nhật Step này hoặc thêm Step chèn).
- Gỡ gói, nâng cấp hàng loạt, quét lỗ hổng dependency: không làm ở Step này.
- Cài tool toàn cục (`dotnet tool install -g`, `npm -g`): bị chặn.

## 3. Tasks

1. Đọc ADR-027 (stack MVP), security §4.1 và §4.3, ADR-019. Ghi danh sách manager được hỗ trợ và lý do vào docstring đầu `python/plugins/tool_group/package/__init__.py`.
2. Tạo manifest và `schemas/`:
   - `install(manager, packages: [{name, version}], dev?: bool, project?: string)` effects `[exec, network]`. `dev` dành cho manager có khái niệm dependency dev (chưa có manager nào như vậy ở MVP); với `pip`, `dotnet` mà `dev: true` → `invalid_arguments`.
   - `restore(manager, project?: string, file?: string)` effects `[exec, network]`.
   - Mỗi tool có ví dụ (định dạng `examples` của contracts v1).
   - Mô tả nêu: rủi ro supply chain; chỉ cài gói mà mục tiêu của job cần; luôn ghim version; output đầy đủ nằm trong artifact.
3. Validate tham số trước khi dựng lệnh:
   - pip: tên khớp `^[A-Za-z0-9][A-Za-z0-9._-]*$` và ký tự cuối là chữ hoặc số; version bắt buộc, khớp `^[0-9][0-9A-Za-z.+!-]*$`.
   - NuGet: id khớp `^[A-Za-z0-9_.-]{1,100}$`; version bắt buộc, khớp `^[0-9][0-9A-Za-z.+-]*$`.
   - Từ chối giá trị bắt đầu bằng `-`, chứa khoảng trắng, `;`, `|`, `&`, URL, đường dẫn (`git+`, `file:`, `..`, `\`). `project`/`file` là đường dẫn tương đối, resolve qua workspace API (Step 029), phải nằm trong `workspace_root`.
4. pip:
   - Bắt buộc venv trong workspace (`.venv\Scripts\python.exe` hoặc đường dẫn cấu hình `package.pip.venv`); không có → `execution_failed` với hint tạo venv bằng `shell.run`. Không bao giờ cài vào Python toàn cục.
   - `restore`: `<venv python> -m pip install -r <file>` (mặc định `requirements.txt`); thêm `--require-hashes` khi file có `--hash=`.
   - `install`: nếu requirements của dự án có hash → từ chối với hint "thêm gói kèm hash vào requirements rồi gọi `package.restore`" `[ĐỀ XUẤT]`; nếu không → `<venv python> -m pip install <name>==<version>`. Tool không sửa file requirements (agent sửa bằng `operating_system.edit`).
   - Index chỉ lấy từ cấu hình (`package.pip.index_url`, `find_links`, `no_index`); các khoá này không ghi đè được bằng options của request (thêm vào danh sách khoá nhạy cảm của Step 018) `[ĐỀ XUẤT]`.
5. dotnet:
   - `restore`: `dotnet restore <sln|csproj>`; có `packages.lock.json` thì thêm `--locked-mode`.
   - `install`: `dotnet add <csproj> package <id> --version <version>`; dự án bật `RestoreLockedMode` → từ chối với hint cập nhật lockfile có chủ đích `[ĐỀ XUẤT]`.
   - Feed theo `nuget.config` của dự án (hành vi của dotnet); ghi rõ trong mô tả rằng feed do repo quyết định.
6. Quyền: nếu process Shiro đang chạy với quyền nâng cao (kiểm qua lớp `python/platforms/windows/`, ví dụ `IsUserAnAdmin`) → `tool_unavailable` với lý do; không bao giờ dùng `runas`, `--user`, `--prefix`, `--target`, `-g`.
7. Chạy qua runner (Step 028) dạng argv, không qua shell, trong `workspace_root`, env theo `child_env` (Step 017; biến proxy/chứng chỉ chỉ khi có trong allowlist cấu hình; key provider và token của HTTP API không bao giờ có trong env), timeout mặc định 600 s (trần cấu hình). Output đầy đủ → artifact; `content` gồm lệnh, exit code và dòng tóm tắt (ví dụ "Successfully installed …"); `data.changed_files` là các file manifest/lock đổi nội dung (so hash trước/sau của `requirements*.txt`, `*.csproj`, `packages.lock.json`).
8. Fixture offline:
   - `python/tests/fixtures/package/pip_index/`: index cục bộ chứa một wheel tối giản tạo bằng `zipfile` trong test (không cần công cụ build); dự án mẫu có `requirements.txt` ghim version và hash.
   - `python/tests/fixtures/package/nuget_feed/`: thư mục feed cục bộ với một `.nupkg` tối giản và `nuget.config` có `<clear/>` + nguồn cục bộ; dự án .NET mẫu.
   - Config test đặt `no_index: true` + `find_links` trỏ fixture; không test nào truy cập internet.
9. Cập nhật tool-system §4.6 (tham số, manager được hỗ trợ) và security §4.1 (biện pháp supply chain của tool); viết test theo mục 8.

## 4. Technical Requirements

**Interface** (tham số tool theo JSON Schema trong `schemas/`):

```python
@dataclass(frozen=True, slots=True)
class PackageSpec:
    name: str
    version: str

def build_install_argv(manager: Literal["pip", "dotnet"], packages: Sequence[PackageSpec],
                       ctx: ToolContext, *, project: str | None = None) -> list[str]: ...
def build_restore_argv(manager: Literal["pip", "dotnet"], ctx: ToolContext, *,
                       project: str | None = None, file: str | None = None) -> list[str]: ...
```

**Hành vi:**
- Lệnh dựng tất định từ tham số và file của dự án; `resolve_command` trả đúng lệnh (argv đã nối) sẽ chạy.
- Không có đường nào để model chèn cờ, URL index hay đường dẫn ngoài workspace.
- Bảng Gate theo effects `[exec, network]`: `plan` → `deny`; `ask` → `ask`; `auto` → `ask`. Luật "duyệt mẫu cho cả phiên" áp được (không phải `destructive`).

**Xử lý lỗi:**
- Tham số sai → `invalid_arguments` có `field`. Thiếu `dotnet` hoặc venv → `tool_unavailable`/`execution_failed` có hint. Lệnh thất bại → `execution_failed` kèm excerpt và `output_ref`. Timeout → `timeout`.

**Bảo mật:**
- Rủi ro chính là supply chain: version bắt buộc, hash được tôn trọng, index chỉ từ cấu hình, mô tả tool nhắc không cài gói ngoài mục tiêu job.
- Không chạy với quyền nâng cao; không cài toàn cục.
- Output được redact (token trong URL index, nếu có, không lộ ra context/event).

**Giới hạn và hiệu năng:**
- Tối đa 20 gói mỗi lần `install` `[ĐỀ XUẤT]`; timeout mặc định 600 s.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 030 – Permission Gate v0 (P2-11)](STEP_030_permission_gate.md): bảng chế độ cho `exec`/`network`, luật phiên, fail-closed.
- [Step 034 – Tool shell.run (P2-10 phần)](STEP_034_tools_shell_run.md): cách chạy lệnh qua runner trong workspace, giới hạn output, kiểm destructive.
- [Step 047 – Plugin loader và validate manifest (P3-01)](STEP_047_plugin_loader.md): manifest group builtin, kích hoạt lười.

**Cổng giai đoạn:** [Step 045 – Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2)](STEP_045_phase2_exit_m2.md).

**Quyết định cần có:** ADR-027 (stack MVP; npm chỉ khi có ADR mới thêm JavaScript).

**Công cụ / môi trường:** Windows; Python có `venv`; .NET SDK cho test NuGet (đánh dấu `requires_dotnet`); không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/plugins/tool_group/package/` (`manifest`, `schemas/`, `pip.py`, `dotnet.py`) | Tool group `package` |
| Module | `python/runtime/config.py` (danh sách khoá nhạy cảm) | Khoá index của pip không ghi đè bằng request |
| Fixture | `python/tests/fixtures/package/` | Index pip và feed NuGet cục bộ, dự án mẫu |
| Test | `python/tests/unit/tools/package/`, `python/tests/integration/tools/test_package.py` | Validate tham số, dựng argv, chạy offline |
| Tài liệu | `docs/architecture/tool-system.md` §4.6, `security.md` §4.1 | Tham số, biện pháp supply chain |

## 7. Acceptance Criteria

- [ ] AC1. Bảng Gate cho `package.install` và `package.restore`: chế độ `plan` → `deny`, `ask` → `ask`, `auto` → `ask` (test qua `ToolRegistry.dispatch` với Gate thật).
- [ ] AC2. `restore(manager="pip")` trên dự án mẫu cài được gói từ index cục bộ; argv có `--require-hashes` và cờ index từ cấu hình test (`--no-index --find-links …`); sau đó `<venv python> -m pip show <gói>` trả exit code 0.
- [ ] AC3. `install(manager="pip", packages=[{name, version}])` cài đúng version từ index cục bộ khi requirements không có hash; khi requirements có hash → từ chối với hint gọi `restore`; thiếu `version` → `invalid_arguments` có `field`.
- [ ] AC4. Mỗi giá trị `-e`, `--user`, `pkg; whoami`, `git+https://x/y`, `..\x`, `file:///c:/x` trong `name` hoặc `version` → `invalid_arguments`; spy trên runner xác nhận không lệnh nào được chạy.
- [ ] AC5. Không có venv → `execution_failed` có hint; giả lập quyền nâng cao (monkeypatch hàm kiểm của lớp platform trả `True`) → `tool_unavailable`.
- [ ] AC6. (Có .NET SDK) `restore(manager="dotnet")` với feed cục bộ thành công; dự án có `packages.lock.json` → argv có `--locked-mode`; `install(manager="dotnet")` thêm `PackageReference` vào csproj và `data.changed_files` liệt kê file csproj.
- [ ] AC7. Output đầy đủ của mỗi lần chạy nằm trong artifact (`output_ref` tồn tại); `content` ≤ `output_limit_chars`; mô tả của hai tool chứa câu nhắc supply chain và câu "chỉ cài gói mà job cần" (test kiểm chuỗi).
- [ ] AC8. `python -m pytest python/tests/unit/tools/package python/tests/integration/tools/test_package.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** regex tên/version cho pip và NuGet; dựng argv cho từng nhánh (hash, lockfile, locked mode, `project`, `file`); `resolve_command`; phát hiện venv; chặn quyền nâng cao; khoá index không ghi đè bằng request.
- **Integration:** venv thật tạo trong thư mục tạm, pip cài từ index cục bộ; `dotnet restore`/`dotnet add package` với feed cục bộ (đánh dấu `requires_dotnet`).
- **Lệnh:** `python -m pytest python/tests/unit/tools/package python/tests/integration/tools/test_package.py -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** trên một repo .NET nội bộ, gửi việc để agent gọi `package.restore` ở chế độ `ask`, xác nhận yêu cầu phê duyệt gửi về client hiển thị đúng lệnh `dotnet restore …`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P3 |
