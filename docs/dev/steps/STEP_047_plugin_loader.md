# Step 047 – Plugin loader và validate manifest (P3-01)

> **Giai đoạn:** B — Plugin hoá và nhóm công việc · **Khối:** P3 — Tool System & Skills · **Phân loại:** Core · **Ánh xạ:** P3-01; ADR-004, ADR-006; [agent-runtime](../../architecture/agent-runtime.md) §4.4, §9; [contracts](../../design/contracts.md) §1; [tool-system](../../architecture/tool-system.md) §3, §4.4, §5; ADR-036
> **Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Khi session bắt đầu, lõi tìm plugin chỉ trong các thư mục được phép, đọc và validate manifest (schema và `shiro_api`), kiểm tin cậy theo ADR của Step 046, rồi đăng ký metadata vào registry mà không import code và không khởi động process nào. Module Python của plugin chỉ được import ở lần dùng đầu tiên. Plugin đi kèm ở `python/plugins/` đã nạp bằng loader v0 từ giai đoạn A (Step 095); Step này mở rộng loader sang thư mục của người dùng, quy tắc tin cậy, kiểm `shiro_api` theo dải và nạp lười. Hành vi của plugin đi kèm không đổi.

## 2. Description

**Theo ADR-036:** Step 010 ở giai đoạn D; schema manifest do Step này định nghĩa theo contracts.md §1 bản hiện tại, ADR-031 và ADR-035.

[agent-runtime](../../architecture/agent-runtime.md) §4.4 quy định: quét thư mục được phép → đọc manifest → validate schema và version → đăng ký metadata; không import code, không khởi động MCP server cho tới lần dùng đầu; manifest lỗi bị bỏ qua kèm cảnh báo, lõi vẫn chạy. [security](../../architecture/security.md) §4.6 và ADR đóng OQ-15 (Step 046) quy định nguồn được phép, ghi version và cảnh báo khi plugin đổi. Theo ADR-025, cấu hình và state chỉ nằm ở phía agent (`~/.shiro/`): thư mục plugin chỉ đến từ thư mục builtin của Shiro và `plugins.dirs` trong cấu hình người dùng; Shiro không đọc cấu hình từ repo đích nên repo không thêm được thư mục plugin.

Bố trí theo quy tắc phân lớp của Step 016: loader nằm ở `python/runtime/plugins.py` (lớp runtime); `python/tools/registry.py` (lớp tools) không được import runtime. Vì vậy registry chỉ biết một Protocol `GroupActivator` khai báo trong `python/tools/`, còn loader hiện thực và inject vào `[ĐỀ XUẤT]`.

Loader chạy một lần khi session bắt đầu ([lifecycle](../../design/lifecycle-and-data-flow.md) §1). Registry bị đóng băng sau đó, nên danh sách tool của session không đổi kể cả khi file plugin trên đĩa đổi. Đây là điều kiện để giữ tool definitions cố định trong phiên (ADR-005).

**Trong phạm vi:**
- Tìm plugin, đọc manifest JSON (ADR-031), validate schema, kiểm `shiro_api`, kiểm tin cậy, ghim version và digest, cảnh báo khi đổi.
- Loại plugin: `tool-group` runtime `python` (đăng ký đầy đủ và kích hoạt lười); `skill` và `hook` (tìm, kiểm tin cậy, validate phần chung, chuyển cho handler theo loại).
- Chuyển plugin đi kèm (Step 095) sang nạp lười.
- Event `plugin_loaded`, `plugin_failed`.

**Ngoài phạm vi:**
- Runtime `mcp`: manifest được validate nhưng bị bỏ qua với lý do `unsupported_runtime` cho tới [Step 049](STEP_049_mcp_runtime.md).
- Đọc frontmatter `SKILL.md` và Skill Registry: [Step 052](STEP_052_skills_system.md). Thực thi hook: [Step 051](STEP_051_hook_bus.md).
- Loại `team`, `workflow`, `provider`: [Step 076](STEP_076_team_registry_plugins.md), [Step 078](STEP_078_workflow_large_project.md) và các Step sau; ở đây bỏ qua với lý do `unsupported_kind`.
- Meta-tool khám phá: [Step 048](STEP_048_tool_discovery.md). Bộ conformance: [Step 050](STEP_050_plugin_conformance.md).

