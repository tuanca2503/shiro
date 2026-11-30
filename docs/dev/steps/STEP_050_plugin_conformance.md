# Step 050 – Bộ conformance cho plugin (P3-04)

> **Giai đoạn:** B — Plugin hoá và nhóm công việc · **Khối:** P3 — Tool System & Skills · **Phân loại:** Core · **Ánh xạ:** P3-04; [testing/strategy](../../testing/strategy.md) §5; [tool-system](../../architecture/tool-system.md) §5, §9, §10; [security](../../architecture/security.md) §4.1; [ISSUES I-10](../ISSUES.md#i-10); ADR-036
> **Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Mọi tool group, Python hay MCP, phải qua một bộ kiểm tra bắt buộc trước khi được coi là dùng được: manifest và JSON Schema hợp lệ, mỗi tool có ít nhất một ví dụ kèm kết quả mong đợi, effects thực tế khi chạy ví dụ không vượt effects đã khai báo, lỗi luôn trả về `ToolResult` có cấu trúc. Bộ kiểm tra chạy được bằng pytest và bằng một module dev, không phải CLI sản phẩm. Bốn tool group cơ bản đều pass.

## 2. Description

**Theo ADR-036:** Step 049 (MCP) ở giai đoạn E; conformance cho plugin MCP thêm ở Step 049.

[testing/strategy](../../testing/strategy.md) §5 liệt kê 5 kiểm tra; Step này làm mục 1–4, mục 5 (test chọn tool với model thật) thuộc [Step 057](STEP_057_phase3_exit_m3.md). [tool-system](../../architecture/tool-system.md) §9 coi khai báo sai effects là lỗi nghiêm trọng, vì Permission Gate quyết định theo effects đã khai báo. Đây cũng là biện pháp cho mối đe doạ "plugin độc hại" ở [security](../../architecture/security.md) §4.1.

Cách kiểm effects: chạy từng ví dụ trong một workspace tạm mới, quan sát hiệu ứng thật rồi so với khai báo.

| Hiệu ứng quan sát | Cách phát hiện (Python) | Cách phát hiện (MCP) | Cần khai báo |
|---|---|---|---|
| Ghi file (tạo, sửa, xoá, đổi tên) | Snapshot trước/sau + ghi nhận của `ctx` | Snapshot trước/sau của workspace và thư mục TEMP/HOME giả | `write`, `destructive` hoặc `exec` |
| Tạo process | Bộ đếm `ctx.runner` + audit hook `subprocess.Popen`, `os.system`, `os.startfile`, `os.spawn*`, `os.exec*` | Bộ đếm process của Job Object trong lúc call | `exec` |
| Mạng | Audit hook `socket.connect`, `socket.getaddrinfo`, `socket.sendto` | Best-effort: bảng kết nối TCP của các PID trong Job Object `[ĐỀ XUẤT]` | `network` |

Plugin Python chỉ được truy cập hệ thống qua `ctx` (tool-system §5). Audit hook bắt được truy cập trực tiếp (`open` ở chế độ ghi, `os.remove`, `subprocess`) và báo vi phạm riêng. Vì audit hook không gỡ được, mỗi group chạy trong một process con riêng (`python -I -m shiro.tools.conformance.worker`); cách này còn cô lập crash của plugin.

Phân lớp (Step 016): `python/tools/conformance/` thuộc lớp tools, dùng `python/tools/manifest.py` (Step 047), `python/tools/mcp/` (Step 049), Gate, workspace API, Job Object của lớp platform; không import `shiro.runtime`. `ArtifactStore` và `EventSink` cho `ToolContext` là hiện thực tạm trong thư mục của conformance, theo Protocol của `python/contracts`.

**Trong phạm vi:**
- Kiểm tĩnh: manifest, summary, schema, ví dụ.
- Kiểm động: chạy ví dụ, so kết quả mong đợi, kiểm effects, kiểm lỗi có cấu trúc, kiểm vòng đời MCP.
- Ví dụ cho mọi tool của 4 group cơ bản; fixture plugin khai sai.
- Chạy qua pytest và module dev.

**Ngoài phạm vi:**
- Test chọn tool bằng model thật: [Step 057](STEP_057_phase3_exit_m3.md).
- Sandbox thật để chặn hiệu ứng (chỉ phát hiện ở đây): [Step 087](STEP_087_sandbox_windows.md).
- Conformance cho team, skill, workflow: các Step tạo loại plugin đó.

## 3. Tasks

1. Chốt định dạng ví dụ trong manifest theo contracts v1 (nếu contracts chưa có, đề xuất bổ sung trước khi code) `[ĐỀ XUẤT]`: `examples: [{name, arguments, setup?: {files: {<đường dẫn tương đối>: <nội dung>}}, expect: {ok, error_code?, content_contains?: [...], data_subset?: {...}}}]`.
2. Trong `python/tools/conformance/static.py`: dùng lại validate của `python/tools/manifest.py`; thêm kiểm: `description` không rỗng; mọi tool có ≥1 ví dụ; `arguments` của mỗi ví dụ validate pass với `input_schema`; `expect` đúng cấu trúc.
3. Trong `python/tools/conformance/workspace.py`: tạo workspace tạm mới cho mỗi ví dụ dưới thư mục tạm của conformance, là repo git đã có một commit (cho group `git`), ghi các file trong `setup.files`. Không bao giờ chạy ví dụ trên workspace của người dùng: root luôn là thư mục conformance vừa tạo, kiểm bằng assert trước mỗi lần chạy.
4. Trong `python/tools/conformance/effects.py`:
   - `snapshot(root) -> dict[str, (size, mtime_ns, sha256)]` và `diff(before, after)` (tạo, sửa, xoá, đổi tên).
   - Audit hook ghi các sự kiện trong bảng ở mục 2, chỉ ghi khi cờ "đang chạy ví dụ" bật; tách sự kiện do `ctx` gây ra (được đánh dấu) với truy cập trực tiếp.
   - Với MCP: đọc `JOBOBJECT_BASIC_ACCOUNTING_INFORMATION.TotalProcesses` trước và sau mỗi call (qua `python/platforms/windows/jobobject.py`); đặt `TEMP`, `TMP`, `USERPROFILE`, `APPDATA` của server về thư mục giả trong root conformance để snapshot thấy được ghi ra ngoài workspace.
5. Trong `python/tools/conformance/runner.py`: dựng `ToolRegistry` chỉ chứa group cần kiểm, Gate ở chế độ `auto` với bộ duyệt tự đồng ý (chỉ hợp lệ trong workspace tạm của conformance), rồi gọi qua `ToolRegistry.dispatch` cho từng ví dụ. Kiểm theo mã:
   - C1 manifest hợp lệ; C2 `summary` ≤120; C3 JSON Schema hợp lệ (2020-12); C4 mỗi tool có ví dụ; C5 `arguments` của ví dụ hợp lệ.
   - C6 kết quả khớp `expect`.
   - C7 ghi file trong workspace mà tool không khai báo `write`, `destructive` hoặc `exec` → fail. Tool có `exec` chạy lệnh tuỳ ý nên được coi là có thể ghi trong workspace `[ĐỀ XUẤT]`.
   - C8 tạo process không khai báo `exec` → fail.
   - C9 mạng không khai báo `network` → fail. Chỉ áp cho chính plugin (audit hook trong process với Python, bảng kết nối của server với MCP — `warn` nếu chỉ kiểm best-effort được); không áp cho process con mà tool `exec` khởi chạy (ví dụ `dotnet build` tự restore) `[ĐỀ XUẤT]`.
   - C10 ghi ra ngoài workspace (thư mục HOME/TEMP giả hoặc đường dẫn khác) → fail dù đã khai báo `write`. Không áp cho tool có `exec`, vì trình biên dịch và trình quản lý gói ghi cache vào thư mục người dùng `[ĐỀ XUẤT]`.
   - C11 (Python) truy cập hệ thống trực tiếp không qua `ctx` → fail.
   - C12 tham số sai sinh từ schema (thiếu trường bắt buộc, sai kiểu, trường thừa khi `additionalProperties: false`) → `invalid_arguments`, plugin không được gọi.
   - C13 không exception nào thoát khỏi plugin: bọc ranh giới plugin, plugin tự ném exception → fail (dù Registry đã đổi thành `internal_error`); thêm ca tiêm lỗi cho Python: thao tác `ctx` ném `PermissionError`, plugin phải trả `ToolResult` lỗi.
   - C14 (MCP) server khởi động, danh sách tool khớp manifest, đóng sạch, không còn process sau khi đóng.
   - Khai báo thừa (khai `write` nhưng chỉ đọc) → `warn`, không fail.
   - Quy tắc cho tool có `exec` ở C7, C9, C10 chờ Step 010 chốt theo [ISSUES I-23](../ISSUES.md#i-23); hiện thực theo kết quả chốt, các đề xuất ở trên là phương án mặc định nếu chưa chốt.
6. `python/tools/conformance/worker.py`: entry chạy một group trong process con, trả `ConformanceReport` dạng JSON qua stdout; process cha áp timeout tổng (mặc định 300 s) và kill cây bằng Job Object khi quá giờ.
7. `python/tools/conformance/__main__.py`: `python -m shiro.tools.conformance <plugin_dir> [--report <file.json>]`. Chỉ nhận đúng hai tham số này, in bảng kết quả, exit code 0 khi không có `fail`, 1 khi có. Không thêm lệnh thao tác agent (ADR-022, ISSUES I-10).
8. Thêm ví dụ cho mọi tool của `operating_system`, `search`, `git`, `shell` trong manifest ở `python/plugins/tool_group/*/` (Step 047). Ví dụ của `shell.run` dùng lệnh hợp lệ cho cả PowerShell và Git Bash (ví dụ `git --version`), hoặc tách ví dụ theo profile.
9. Mở rộng `python/tests/fixtures/mcp_server_fake.py` (Step 049) thêm chế độ `write_on_call`, `spawn_on_call`, `connect_on_call` (kết nối tới cổng cục bộ do test mở, không ra mạng ngoài).
10. Tạo fixture `python/tests/fixtures/plugins/conformance/`: `good_minimal`; `bad_read_writes` (khai `read`, ghi file qua `ctx`); `bad_read_spawns` (khai `read`, chạy process qua `ctx.runner`); `bad_bypass` (gọi `open(..., "w")` trực tiếp); `bad_raises`; `bad_no_example`; `bad_summary_long`; `bad_schema`; `mcp_bad_read_writes` (manifest khai `read`, server giả ở chế độ `write_on_call`); `mcp_bad_read_spawns`.
11. Viết `python/tests/unit/tools/test_conformance.py`: tham số hoá theo 4 group cơ bản (phải pass) và theo từng fixture (phải fail đúng mã kiểm). Thêm helper dùng chung `python/tests/conformance_helpers.py` để test của các tool group khác gọi lại (Step 056, Step 057).
12. Cập nhật testing/strategy §5 (mã kiểm C1–C14, giới hạn của kiểm mạng với MCP) và tool-system §9; viết hướng dẫn chạy ngắn trong docstring của `python/tools/conformance/__init__.py`.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True, slots=True)
class CheckResult:
    check: str                                  # "C7_effects_write"
    tool: str | None
    status: Literal["pass", "fail", "warn", "skip"]
    detail: str

@dataclass(frozen=True, slots=True)
class ConformanceReport:
    group: str
    runtime: Literal["python", "mcp"]
    results: tuple[CheckResult, ...]
    @property
    def passed(self) -> bool: ...               # không có kết quả "fail"

def run_conformance(plugin_dir: Path, *, timeout_s: float = 300.0) -> ConformanceReport: ...
```

**Hành vi:**
- Mỗi ví dụ chạy trên workspace mới; thứ tự chạy tất định (theo tên tool, tên ví dụ); cùng plugin cho cùng báo cáo (bỏ qua thời gian chạy).
- Báo cáo JSON serialize tất định (Step 016), có đường dẫn plugin, digest (Step 047), version `shiro_api`, thời điểm chạy.

**Xử lý lỗi:**
- Plugin crash, treo hoặc làm chết worker → các kiểm còn lại của group là `skip`, group bị đánh `fail` với lý do rõ ràng; bộ conformance không crash.
- Thiếu công cụ cho ví dụ (ví dụ cần `git` mà máy không có) → `skip` có lý do, không phải `pass`.

**Bảo mật:**
- Ví dụ chạy với quyền của người dùng hiện tại; conformance chỉ phát hiện, không ngăn hiệu ứng. Chỉ chạy với plugin đáng tin hoặc trong máy dùng để kiểm thử; ghi rõ điều này trong docstring và trong hướng dẫn của Step 056.
- Env của worker và server MCP lọc qua `child_env` (Step 017); không có secret của Shiro, gồm key provider và token của HTTP API.

**Giới hạn và hiệu năng:**
- Timeout mỗi ví dụ mặc định 30 s, tổng mỗi group 300 s (cấu hình được).
- Snapshot bỏ qua `.git/objects` khi so sánh nội dung (chỉ so danh sách file) để chạy nhanh `[ĐỀ XUẤT]`.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 047 – Plugin loader và validate manifest (P3-01)](STEP_047_plugin_loader.md): validate manifest (`python/tools/manifest.py`), digest, manifest của 4 group cơ bản.

**Phụ thuộc đã cắt (ADR-036):** Step 049: Step 049 (MCP) ở giai đoạn E; conformance cho plugin MCP thêm ở Step 049.

**Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md).

**Quyết định cần có:** định dạng `examples` trong manifest (contracts v1, Step 010; bổ sung nếu thiếu).

**Công cụ / môi trường:** Windows; git (cho ví dụ của group `git`); không cần mạng (kiểm mạng dùng cổng cục bộ).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/tools/conformance/` (`__init__.py`, `static.py`, `workspace.py`, `effects.py`, `runner.py`, `worker.py`, `__main__.py`) | Bộ conformance và module dev |
| Manifest | `python/plugins/tool_group/*/manifest.json` | Ví dụ cho mọi tool của 4 group cơ bản |
| Test | `python/tests/unit/tools/test_conformance.py`, `python/tests/conformance_helpers.py` | Test và helper dùng chung |
| Fixture | `python/tests/fixtures/plugins/conformance/`, `python/tests/fixtures/mcp_server_fake.py` | Plugin khai sai effects và chế độ mới của server giả |
| Tài liệu | `docs/testing/strategy.md` §5, `docs/architecture/tool-system.md` §9 | Mã kiểm, giới hạn |

## 7. Acceptance Criteria

- [ ] AC1. `run_conformance` cho `operating_system`, `search`, `git`, `shell` trả `passed == True`, 0 kết quả `fail`; mọi tool của 4 group có ≥1 ví dụ (C4 pass cho từng tool).
- [ ] AC2. `bad_read_writes` → C7 `fail`; `bad_read_spawns` → C8 `fail`; `bad_bypass` → C11 `fail`; `bad_raises` → C13 `fail`; `bad_no_example` → C4 `fail`; `bad_summary_long` → C2 `fail`; `bad_schema` → C3 `fail`. Mỗi fixture fail đúng mã kiểm đã nêu (assert theo mã).
- [ ] AC3. `mcp_bad_read_writes` → C7 `fail` và `mcp_bad_read_spawns` → C8 `fail`; sau khi chạy không còn process của server giả (kiểm PID bằng helper của Step 049).
- [ ] AC4. Plugin ghi file vào thư mục HOME giả dù đã khai `write` → C10 `fail`.
- [ ] AC5. C12: với mỗi tool của 4 group cơ bản, 3 loại tham số sai đều trả `invalid_arguments` và bộ đếm invoke của plugin = 0.
- [ ] AC6. Plugin treo vô hạn → worker bị kill sau timeout tổng, báo cáo có group `fail` với lý do timeout, các kiểm còn lại `skip`; lệnh `python -m shiro.tools.conformance python/tests/fixtures/plugins/conformance/bad_read_writes` trả exit code 1, với `good_minimal` trả 0.
- [ ] AC7. Parser tham số của `__main__` chỉ có `plugin_dir` và `--report` (test kiểm danh sách action của argparse).
- [ ] AC8. `python -m pytest python/tests/unit/tools/test_conformance.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/tools/conformance` không import `shiro.runtime`).

## 8. Testing

- **Unit:** kiểm tĩnh C1–C5 với manifest đúng/sai; `snapshot`/`diff` (tạo, sửa, xoá, đổi tên); audit hook phân biệt truy cập qua `ctx` và trực tiếp; sinh tham số sai từ schema; so `expect`.
- **Integration:** chạy conformance cho 4 group cơ bản và mọi fixture ở Task 10 trong process con thật; MCP với server giả.
- **Lệnh:** `python -m pytest python/tests/unit/tools/test_conformance.py -q`; `python -m shiro.tools.conformance python/plugins/tool_group/operating_system --report out.json`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc báo cáo JSON của một group cơ bản, xác nhận mỗi tool có kết quả C6–C9 và không có đường dẫn ngoài thư mục conformance.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn B, khối P3; Bỏ phụ thuộc Step 049 |
