# Step 048 – Giao thức khám phá tool: meta-tool và tool_search (P3-02)

> **Giai đoạn:** B — Plugin hoá và nhóm công việc · **Khối:** P3 — Tool System & Skills · **Phân loại:** Core · **Ánh xạ:** P3-02; ADR-004, ADR-005 (Accepted, đóng OQ-02); [tool-system](../../architecture/tool-system.md) §4.2, §4.3; [contracts](../../design/contracts.md) §2, §7; [context-and-memory](../../architecture/context-and-memory.md) §4.1; ADR-036
> **Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Model làm việc với một danh sách tool cố định suốt session: tool điều khiển, 5 meta-tool (`tool_groups`, `tool_list`, `tool_describe`, `tool_search`, `tool_call`), nhóm tool cơ bản nạp sẵn có alias ngắn, và các tool nạp thêm của provider đang dùng (`pinned_extra`). Mọi tool khác được khám phá theo tầng; kết quả khám phá về L5 dưới dạng tool result; `tool_search` dùng BM25 tự viết. Danh sách pin mặc định thu từ mọi tool builtin (cách tạm của Phase 2) về nhóm tool cơ bản, có số đo tác động lên success rate và token. Có số đo tỷ lệ lỗi ở bước khám phá theo từng provider để quyết định provider nào cần `pinned_extra`.

## 2. Description