## 3. Tasks

1. Đọc ADR đóng OQ-15 và kết luận về cấu trúc thư mục, tên file manifest của Step 046; đọc ADR-031 (JSON) và contracts v1 §1 (Step 010). Ghi các quy tắc đã chọn (nguồn, thứ tự ưu tiên, cách tính digest, nơi lưu bản ghim, hành vi khi đổi) vào docstring đầu `python/runtime/plugins.py`.
2. Định nghĩa trong `python/runtime/plugins.py`: enum `PluginSource` (`builtin` — đi kèm Shiro; `user` — thư mục khai trong `plugins.dirs` của `~/.shiro/`; không có nguồn từ repo đích, ADR-025); dataclass frozen `PluginRecord{kind, name, version, shiro_api, path, source, digest, manifest}`; `ScanReport{records, skipped: list[SkippedPlugin{path, reason, detail}], warnings}`.
3. Hiện thực `discover(dirs) -> list[Path]`: duyệt đúng một cấp thư mục con của mỗi thư mục được phép; nhận thư mục có file manifest (tên theo ADR Step 046) hoặc có `SKILL.md`; resolve đường dẫn và bỏ thư mục symlink/junction trỏ ra ngoài thư mục gốc được phép; bỏ thư mục ẩn; sắp xếp tất định theo (thứ tự nguồn, tên).
4. Đọc manifest bằng module `json` của thư viện chuẩn, cùng hàm đọc với Step 018. File vượt giới hạn kích thước hoặc parse lỗi → `SkippedPlugin(reason="parse_error")`.
5. Validate bằng JSON Schema của từng loại trong `python/contracts/schemas/` (Step 016). Hàm validate thuần cho manifest `tool-group` (Task 5–7) đặt ở `python/tools/manifest.py` `[ĐỀ XUẤT · ISSUES I-05]` để bộ conformance (Step 050, lớp tools) dùng lại mà không import `shiro.runtime`. Nếu thiếu schema cho `hook` hoặc phần chung của `skill`, đề xuất bổ sung contracts (tăng `shiro_api` minor nếu không tương thích) trước khi code. Kiểm thêm: `name` khớp `^[a-z0-9_]+$`; `summary` ≤120 ký tự; tên tool duy nhất trong group; `effects` ⊆ {`read`, `write`, `exec`, `network`, `destructive`}; `runtime.entry` khớp `module:attr`; `timeout_s`, `output_limit_chars` không vượt trần trong config.
6. `input_schema_ref`: resolve tương đối với thư mục plugin; từ chối `..`, đường dẫn tuyệt đối, ký tự ổ đĩa, UNC; file phải tồn tại trong thư mục plugin; nội dung là JSON Schema hợp lệ (`check_schema` của thư viện chọn ở Step 016). Đọc file JSON lúc quét là đọc dữ liệu, không phải import code.
7. Kiểm `shiro_api`: hằng `SUPPORTED_SHIRO_API` trong `python/runtime/plugins.py`. Trước 1.0 phải khớp đúng `major.minor` (contracts: thay đổi không tương thích làm tăng minor). Không khớp → `incompatible_shiro_api`.
8. Hiện thực `TrustPolicy` theo ADR Step 046: thư mục phải là thư mục builtin của Shiro hoặc thuộc `plugins.dirs` trong cấu hình người dùng (`~/.shiro/`, ADR-025); không quét thư mục nào khác, kể cả thư mục bên trong repo đích mà người dùng chưa khai; tính digest theo ADR (sha256 trên danh sách đường dẫn tương đối đã sắp xếp + nội dung, bỏ thư mục cache theo ADR, có trần kích thước); đọc/ghi bản ghim (file JSON do Shiro quản lý trong `~/.shiro/`, vị trí cụ thể theo ADR Step 046, ghi nguyên tử: file tạm + `os.replace`). Lần đầu: ghi bản ghim. Version hoặc digest đổi: cảnh báo + event, rồi nạp hay từ chối đúng như ADR.
9. Trùng tên: tên của group builtin là tên dành riêng; plugin khác trùng tên bị bỏ với lý do `duplicate_name`. Giữa các nguồn không phải builtin: giữ plugin của nguồn ưu tiên cao hơn theo ADR, bỏ plugin còn lại.
10. Mở rộng `python/tools/registry.py` (Step 031): `register_group_meta(meta: GroupMeta, activator: GroupActivator)`, `freeze()`; đăng ký sau `freeze()` → `RegistryFrozenError`. Giữ `register_group` cho test. `ToolSpec` dựng từ manifest: summary, description, input_schema, effects, pinned_candidate, timeout_s, output_limit_chars, examples (nếu contracts v1 có trường này).
11. Hiện thực `PythonGroupActivator` trong `python/runtime/plugins.py`: lần dispatch đầu tới group → `importlib.import_module` + `getattr`; kiểm object hiện thực Protocol `ToolGroup` của Step 031 (`invoke(tool, args, ctx)`); tên tool mà object công bố (`specs()`, hoặc `describe()` theo tool-system §5) phải khớp manifest (lệch → `describe_mismatch`). Mỗi group kích hoạt tối đa một lần mỗi session (`asyncio.Lock`). Mọi exception khi import hoặc `describe()` được bắt tại ranh giới: group chuyển `unavailable` cho tới hết session, mọi lời gọi sau trả `ToolResult` `tool_unavailable`, không import lại.
12. `PluginLoader.load_session(...)`: `scan()` → `register_all()` với handler theo loại → `registry.freeze()`. Gọi từ Runtime khi tạo session (sửa `python/runtime/session.py` của Step 038). Thêm Protocol `KindHandler`; Step 051 và 052 đăng ký handler cho `hook` và `skill`; trước đó record của hai loại này được giữ trong `ScanReport` và báo `handler_missing` ở mức cảnh báo.
13. Phát event cho mỗi plugin: `plugin_loaded` (`stage: registered | activated`, name, kind, version, source, digest, `changed_from` nếu đổi) và `plugin_failed` (path, reason, detail đã redact). Mỗi plugin bị bỏ cũng ghi một dòng log cảnh báo.
14. Chuyển plugin đi kèm (Step 095) sang nạp lười: lúc mở session chỉ đọc manifest và đăng ký metadata; module của plugin chỉ được import ở lần dùng đầu. Mô tả của `shell.run` cần nêu profile đang dùng (ADR-026: mặc định `powershell` chạy `powershell.exe` 5.1, `git_bash` tuỳ chọn): cho phép placeholder `{shell_profile}` trong description, chỉ placeholder thuộc danh sách trắng, điền lúc đăng ký `[ĐỀ XUẤT]`.
15. Cập nhật [overview](../../architecture/overview.md) §10 (thư mục `python/plugins/tool_group/`, ISSUES I-06) và agent-runtime §4.4 nếu chi tiết khác tài liệu.
16. Viết test theo mục 8.

