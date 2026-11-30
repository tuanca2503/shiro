# Step 095 – Plugin loader v0: nạp plugin đi kèm từ manifest

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** ADR-037, ADR-035, ADR-036; [tool-system](../../architecture/tool-system.md) §4.1, §4.6; [contracts](../../design/contracts.md) §1; [overview](../../architecture/overview.md) §10
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Lõi tìm, validate và nạp plugin đi kèm ở `python/plugins/<kind>/<name>/` từ `manifest.json`; bật, tắt được bằng cấu hình; kiểm `depends_on`; cấp `controls`; trả danh sách plugin theo loại cho Runtime. Từ giai đoạn A, mọi tool (kể cả `finish`, `ask_user`) và adapter provider vào hệ thống qua loader này, nên lõi không có dòng code nào của tool (ADR-037).

## 2. Description

ADR-037: lõi không chứa code của tool hay plugin đi kèm nào. Bản trước đăng ký tool group bằng code ở giai đoạn A vì loader đầy đủ (Step 047) nằm ở giai đoạn B. Step này làm phần loader mà giai đoạn A cần: chỉ thư mục `python/plugins/` (luôn tin cậy) và chỉ runtime `python`.

**Trong phạm vi:**
- Schema `manifest.json` v0 theo contracts.md §1 bản hiện tại, ADR-035 và ADR-037: `kind`, `name`, `version`, `shiro_api`, `summary`, `enabled_by_default`, `depends_on`, `runtime.entry`, `controls`; loại `tool-group` có thêm `tools[]` (kể cả `alias`).
- Tìm plugin ở `python/plugins/<kind>/<name>/manifest.json`; tên thư mục `<kind>` là dạng snake_case của trường `kind` (`tool-group` → `tool_group`).
- Bật, tắt bằng `plugins.enabled`, `plugins.disabled` (tên `<kind>:<name>`), ghi đè `enabled_by_default`.
- `depends_on`: plugin đang bật phụ thuộc plugin tắt hoặc không có → lỗi khi nạp, nêu cả hai tên.
- Import entry point của plugin đang bật và kiểm Protocol theo loại (Step 016).
- Cấp `controls` cho plugin đi kèm (danh sách ở mục 4).
- Test phân lớp giữa lõi và `python/plugins/`; đóng gói `python/plugins/` vào wheel.

**Ngoài phạm vi (Step 047, giai đoạn B):** thư mục của người dùng (`plugins.dirs`), quy tắc tin cậy (OQ-15, Step 046), kiểm `shiro_api` theo dải tương thích, nạp lười, đóng băng registry, cấp `controls` cho plugin ngoài.

## 3. Tasks

1. Viết schema manifest v0 `python/runtime/schemas/plugin_manifest.json` (JSON Schema 2020-12, `additionalProperties: false` ở cấp trên) và validate bằng validator của Step 016. Loại có bên dùng ở giai đoạn A: `tool-group`, `provider`; các loại khác của ADR-035 vẫn được đọc và validate.
2. Trong `python/runtime/plugins.py`, viết `discover(root) -> list[PluginManifest]`, sắp theo `(kind, name)`. Hai plugin cùng `<kind>:<name>`, hoặc thư mục loại không khớp trường `kind` → `PluginLoadError` nêu đường dẫn.
3. Viết `resolve(manifests, plugins_cfg) -> list[PluginManifest]`: áp `plugins.enabled` / `plugins.disabled` (Step 018); tên trong cấu hình không khớp plugin nào → lỗi cấu hình nêu tên; kiểm `depends_on` cho mọi plugin đang bật.
4. Viết `load(manifest) -> LoadedPlugin`: import thư mục plugin như một package dưới tên riêng `shiro_plugins.<kind>.<name>` (`importlib`, có `submodule_search_locations` để plugin import tương đối giữa các file của nó), lấy object theo `runtime.entry` (`module:object`, module tính từ thư mục plugin), kiểm Protocol theo loại. Lỗi khi import hay sai Protocol → `PluginLoadError`; plugin đi kèm hỏng là lỗi hệ thống, session không được tạo.
5. Cấp `controls`: plugin đi kèm nhận đúng các control đã khai; giá trị lạ → `PluginLoadError`. Truyền `controls` cho `ToolRegistry.register_group` (Step 031).
6. Viết `load_bundled(config) -> dict[str, list[LoadedPlugin]]` theo loại, tất định, gọi một lần khi dựng session; Runtime (Step 038) dùng kết quả để đăng ký tool group và chọn provider.
7. Viết test phân lớp bằng AST: (a) không module nào trong `python/` ngoài `python/plugins/` và `python/tests/` import `shiro.plugins` hay `shiro_plugins`; (b) mọi file `.py` trong `python/plugins/` chỉ import `shiro.contracts` và thư viện chuẩn.
8. Khai `python/plugins/**` là `package-data` trong `python/pyproject.toml` (không thêm vào danh sách `packages` của lõi); kiểm wheel có thư mục này.
9. Viết test theo mục 8 với plugin giả trong `python/tests/fixtures/plugins/`.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class PluginManifest:
    kind: str                       # "tool-group" | "provider" | "context-strategy" | ...
    name: str                       # ^[a-z0-9_]+$
    version: str
    shiro_api: str                  # v0: phải bằng "0.1"
    summary: str                    # ≤ 120 ký tự
    enabled_by_default: bool
    depends_on: tuple[str, ...]     # "<kind>:<name>"
    entry: str                      # "module:object"
    controls: frozenset[str]
    path: Path
    body: Mapping[str, Any]         # phần riêng theo loại, ví dụ tools[]