ADR-005 đã Accepted (2026-11-28, phương án A): meta-tool cố định + nhóm tool cơ bản nạp sẵn (đọc/ghi/sửa file, chạy lệnh, tìm kiếm). Theo [tool-system](../../architecture/tool-system.md) §4.6, nhóm cơ bản gồm `operating_system.read`, `operating_system.write`, `operating_system.edit`, `operating_system.list_dir`, `search.grep`, `shell.run`; tool cụ thể được rà lại theo số liệu sử dụng (§10). Phần theo dõi của ADR-005: model local hay lỗi ở bước khám phá thì provider đó được nạp thêm tool trực tiếp qua `pinned_extra` trong mục provider của cấu hình (contracts §7: cùng mục với `base_url`, `model`, một `api_key` dạng `env:NAME` hoặc `secret:NAME` và `adapter` mặc định `openai_compatible` — I-19, I-20; cơ chế `pinned_extra` là `[ĐỀ XUẤT]`). Danh sách được chốt khi session bắt đầu nên vẫn cố định trong phiên. Phase 2 chưa có meta-tool nên AgentSpec mặc định (Step 041) pin mọi tool builtin ([ISSUES I-27](../ISSUES.md#i-27)); khi meta-tool có ở Step này, danh sách pin mặc định thu về nhóm cơ bản. Phương án B (chèn schema vào danh sách tools) không làm; chỉ cân nhắc lại bằng ADR mới nếu số đo của Step 057 hoặc Step 086 cho thấy cần.

Bất biến chính ([testing/strategy](../../testing/strategy.md) §4, §6): tool definitions gửi provider giống hệt từng byte giữa các lượt. Schema của tool vừa khám phá chỉ xuất hiện trong L5 dưới dạng tool result, không bao giờ sửa L0.

Phân lớp (Step 016): `python/tools/discovery.py` và `python/tools/bm25.py` thuộc lớp tools, không import `python/context`. Danh mục nhóm cho L2 được Registry trả dưới dạng dữ liệu (kiểu trong `python/contracts`), Core truyền cho Context Manager.

**Trong phạm vi:**
- Tập tool L0 của session (`ToolSurface`): `finish`, `ask_user`, meta-tool, nhóm cơ bản có alias, `pinned_extra`.
- 4 meta-tool khám phá và đường phân giải `tool_call` trong `ToolRegistry.dispatch`.
- BM25 tự viết, tách từ đơn giản, xử lý tiếng Việt có và không dấu.
- Danh mục nhóm cho L2.
- Thu danh sách pin mặc định của AgentSpec về nhóm cơ bản và đo tác động (I-27).
- Chỉ số lỗi khám phá theo provider và đo ban đầu trên tập smoke.

**Ngoài phạm vi:**
- Ánh xạ sang cơ chế khám phá native của provider (tool search, defer loading): [Step 086](STEP_086_cost_cache_registry_calibration.md).
- Khởi động MCP server khi `tool_list` một group MCP chưa liệt kê tool: [Step 049](STEP_049_mcp_runtime.md) (Step này chỉ để interface `list` là async).
- Test chọn tool với model thật và kết luận cache hit rate: [Step 057](STEP_057_phase3_exit_m3.md).

## 3. Tasks

1. Đọc ADR-005, ADR-023, contracts v1 §2 (meta-tool) và §7 (`pinned_extra`), dữ liệu gọi tool của từng model ở Step 008. Ghi tóm tắt quy tắc vào docstring đầu `python/tools/discovery.py`.
2. Hiện thực `build_surface(registry, agent, provider) -> ToolSurface` trong `python/tools/discovery.py`. Thứ tự tất định: `agent.finish`, `agent.ask_user` → 5 meta-tool (thứ tự cố định) → tool trong `agent.tools.pinned` (mặc định là nhóm cơ bản) và `provider.pinned_extra`, sắp theo tên đầy đủ như `tool_definitions(pinned, extra)` của Step 031. Gọi một lần khi session bắt đầu, sau `registry.freeze()` (Step 047); kết quả lưu trong session và ghi event.
3. Tên gửi provider: mặc định là `wire_name` của Step 031 (`group__tool`); tool pinned có thể có alias ngắn hơn lấy từ trường `alias` của tool trong manifest (tool-system §4.3) `[ĐỀ XUẤT]`. Mọi tên trong L0 phải khớp `^[a-zA-Z0-9_-]{1,64}$` (kiểm lại với dữ liệu Step 008) và không trùng nhau. Vi phạm khi dựng surface → lỗi cấu hình rõ ràng, session không bắt đầu. Registry giữ bảng `alias → group.tool` cạnh bảng `wire_name` để dispatch.
4. Validate `pinned_extra` khi dựng surface, trước khi gọi `tool_definitions`: tên phải ở dạng `group.tool` và có trong registry đã đóng băng; tối đa 8 tool `[ĐỀ XUẤT]`. Tên không khớp tool nào → bỏ tên đó, phát event cảnh báo, session vẫn chạy (đã thống nhất trong kế hoạch, cùng quy tắc với Step 010 và Step 031 — [ISSUES I-23](../ISSUES.md#i-23)); vượt trần → bỏ phần dư theo cùng cách.
5. Viết meta-tool trong plugin đi kèm `python/plugins/tool_group/discovery/` (ADR-037): tool `discovery.<tên>` có alias đúng tên ở contracts §2, effects `[read]`, `controls: ["catalog"]`; đọc catalog qua dịch vụ trong `ToolContext`, đi qua dispatch và Gate như mọi tool. Input/output đúng contracts §2:
   - `tool_groups()` → `{groups:[{name, summary, tool_count, tools?}]}`; có `tools` (tên + summary) khi nhóm ≤3 tool.
   - `tool_list(group)` → `{group, tools:[{name, summary}]}`; group lạ → `invalid_arguments` + gợi ý tên gần nhất.
   - `tool_describe(tool)` → `{name, description, input_schema, effects, examples}`, thêm `alias` nếu tool đang pinned; tên lạ → `unknown_tool` + gợi ý (difflib của Step 031).
   - `tool_search(query, limit)` → `{results:[{name, group, summary, score}]}`; `limit` mặc định 5, tối đa 20; query rỗng → `invalid_arguments`.
6. `tool_call(tool, arguments)`: plugin gọi `ctx.catalog.call(tool, arguments)`; lõi phân giải trong `ToolRegistry.dispatch`. Resolve tool thật → validate `arguments` bằng schema của tool thật (provider không ép schema) → `PermissionGate.check` đúng một lần với effects của tool thật → invoke. `tool_call` tới meta-tool hoặc tool điều khiển → `invalid_arguments` kèm hint "gọi trực tiếp". Thêm `registry.effects_of_call(name, args)` trả effects của tool thật để Core (Step 037) quyết định chạy song song.
7. Hiện thực `python/tools/bm25.py`: `tokenize(text)` (NFC, lowercase, tách theo ký tự không phải chữ/số kể cả `_`, `.`, `-`; với mỗi token có dấu thêm dạng bỏ dấu: NFD, bỏ ký tự loại Mn, `đ`→`d`); `BM25Index(docs, k1=1.2, b=0.75)`; tài liệu của mỗi tool gồm tên đầy đủ, summary, description với trọng số trường tên ×3, summary ×2, description ×1 `[ĐỀ XUẤT]`; điểm bằng nhau xếp theo tên tăng dần. Index dựng một lần mỗi session từ registry đã đóng băng; meta-tool và tool điều khiển không vào index.
8. Group MCP chưa liệt kê tool trong manifest không có tool trong index; `tool_search` trả thêm `hint` nêu các group đó và gợi ý `tool_list(group)`.
9. Danh mục nhóm cho L2 là `registry.groups()` của Step 031 (tên + summary + số tool, tất định), truyền vào `ContextManager` qua tham số `group_catalog` (Step 036) sau khi registry đóng băng. Không đưa mô tả lấy từ MCP server vào L2.
10. Event `tool_called`/`tool_result` của `tool_call` ghi thêm `resolved_tool`; meta-tool ghi `discovery: true` `[ĐỀ XUẤT]`. Mở rộng `python/runtime/metrics.py` (Step 044) với chỉ số theo provider: `discovery_error_rate` (meta-tool và `tool_call` trả `unknown_tool`/`invalid_arguments` trên tổng lời gọi khám phá), `discovery_abandon_rate` (chuỗi khám phá không kết thúc bằng một `tool_call` thành công trong 6 lượt), số lượt khám phá trung bình trước `tool_call` thành công đầu tiên.
11. Đo ban đầu: chạy tập smoke của eval (Step 044) với từng provider đã cấu hình, ≥3 lần; ghi bảng chỉ số ở Task 10 vào `docs/testing/reports/discovery-by-provider.md`, kết quả máy sinh ra vào `python/bench/results/` (quy ước [README](../README.md) §7). Quy tắc đề xuất `[ĐỀ XUẤT]`: provider có `discovery_error_rate` hoặc `discovery_abandon_rate` > 20% thì thêm vào `pinned_extra` của mục provider đó (trong defaults config) các tool không pinned được gọi nhiều nhất, tối đa theo trần ở Task 4. Kết luận cuối ở Step 057.
12. Thu danh sách pin mặc định ([ISSUES I-27](../ISSUES.md#i-27)): sửa `tools.pinned` của AgentSpec mặc định (`python/runtime/defaults/agents/default.json`, Step 041) từ mọi tool builtin về nhóm tool cơ bản của ADR-005; `pinned_extra` theo provider vẫn được cộng thêm khi dựng surface. Đo tác động bằng runner của Step 044 trên eval v0, cùng model và ngân sách, ≥3 lần mỗi cấu hình: (A) cấu hình Phase 2 (pin mọi tool builtin, không meta-tool); (B) nhóm cơ bản + 5 meta-tool + `pinned_extra`. So sánh success rate (trung bình, min–max), token input/output mỗi task, cache hit rate, số lượt mỗi task. Ghi `docs/testing/reports/pin-set-reduction.md`, kết quả máy sinh ra vào `python/bench/results/`. Nếu success rate của B thấp hơn A quá biên dao động đặt ở Step 012: ghi nguyên nhân (tool nào phải khám phá nhiều lượt) và đề xuất giữ thêm tool đó trong pin mặc định hoặc `pinned_extra`, đo lại trước khi đóng Step.
13. Tạo fixture `python/tests/fixtures/discovery/`: manifest các group giả (ví dụ `database`, `build_test`, `package`) để index có ≥30 tool; `queries.json` gồm 20 truy vấn kèm tool đúng: ≥6 tiếng Việt có dấu, ≥6 cùng nội dung không dấu, ≥4 tiếng Anh.
14. Cập nhật tool-system.md §4.2–§4.3 (alias, `pinned_extra`, `effects_of_call`) và contracts §2 nếu output khác; viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True, slots=True)
class ToolSurface:
    definitions: tuple[ToolDefinition, ...]    # L0, thứ tự tất định
    alias_to_tool: Mapping[str, str]           # "read_file" -> "operating_system.read"
    pinned: tuple[str, ...]
    pinned_extra: tuple[str, ...]

def build_surface(registry: ToolRegistry, agent: AgentSpec,
                  provider: ProviderProfile) -> ToolSurface: ...

class BM25Index:
    def __init__(self, docs: Sequence[SearchDoc], *, k1: float = 1.2, b: float = 0.75) -> None: ...
    def search(self, query: str, limit: int = 5) -> list[SearchHit]: ...

def tokenize(text: str) -> list[str]: ...
```

**Hành vi:**
- `ToolSurface` chốt khi session bắt đầu; không API nào sửa được trong session. Nếu Runtime cho đổi provider giữa session thì đó là thao tác tường minh của người dùng: dựng surface mới và ghi event (cache của provider mới vốn chưa có).
- Serialize tool definitions tất định (Step 016); cùng registry, AgentSpec và hồ sơ provider cho cùng bytes.
- Kết quả meta-tool là `ToolResult` bình thường: vào L5, được Context Manager đóng khung là dữ liệu.

**Xử lý lỗi:**
- Theo bảng lỗi của tool-system §8; lỗi của meta-tool không bao giờ là exception ra Core.
- `tool_describe` vượt 8.000 ký tự `[ĐỀ XUẤT]`: schema đầy đủ vào artifact, content có bản rút gọn + `truncated: true`.

**Bảo mật:**
- `tool_call` không có đường nào bỏ qua Gate: Gate nhận effects của tool thật, không phải của meta-tool.
- Mô tả tool lấy từ MCP server chỉ xuất hiện trong tool result (L5), không vào L0–L2.
- `pinned_extra` chỉ đổi được qua cấu hình provider, không qua options của request (Step 018).

**Giới hạn và hiệu năng:**
- `tool_search` trên index 500 tool: p95 < 20 ms; dựng index < 200 ms `[ĐỀ XUẤT]`.
- L0 không vượt số token ước lượng đặt ở Step 012 cho tool definitions; vượt thì cảnh báo khi dựng surface.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)](STEP_002_owner_decisions.md): trạng thái cuối ADR-005 (Accepted, phương án A, nhóm tool cơ bản, theo dõi `pinned_extra`); ADR-023 (danh sách provider).
- [Step 036 – Context Manager v0 (P2-08)](STEP_036_context_manager_v0.md): tầng L0–L5, L2 danh mục nhóm, đóng khung tool result, assertion bytes L0–L3.
- [Step 047 – Plugin loader và validate manifest (P3-01)](STEP_047_plugin_loader.md): registry đóng băng theo session, metadata từ manifest.

**Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md).

**Quyết định cần có:** ADR-005 (Accepted); trường `pinned_extra` trong contracts v1 §7 (Step 010); dữ liệu gọi tool theo model (Step 008) và chỉ số từ event log (Step 044) ở giai đoạn D, sau Step này; Step này đặt `pinned_extra` tạm, Step 057 hiệu chỉnh theo số đo (ADR-036).

**Công cụ / môi trường:** ScriptedProvider (Step 020) cho test tất định; model thật của các provider đã cấu hình cho đo ở Task 11.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/tools/discovery.py` | `ToolSurface`, `build_surface`, 4 meta-tool khám phá |
| Module | `python/tools/bm25.py` | `tokenize`, `BM25Index` |
| Module | `python/tools/registry.py` | Phân giải `tool_call`, alias, `effects_of_call` |
| Module | `python/runtime/metrics.py` | Chỉ số khám phá theo provider |
| Test | `python/tests/unit/tools/test_discovery.py`, `test_bm25.py` | Unit test và test bytes L0 |
| Fixture | `python/tests/fixtures/discovery/` | Manifest group giả, 20 truy vấn mẫu |
| Cấu hình | `python/runtime/defaults/agents/default.json` | Danh sách pin mặc định thu về nhóm tool cơ bản (I-27) |
| Báo cáo | `docs/testing/reports/discovery-by-provider.md` | Chỉ số khám phá theo provider, đề xuất `pinned_extra` |
| Báo cáo | `docs/testing/reports/pin-set-reduction.md` | So sánh cấu hình A/B ở Task 12: success rate, token, cache hit |
| Kết quả | `python/bench/results/` | Kết quả máy sinh ra của các lần đo ở Task 11 và 12 |
| Tài liệu | `docs/architecture/tool-system.md` §4.2–§4.3 | Alias, `pinned_extra`, `effects_of_call` |

## 7. Acceptance Criteria

- [ ] AC1. Với AgentSpec mặc định và provider không có `pinned_extra`: L0 gồm đúng `finish`, `ask_user`, 5 meta-tool và 6 tool của nhóm cơ bản (bằng alias hoặc `wire_name`), theo thứ tự ở Task 2; mọi tên khớp `^[a-zA-Z0-9_-]{1,64}$`; dựng hai lần cho cùng sha256.
- [ ] AC2. Kịch bản ScriptedProvider 20 lượt, có ít nhất 1 lời gọi mỗi meta-tool, ≥3 `tool_call` và ≥3 lời gọi tool pinned: sha256 của tool definitions đã serialize giống nhau ở cả 20 request.
- [ ] AC3. Provider có `pinned_extra: [git.diff]`: L0 có thêm `git__diff` (hoặc alias trong manifest) với schema đầy đủ, vẫn giống hệt bytes qua 20 lượt; session khác với provider không có `pinned_extra` không có tool này. `pinned_extra` chứa tên không tồn tại → 1 event cảnh báo, session vẫn chạy, tên đó bị bỏ.
- [ ] AC4. Với 20 truy vấn trong `queries.json`, tool đúng nằm trong top-3 của `tool_search` ở cả 20 truy vấn; mỗi cặp truy vấn có dấu / không dấu (≥6 cặp) cho cùng top-1.
- [ ] AC5. `tool_call` với tham số hợp lệ cho `ToolResult` giống lời gọi trực tiếp; tham số sai → `invalid_arguments` có `field` là JSON pointer; tên lạ → `unknown_tool` có gợi ý; spy trên Gate ghi đúng 1 lời gọi với effects của tool thật; `tool_call` tới `tool_search` hoặc `finish` → `invalid_arguments`.
- [ ] AC6. Output của 4 meta-tool validate pass với JSON Schema theo contracts §2; nhóm ≤3 tool có `tools`, nhóm >3 tool không có.
- [ ] AC7. Từ event log fixture, chỉ số ở Task 10 bằng giá trị mong đợi ghi trong fixture; `docs/testing/reports/discovery-by-provider.md` có bảng cho mọi provider đã cấu hình (≥3 lần chạy mỗi provider) và kết luận có/không cần `pinned_extra` cho từng provider; dữ liệu thô của các lần chạy nằm trong `python/bench/results/`.
- [ ] AC8. `tools.pinned` của AgentSpec mặc định chỉ còn 6 tool của nhóm cơ bản (test đọc cấu hình mặc định). `docs/testing/reports/pin-set-reduction.md` có bảng cấu hình A và B ở Task 12 trên eval v0, cùng model, ≥3 lần mỗi cấu hình: success rate (trung bình, min–max), token input và output trung bình mỗi task, cache hit rate; dữ liệu thô trong `python/bench/results/`. Success rate của B không thấp hơn A quá biên dao động của Step 012, hoặc báo cáo ghi nguyên nhân, tool được giữ lại trong pin mặc định/`pinned_extra`, và số đo lại sau thay đổi đó.
- [ ] AC9. `python -m pytest python/tests/unit/tools python/tests/unit/runtime/test_metrics.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/tools` không import `python/context`, `python/runtime`).

## 8. Testing

- **Unit:** `build_surface` (thứ tự, alias, trùng tên, tên sai regex, `pinned_extra` lạ/quá trần); từng meta-tool (đúng/sai tham số); `tool_call` (phân giải, validate, một lần Gate, chặn meta-tool/tool điều khiển); `tokenize` (có dấu, không dấu, `đ`, tên `group.tool`); BM25 (20 truy vấn, tất định khi điểm bằng nhau); `effects_of_call`.
- **Scripted-agent:** kịch bản 20 lượt với assertion bytes tool definitions (testing/strategy §4); kịch bản khám phá đủ tầng `tool_groups` → `tool_list` → `tool_describe` → `tool_call`.
- **Đo với model thật:** chạy tập smoke theo Task 11 và eval v0 cho hai cấu hình A/B theo Task 12 qua runner của Step 044 (không chạy trong CI); ghi chi phí của mỗi lần chạy.
- **Lệnh:** `python -m pytest python/tests/unit/tools/test_discovery.py python/tests/unit/tools/test_bm25.py -q`; `ruff check .`; `ruff format --check .`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn B, khối P3 |