## 4. Technical Requirements

**Interface** (tên có thể chỉnh theo contracts v1, giữ đủ thao tác):

```python
class PluginLoader:
    def scan(self) -> ScanReport: ...                     # chỉ đọc file; không import, không spawn
    def register_all(self, report: ScanReport, *, tools: ToolRegistry,
                     handlers: Mapping[str, KindHandler]) -> None: ...
    def load_session(self, *, tools: ToolRegistry,
                     handlers: Mapping[str, KindHandler]) -> ScanReport: ...

class TrustPolicy(Protocol):
    def evaluate(self, record: PluginRecord, pins: PinStore) -> TrustDecision: ...  # allow | warn | reject

class GroupActivator(Protocol):           # khai báo ở python/tools, hiện thực ở python/runtime
    async def activate(self, group: str) -> ToolGroup: ...   # ToolGroup: Protocol của Step 031

class KindHandler(Protocol):
    kind: str
    def validate(self, record: PluginRecord) -> list[str]: ...
    def register(self, record: PluginRecord) -> None: ...
```

**Hành vi:**
- `scan()` tất định: cùng thư mục và cùng nội dung cho cùng `ScanReport` và cùng bytes tool definitions ở L0 (serialize tất định của Step 016).
- Registry đóng băng sau `load_session`. Thay đổi file plugin trong lúc session chạy chỉ có hiệu lực ở session sau.
- Plugin Python chỉ truy cập hệ thống qua `ctx` (tool-system §5); loader không cấp thêm quyền nào.
- Metadata (summary, description, schema, effects) luôn lấy từ manifest; thông tin plugin công bố khi kích hoạt chỉ dùng để đối chiếu, không ghi đè manifest.