@dataclass(frozen=True)
class LoadedPlugin:
    manifest: PluginManifest
    obj: object                     # hiện thực Protocol của loại

def discover(root: Path) -> list[PluginManifest]: ...
def resolve(manifests: Sequence[PluginManifest], plugins_cfg: PluginsConfig) -> list[PluginManifest]: ...
def load(manifest: PluginManifest) -> LoadedPlugin: ...
def load_bundled(config: Config) -> dict[str, list[LoadedPlugin]]: ...
```

**Control:** `finish` (phát tín hiệu kết thúc job), `ask_user`, `catalog` (catalog tool và gọi tool qua lõi), `jobs`, `skills`, `planning`, `memory`, `models`. Giai đoạn A chỉ dùng `finish` và `ask_user` (plugin `agent`, Step 031). Control khác được thêm ở Step dùng nó.

**Hành vi:**
- Tất định: cùng thư mục và cấu hình cho cùng danh sách, cùng thứ tự.
- Danh sách plugin cố định trong một session (ADR-005, ADR-035).
- `shiro_api` v0 chỉ chấp nhận `"0.1"`; dải tương thích ở Step 047.

**Bảo mật:**
- Step này chỉ nạp từ `python/plugins/`; không đọc thư mục plugin nào trong repo đích (ADR-025).
- `controls` chỉ cấp cho plugin đi kèm; plugin không tự cấp quyền cho mình.
- Thông báo lỗi nạp đi qua Redactor (Step 017).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 016 – Contracts as code và quy tắc phân lớp package](STEP_016_contracts_as_code.md): Protocol theo loại plugin, validator JSON Schema, test phân lớp.
- [Step 018 – Cấu hình nhiều lớp (P2-03)](STEP_018_layered_config.md): khoá `plugins.enabled`, `plugins.disabled`.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-035, ADR-037; contracts.md §1 bản hiện tại.

**Công cụ / môi trường:** Không có yêu cầu riêng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/runtime/plugins.py` | `discover`, `resolve`, `load`, `load_bundled` |
| Schema | `python/runtime/schemas/plugin_manifest.json` | Manifest v0 |
| Cấu hình | `python/pyproject.toml` | `package-data` cho `python/plugins/**` |
| Thư mục | `python/plugins/` | Gốc của plugin đi kèm, `README.md` nêu quy tắc ADR-037 |
| Test | `python/tests/unit/runtime/test_plugins_v0.py`, `python/tests/unit/test_layering_plugins.py`, `python/tests/fixtures/plugins/` | Loader, phân lớp, plugin giả |

## 7. Acceptance Criteria

- [ ] AC1. Với fixture có 3 plugin (`tool-group`, `provider`, `context-strategy`): `discover` trả 3 manifest theo thứ tự `(kind, name)`; thư mục `tool_group/x` có `kind: provider` → `PluginLoadError` nêu đường dẫn; hai plugin cùng `<kind>:<name>` → `PluginLoadError`.
- [ ] AC2. `plugins.disabled: ["tool-group:git"]` → kết quả không có `git`; `plugins.enabled` bật được plugin có `enabled_by_default: false`; tên không tồn tại trong cấu hình → lỗi cấu hình nêu tên.
- [ ] AC3. Plugin A khai `depends_on: ["tool-group:b"]`, tắt B → `PluginLoadError` nêu cả A và B; bật lại B → nạp được.
- [ ] AC4. Thiếu entry point hoặc object sai Protocol → `PluginLoadError`; plugin dùng import tương đối giữa các file của nó nạp được.
- [ ] AC5. Khai `controls: ["nope"]` → `PluginLoadError`; group khai `controls: ["ask_user"]` có `ctx.ask_user`, group không khai thì `ctx.ask_user is None`.
- [ ] AC6. Test phân lớp: thêm `import shiro.plugins` vào một module lõi giả → test fail; plugin giả import `shiro.runtime` → test fail; repo thật pass.
- [ ] AC7. `python -m pytest python/tests/unit/runtime/test_plugins_v0.py python/tests/unit/test_layering_plugins.py -q` pass; `ruff check .` và `ruff format --check .` sạch; wheel dựng từ `python/` có thư mục `plugins/`.

## 8. Testing

- **Unit:** `discover`, `resolve` (bật, tắt, tên lạ, `depends_on`), `load` (entry point, Protocol, import tương đối), `controls`, phân lớp.
- **Lệnh:** `python -m pytest python/tests/unit/runtime/test_plugins_v0.py python/tests/unit/test_layering_plugins.py -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** dựng wheel bằng `python -m build python`, liệt kê file trong wheel và xác nhận có `plugins/`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-30 | NOT_STARTED | Tạo Step theo ADR-037 |
