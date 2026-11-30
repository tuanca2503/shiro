# Step 025 – Chế độ gọi tool `text` cho model gọi tool yếu

> **Giai đoạn:** D — Evals · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Important · **Ánh xạ:** [model-provider](../../architecture/model-provider.md) §4.3, §10; OQ-01 (đã đóng bằng ADR-023); [ISSUES I-14](../ISSUES.md#i-14); ADR-036
> **Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Model có `capabilities.tool_calling: text` vẫn dùng được toàn bộ tool của Shiro. `TextToolCallingAdapter` bọc một adapter bất kỳ: mô tả tool bằng văn bản ở L0, nhận lời gọi tool dưới dạng khối JSON theo một định dạng quy ước, phân tích chịu lỗi và trả hint khi sai, không bao giờ tạo lời gọi thực thi được khi không chắc chắn. Khi endpoint vLLM hỗ trợ, có thể ép output theo JSON Schema (guided decoding).

## 2. Description

[model-provider](../../architecture/model-provider.md) §4.3 có hai chế độ gọi tool: `native` (tool API của provider) và `text` (tool mô tả trong prompt, model trả khối JSON, adapter tự phân tích). §10 nói rõ parser tool call của vLLM phụ thuộc chat template của từng model, nên cần `text` làm dự phòng. OQ-01 đã đóng (ADR-023): model local chỉ là một provider do người dùng cấu hình, nên chế độ này cần khi người dùng cấu hình một provider local gọi tool yếu; model nào cần, theo kết quả T7 ([Step 008](STEP_008_research_provider_tool_calling.md)). Phân loại Important ([ISSUES I-14](../ISSUES.md#i-14)).

ADR-005 (Accepted) giữ danh sách tool cố định trong phiên. Trong chế độ `text`, danh sách đó (tool điều khiển, meta-tool, nhóm tool cơ bản, `pinned_extra` của provider) được render thành văn bản tất định và đặt ở L0; request gửi provider không có tool native nào. `pinned_extra` (theo dõi của ADR-005) và chế độ `text` cùng giúp model local yếu, nhưng độc lập nhau: `pinned_extra` đổi nội dung danh sách tool, còn chế độ `text` đổi cách gửi danh sách đó.

Khi endpoint vLLM hỗ trợ structured output / guided decoding, adapter dùng nó để ép output theo JSON Schema của khối tool call; khả năng này phụ thuộc version vLLM, kiểm lúc làm. Định dạng edit tạm và danh sách tool cơ bản lấy từ [Step 005](STEP_005_research_tool_interface_edit.md).

Nối vào factory adapter: [Step 026](STEP_026_model_registry.md) bọc adapter bằng `wrap_text_mode` khi hồ sơ có `tool_calling: text`. Step 026 không phụ thuộc Step này, nên Step 026 nạp module có điều kiện; nếu chưa có module thì hồ sơ `text` bị từ chối khi validate.

**Trong phạm vi:**
- Chọn và chốt định dạng khối tool call và định dạng tool result; ghi vào model-provider.md §4.3.
- `render_tools_text`, `TextToolCallingAdapter`, `parse_tool_blocks`, `wrap_text_mode`.
- Tuỳ chọn guided decoding qua `CanonicalRequest.response_schema` (Step 020, ánh xạ ở Step 022).
- Bộ ≥30 mẫu cho parser; smoke với model thật cần chế độ `text`.

**Ngoài phạm vi:**
- Đếm output sai định dạng và dừng `malformed_output`: [Step 037](STEP_037_agent_core_v0.md). Chọn tool cơ bản và alias: [Step 048](STEP_048_tool_discovery.md). Đo lại theo provider: [Step 086](STEP_086_cost_cache_registry_calibration.md).

## 3. Tasks

1. Thử nghiệm định dạng (test `live`): với mỗi model cần chế độ `text` theo Step 008, chạy 20 prompt yêu cầu gọi tool cho từng ứng viên: khối fenced ```` ```tool_call ```` chứa `{"name": ..., "arguments": {...}}`, và thẻ `<tool_call>…</tool_call>` (nhiều model mở được huấn luyện với thẻ này). Chọn định dạng có tỷ lệ parse thành công cao hơn; hoà thì chọn fenced `[ĐỀ XUẤT]`. Ghi bảng kết quả vào `python/tests/fixtures/providers/text_tools/FORMAT_DECISION.md`.
2. Ghi định dạng đã chốt vào [model-provider](../../architecture/model-provider.md) §4.3: cú pháp khối tool call, cách trình bày tool result, một ví dụ hội thoại 2 lượt, quy tắc "không thực thi khi không chắc chắn".
3. `python/providers/text_tools.py`, `render_tools_text(tools) -> str`: với mỗi tool theo đúng thứ tự trong request, render tên đầy đủ (`group.tool`), mô tả, `input_schema` dạng `canonical_json` (Step 016); thêm phần hướng dẫn định dạng. Cùng danh sách tool cho cùng byte.
4. `TextToolCallingAdapter(inner, *, block_format, guided=False)` chuyển request trước khi gọi `inner`:
   - Gửi `tools=()`; chèn một message `system` chứa `render_tools_text` ở vị trí 0; tăng chỉ số message trong `tier_ends` lên 1.
   - `ToolCallBlock` trong lịch sử → `TextBlock` render đúng định dạng đã chốt (cùng input cho cùng văn bản); message `tool` → message `user` chứa các tool result theo định dạng đã chốt (kèm `call_id`, cờ lỗi).
   - Gộp các message cùng role liền nhau, vì nhiều chat template của model local bắt buộc `user`/`assistant` luân phiên.
   - Thêm `stop_sequences` là chuỗi mở đầu tool result, để model không tự bịa kết quả tool `[ĐỀ XUẤT]`.
5. `parse_tool_blocks(text, *, block_format) -> ParseResult(blocks)`:
   - Tìm từng khối theo định dạng; trong khối, dùng `json.JSONDecoder().raw_decode` từ dấu `{` đầu tiên, nên chuỗi JSON chứa ```` ``` ```` hay `</tool_call>` vẫn đúng; sau JSON chỉ được có khoảng trắng rồi tới dấu đóng khối.
   - Hợp lệ khi JSON là object có `name` kiểu string và `arguments` kiểu object, không có khoá trùng (kiểm bằng `object_pairs_hook`). Tên tool lạ vẫn là lời gọi hợp lệ; Core báo `unknown_tool`.
   - Văn bản ngoài khối thành `TextBlock`, giữ thứ tự.
   - Lỗi (JSON hỏng, thiếu trường, sai kiểu, khoá trùng, khối không đóng, văn bản sau JSON trong khối) → `ToolCallBlock(name=<tên nếu đọc được, nếu không là "">, arguments={}, raw_arguments=<nội dung khối>, parse_error=<hint>)`. Hint chỉ ra vị trí và cách sửa, viết theo ngôn ngữ prompt đã chốt ([ISSUES I-16](../ISSUES.md#i-16); mặc định tiếng Anh `[ĐỀ XUẤT]`).
   - Không chắc chắn → không tạo lời gọi thực thi được: object JSON có `name`/`arguments` nằm ngoài khối, khối có nhãn ngôn ngữ khác (ví dụ ```` ```json ````), khối lồng trong khối code khác → `ToolCallBlock` có `parse_error` gợi ý dùng đúng định dạng, không bao giờ là block hợp lệ.
6. Response: `stop_reason = tool_use` khi có ít nhất một block hợp lệ (không `parse_error`); ngược lại giữ `stop_reason` của `inner` (`end_turn`, `max_tokens`…). `usage` chuyển nguyên từ `inner`. Id lời gọi tất định: `txt_<chỉ số khối>_<8 ký tự hex đầu của sha256 nội dung khối>`.
7. Guided decoding (tuỳ chọn, `guided=True`): đặt `response_schema` là object `{"text": string, "tool_calls": [{"name": enum tên tool, "arguments": object}]}` (bắt buộc cả hai trường); parse JSON trả về thành block. Kiểm version vLLM của provider đã cấu hình có hỗ trợ không; không hỗ trợ → ghi vào docstring và test liên quan skip kèm lý do.
8. `wrap_text_mode(adapter, profile) -> ProviderAdapter`: trả `TextToolCallingAdapter` khi `profile.capabilities.tool_calling == "text"`, nếu không trả nguyên `adapter`. Định dạng khối và `guided` đọc từ `profile.adapter_options` (`text_block_format`, `text_guided`) `[ĐỀ XUẤT]`.
9. Fixture parser: `python/tests/fixtures/providers/text_tools/NN_<tên>.txt` kèm `NN_<tên>.expected.json`, ít nhất 30 mẫu, đủ các nhóm ở AC1.
10. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True, slots=True)
class ParseResult:
    blocks: tuple[TextBlock | ToolCallBlock, ...]
    def valid_calls(self) -> tuple[ToolCallBlock, ...]: ...   # block không có parse_error

def render_tools_text(tools: Sequence[ToolDefinition], *, block_format: str) -> str: ...
def parse_tool_blocks(text: str, *, block_format: str) -> ParseResult: ...

class TextToolCallingAdapter:            # hiện thực ProviderAdapter (Step 020)
    def __init__(self, inner: ProviderAdapter, *, block_format: str, guided: bool = False) -> None: ...

def wrap_text_mode(adapter: ProviderAdapter, profile: ProviderProfile) -> ProviderAdapter: ...
```

**Hành vi:**
- Tất định: cùng request cho cùng request gửi `inner` (so bằng `request_to_jsonable`), nên prefix L0–L3 ổn định giữa các lượt và cache của provider (nếu có) vẫn trúng.
- Parse lại văn bản render của một `ToolCallBlock` cho đúng `name` và `arguments` ban đầu.

**Xử lý lỗi:**
- Parser không ném exception với bất kỳ chuỗi đầu vào nào (kể cả rỗng, rất dài, có ký tự điều khiển); mọi lỗi thành block có `parse_error`.

**Bảo mật:**
- Văn bản của model là dữ liệu: block hỏng hay mơ hồ không bao giờ được thực thi. Tool result render trong prompt vẫn đi qua đóng khung và redaction của Context Manager (Step 036).

**Giới hạn và hiệu năng:**
- Parse 1 MiB văn bản dưới 50 ms. Tối đa 32 khối mỗi response `[ĐỀ XUẤT]`; khối thứ 33 trở đi thành block có `parse_error`.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 005 – Nghiên cứu T3: giao diện tool và định dạng edit](STEP_005_research_tool_interface_edit.md): danh sách tool cơ bản và định dạng edit tạm, dùng cho bộ mẫu và smoke.
- [Step 008 – Nghiên cứu T7: khả năng gọi tool của các model dự kiến](STEP_008_research_provider_tool_calling.md): model nào cần chế độ `text`, version vLLM và chat template của chúng.
- [Step 022 – Adapter openai_compatible (OpenAI, vLLM) (P2-04)](STEP_022_adapter_openai_compatible.md): adapter được bọc trong thực tế; ánh xạ `response_schema` sang `response_format`.

**Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md).

**Quyết định cần có:** ADR-023 (đã chốt, quyết định vai trò của chế độ này); ADR-005 (Accepted); định dạng khối chốt trong Step này; ngôn ngữ hint theo I-16.

**Công cụ / môi trường:** một provider local (vLLM) chạy model cần chế độ `text` theo Step 008, cho thử nghiệm ở Task 1 và smoke; test mặc định không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/providers/text_tools.py` | `render_tools_text`, `parse_tool_blocks`, `TextToolCallingAdapter`, `wrap_text_mode` |
| Fixture | `python/tests/fixtures/providers/text_tools/` | ≥30 mẫu + kết quả mong đợi; `FORMAT_DECISION.md` |
| Test | `python/tests/unit/providers/test_text_tools.py` | Parser, chuyển request, tất định |
| Test | `python/tests/integration/providers/test_text_tools_live.py` | Thử nghiệm định dạng và smoke, đánh dấu `live` |
| Tài liệu | `docs/architecture/model-provider.md` §4.3 | Định dạng khối và tool result đã chốt |

## 7. Acceptance Criteria

- [ ] AC1. Parser pass ≥30 mẫu fixture, gồm ít nhất: 8 mẫu hợp lệ (một khối, nhiều khối, khoảng trắng lạ, arguments rỗng), 8 mẫu JSON hỏng (thiếu ngoặc, dấu phẩy thừa, chuỗi không đóng, `arguments` là mảng, thiếu `name`), 5 mẫu lẫn văn bản trước, giữa và sau khối, 4 mẫu mơ hồ (JSON ngoài khối, nhãn ```` ```json ````, khối trong khối code khác), 3 mẫu có ```` ``` ```` hoặc thẻ đóng nằm trong chuỗi JSON, 2 mẫu có khoá trùng.
- [ ] AC2. Với mọi mẫu thuộc nhóm hỏng và mơ hồ, `valid_calls()` rỗng và mỗi lỗi có `parse_error` khác rỗng.
- [ ] AC3. Qua 3 lượt với `ScriptedProvider` làm `inner`: request nhận được có `tools` rỗng, message đầu là văn bản tool giống hệt từng byte ở cả 3 lượt, và assertion prefix L0–L3 của `ScriptedProvider` (Step 020) không báo lỗi.
- [ ] AC4. Render một `ToolCallBlock` vào lịch sử rồi parse lại cho đúng `name` và `arguments` (50 mẫu ngẫu nhiên có seed cố định, gồm chuỗi tiếng Việt và ký tự ```` ` ````).
- [ ] AC5. `stop_reason`: response có 1 lời gọi hợp lệ → `tool_use`; chỉ có văn bản → `end_turn`; chỉ có khối hỏng → `end_turn` kèm block có `parse_error`.
- [ ] AC6. `wrap_text_mode` trả nguyên adapter với hồ sơ `native` và trả `TextToolCallingAdapter` với hồ sơ `text`.
- [ ] AC7. `FORMAT_DECISION.md` có bảng tỷ lệ parse thành công của hai định dạng trên ≥20 prompt mỗi model; model-provider.md §4.3 có định dạng đã chốt và ví dụ.
- [ ] AC8. Smoke (`@pytest.mark.live`, thủ công) với model cần chế độ `text`: yêu cầu "tạo file abc.py in ra hello" chạy 10 lần, ≥9 lần cho một lời gọi hợp lệ tới tool ghi file của nhóm cơ bản với `path` là `abc.py`; kết quả ghi vào mục 9.
- [ ] AC9. `python -m pytest python/tests/unit/providers/test_text_tools.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** parser trên bộ fixture; chuyển request (xoá tool native, chèn L0, dịch `tier_ends`, gộp role, render lịch sử); round-trip render ↔ parse; `stop_reason`; giới hạn số khối; chuỗi đầu vào bất thường không làm parser ném exception (fuzz có seed bằng `random`, không thêm thư viện).
- **Live (thủ công, `@pytest.mark.live`):** thử nghiệm định dạng (Task 1); smoke (AC8); guided decoding nếu provider hỗ trợ.
- **Lệnh:** `python -m pytest python/tests/unit/providers/test_text_tools.py -q`; `ruff check .`; `ruff format --check .`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn D, khối P2 |