**Xử lý lỗi:**
- Lỗi của một plugin không ảnh hưởng plugin khác và không làm session thất bại. Tập lý do: `parse_error`, `schema_invalid`, `schema_ref_outside_plugin`, `incompatible_shiro_api`, `untrusted_source`, `digest_changed` (khi ADR chọn từ chối), `duplicate_name`, `unsupported_kind`, `unsupported_runtime`, `handler_missing`, `import_failed`, `describe_mismatch`.
- Không ghi được bản ghim (khoá file, hết đĩa): cảnh báo + event, plugin vẫn xử lý theo lần ghim cũ; không làm session thất bại.

**Bảo mật:**
- Không import, không spawn khi quét (test `sys.modules` và bộ đếm runner).
- Mô tả trong manifest được đưa vào L0/L2, nên chỉ nạp từ nguồn tin cậy theo ADR OQ-15. `plugins.dirs` chỉ đến từ cấu hình phía agent: không ghi đè được bằng options của request (Step 018) và không đến từ repo đích (ADR-025).
- Mọi đường dẫn lấy từ manifest được resolve và phải nằm trong thư mục plugin; symlink/junction ra ngoài bị từ chối.

**Giới hạn và hiệu năng** (cấu hình được) `[ĐỀ XUẤT]`:
- Manifest ≤256 KiB, mỗi file schema ≤256 KiB, ≤200 plugin mỗi thư mục, dữ liệu tính digest ≤50 MiB mỗi plugin.
- Quét 50 manifest (không tính digest lần đầu) dưới 1 giây trên máy dev; test hiệu năng chỉ fail khi chậm hơn 2 lần ngưỡng.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 018 – Cấu hình nhiều lớp (P2-03)](STEP_018_layered_config.md): khoá `plugins.dirs`, hàm đọc JSON (ADR-031), chặn request ghi đè khoá nhạy cảm.
- [Step 031 – Tool Registry v0 và tool điều khiển cơ bản](STEP_031_tool_registry.md): `ToolSpec`, `ToolRegistry`, `ToolContext`, dispatch qua Gate.
- [Step 046 – Nghiên cứu T9: ranh giới mở rộng và tin cậy plugin; chốt OQ-15](STEP_046_research_extension_trust.md): ADR tin cậy, cấu trúc thư mục, tên file manifest, cách tính digest.
- [Step 095 – Plugin loader v0: nạp plugin đi kèm từ manifest](STEP_095_plugin_loader_v0.md): loader v0 mà Step này mở rộng.

**Phụ thuộc đã cắt (ADR-036):** Step 010: Step 010 ở giai đoạn D; schema manifest do Step này định nghĩa theo contracts.md §1 bản hiện tại, ADR-031 và ADR-035.

**Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md).

**Quyết định cần có:** ADR đóng OQ-15 (Step 046); ADR-031 (JSON, đã chốt).

**Công cụ / môi trường:** Windows (test junction bằng `mklink /J`); không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/runtime/plugins.py` | `PluginLoader`, `TrustPolicy`, `PinStore`, `PythonGroupActivator`, `KindHandler`, `ScanReport` |
| Module | `python/tools/registry.py` | `register_group_meta`, `freeze`, Protocol `GroupActivator` |
| Module | `python/tools/manifest.py` | Hàm validate thuần cho manifest `tool-group` (dùng chung với Step 050) |
| Manifest | `python/plugins/*/*/manifest.json` (cập nhật) | Plugin đi kèm qua schema đầy đủ của Step này |
| Schema | `python/contracts/schemas/` | Schema manifest còn thiếu (nếu có) |
| Test | `python/tests/unit/runtime/test_plugins.py` | Unit test loader, tin cậy, kích hoạt lười |
| Fixture | `python/tests/fixtures/plugins/` | 50 manifest hợp lệ, 10 manifest lỗi, plugin ngoài allowlist, junction |
| Tài liệu | `docs/architecture/overview.md` §10, `agent-runtime.md` §4.4 | Cập nhật bố cục và chi tiết loader |

## 7. Acceptance Criteria

- [ ] AC1. Với 50 manifest fixture (entry trỏ tới module ném exception nếu bị import): `load_session()` đăng ký đủ 50 group; tập `sys.modules` trước và sau không khác nhau ở module nào của fixture; bộ đếm lời gọi runner = 0.
- [ ] AC2. Plugin đặt trong thư mục không thuộc allowlist, kể cả `<workspace>/.shiro/plugins/` và mọi thư mục khác trong repo đích chưa được khai ở `~/.shiro/`, không được quét (bộ đếm đọc file manifest của thư mục đó = 0). Plugin qua junction nằm trong thư mục được phép nhưng trỏ ra ngoài → `ScanReport` ghi `untrusted_source`, có event `plugin_failed`. `tool_groups` của registry không chứa các tên này.
- [ ] AC3. Mỗi manifest trong 10 manifest lỗi (parse lỗi, thiếu `name`, `summary` 121 ký tự, effects lạ, `input_schema_ref` là `..\x.json`, đường dẫn tuyệt đối, JSON Schema không hợp lệ, `shiro_api` không khớp, trùng tên group builtin, `kind` lạ) bị bỏ với đúng lý do ở mục 4; các plugin hợp lệ trong cùng thư mục vẫn được đăng ký; `load_session()` không ném exception.
- [ ] AC4. Lần nạp đầu ghi bản ghim (version + digest). Sửa một byte trong file của plugin rồi mở session mới → event có `changed_from`, cảnh báo trong `ScanReport`, và plugin được nạp hoặc bị từ chối đúng như ADR Step 046 (test cho nhánh ADR chọn).
- [ ] AC5. Lần dispatch đầu tới group đăng ký lười import module đúng 1 lần (bộ đếm); module lỗi khi import → `ToolResult.error.code == "tool_unavailable"` cho lần gọi đó và 3 lần gọi sau, không import lại, đúng 1 event `plugin_failed`.
- [ ] AC6. Sau khi chuyển sang manifest: `python -m pytest python/tests/unit/tools/operating_system python/tests/unit/tools/search python/tests/unit/tools/git python/tests/unit/tools/shell python/tests/integration/tools/test_shell_run.py -q` pass mà không sửa test; bytes tool definitions L0 giống hệt file golden ghi trước khi chuyển.
- [ ] AC7. Sau `load_session()`: `register_group_meta` → `RegistryFrozenError`; sửa manifest trên đĩa trong lúc session chạy không làm đổi bytes tool definitions của session đó.
- [ ] AC8. Options của request cố thêm thư mục plugin → bị Step 018 từ chối; plugin trong thư mục đó không được đăng ký.
- [ ] AC9. `python -m pytest python/tests/unit/runtime python/tests/unit/tools -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/tools` không import `shiro.runtime`).

## 8. Testing

- **Unit:** discover (độ sâu, thư mục ẩn, junction); parse và validate từng lý do lỗi; `shiro_api`; trust và bản ghim (lần đầu, đổi version, đổi digest, file ghim hỏng); trùng tên; kích hoạt lười (một lần, lỗi import, `describe_mismatch`, đồng thời 10 lời gọi đầu tiên chỉ import một lần); freeze; tất định (hai lần quét cho cùng bytes).
- **Integration:** session thật với 4 group cơ bản qua manifest; chạy lại test của Step 032–034.
- **Lệnh:** `python -m pytest python/tests/unit/runtime/test_plugins.py python/tests/unit/tools -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đặt một plugin vào thư mục chưa cấu hình, mở session, xác nhận log có cảnh báo `untrusted_source` và group không xuất hiện.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn B, khối P3; Bỏ phụ thuộc Step 010 |
| 2026-11-30 | NOT_STARTED | Theo ADR-037: plugin đi kèm ở `python/plugins/`, thêm phụ thuộc Step 095 |
