# Step 020 – Định dạng canonical, ProviderAdapter và provider giả

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-04 (phần), P2-07 (provider giả); [model-provider](../../architecture/model-provider.md) §4.2, §5; [testing/strategy](../../testing/strategy.md) §4; ADR-034; ADR-036
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Mọi tầng phía trên provider (Context Manager, Agent Core, Runtime) làm việc với một định dạng message, request, response trung lập và một Protocol `ProviderAdapter` duy nhất, với taxonomy lỗi provider chuẩn hoá. `ScriptedProvider` cho phép kiểm thử mọi tầng đó mà không gọi model thật, đồng thời tự kiểm các bất biến của ADR-005.

## 2. Description

**Theo ADR-037:** adapter provider là plugin, chỉ import `shiro.contracts`. Vì vậy kiểu canonical (task 1) và kiểu của `base.py` (task 5) đặt ở `python/contracts/providers.py`; `canonical.py` và `base.py` chỉ import lại. Provider giả (`scripted.py`) là công cụ test, không phải plugin đi kèm.

[model-provider](../../architecture/model-provider.md) §4.2 định nghĩa message (role `system`/`user`/`assistant`/`tool`, block `text`, `tool_call`, `tool_result`, `image`), tool definition, response và quy ước usage: `input` là tổng token input, **đã gồm** `cache_read` và `cache_write`. §5 định nghĩa các thao tác của adapter và 7 loại lỗi. [agent-core](../../architecture/agent-core.md) §10 yêu cầu lịch sử lưu ở định dạng trung lập; việc chuyển đổi nằm trong adapter.

Request mang ranh giới các tầng L0–L3 ([context-and-memory](../../architecture/context-and-memory.md) §4.1) để adapter đặt cache breakpoint đúng chỗ (Step 023). Danh sách tool cố định trong phiên (ADR-005), nên tool schema được serialize tất định.

[testing/strategy](../../testing/strategy.md) §4 mô tả provider giả: kịch bản phản hồi định sẵn, assertion trên từng request, bắt buộc kiểm danh sách tool không đổi giữa các lượt, job brief có mặt, L0–L3 không đổi sau khi nén.

Tên tool đầy đủ có dạng `group.tool` ([tool-system](../../architecture/tool-system.md) §4.3). Một số provider giới hạn ký tự trong tên function (ví dụ chỉ `[a-zA-Z0-9_-]`, tối đa 64 ký tự — kiểm tài liệu provider lúc làm), nên Step này cung cấp bộ mã hoá tên hai chiều dùng chung cho adapter `[ĐỀ XUẤT · I-25]` ([ISSUES I-25](../ISSUES.md#i-25)). Tên chuẩn `group.tool` vẫn dùng trong lõi, event và tài liệu.

**Trong phạm vi:**
- Kiểu canonical, serialize tất định, cách biểu diễn tool call có arguments hỏng.
- `Capabilities`, `ProviderError` và 7 loại lỗi, Protocol `ProviderAdapter`, sự kiện stream và `collect_stream`.
- `ToolNameCodec`, ước lượng token heuristic.
- `ScriptedProvider` có assertion dựng sẵn và ghi lại request.

**Ngoài phạm vi:**
- HTTP, retry, SSE: [Step 021](STEP_021_provider_transport.md). Adapter thật: [Step 022](STEP_022_adapter_openai_compatible.md)–[024](STEP_024_adapter_gemini.md). Chế độ `text`: [Step 025](STEP_025_text_tool_calling.md).
- Hồ sơ model và factory: [Step 026](STEP_026_model_registry.md). Lắp request theo tầng: [Step 036](STEP_036_context_manager_v0.md). Đếm output sai định dạng và điều kiện dừng: [Step 037](STEP_037_agent_core_v0.md).

## 3. Tasks

1. `python/providers/canonical.py`: `Role`, các block, `Message`, `ToolDefinition`, `BlockPos`, `CanonicalRequest`, `StopReason`, `CanonicalResponse` theo mục 4. Dùng `Usage` của `shiro.contracts` (Step 016), không định nghĩa kiểu usage thứ hai.
2. Kiểm ràng buộc trong `Message.__post_init__`: `system` chỉ có `TextBlock`; `user` có `TextBlock`, `ImageBlock`; `assistant` có `TextBlock`, `ToolCallBlock`; `tool` chỉ có `ToolResultBlock`; danh sách block không rỗng. Sai → `ValueError` nêu role và loại block.
3. Tool call hỏng: `ToolCallBlock` có `parse_error` (khác `None` khi arguments không phải JSON object hợp lệ) và `raw_arguments` (chuỗi gốc). Adapter tạo block này thay vì ném exception; Core không thực thi block có `parse_error` mà trả ToolResult lỗi kèm hint và tăng bộ đếm malformed.
4. Serialize tất định qua `canonical_json` của Step 016: `request_to_jsonable(request)`, `tools_fingerprint(tools) -> str` (sha256 của dạng canonical), `prefix_bytes(request, through="L3") -> bytes` (tools và các message tới block cuối của tầng). Thứ tự tool giữ nguyên như trong request; thứ tự khoá trong schema được sắp xếp.
5. `python/providers/base.py`: `ProviderErrorKind`, `RETRYABLE_KINDS`, `ProviderError`, Protocol `ProviderAdapter`, các kiểu sự kiện stream, `collect_stream(events) -> CanonicalResponse`, `heuristic_estimate_tokens(request)`. Không định nghĩa kiểu năng lực riêng: dùng `ProviderProfile` và `ModelCapabilities` của `shiro.contracts` (Step 016, ADR-023); `base.py` chỉ re-export `Capabilities = ModelCapabilities` cho gọn. Mỗi adapter được dựng từ một `ProviderProfile` (`base_url`, `model`, `adapter_options`, năng lực, `context_window`, `max_output`) cùng giá trị key đã đọc qua SecretStore; adapter không đọc cấu hình hay biến môi trường.
6. Trong `base.py`, `ToolNameCodec`: mã hoá `.` thành `__` (`operating_system.write` → `operating_system__write`); kiểm tên sau mã hoá khớp regex của provider và không quá `max_len`. Hai tên khác nhau mà trùng nhau sau mã hoá → `ValueError` khi dựng codec. `decode` dùng bảng tra dựng từ chính danh sách tool của request; tên lạ trả nguyên văn để Core báo `unknown_tool`.
7. `heuristic_estimate_tokens`: `ceil(số byte UTF-8 của request_to_jsonable / 3) + 4 × số message` `[ĐỀ XUẤT]`. Công thức chủ ý ước lượng thừa (an toàn, [context-and-memory](../../architecture/context-and-memory.md) §10); adapter dùng tokenizer của provider nếu có mà không cần thêm dependency.
8. `python/providers/scripted.py`: `ScriptStep`, `ScriptedProvider` và các hàm dựng `text()`, `tool_call()`, `finish()` (tool call tới tool điều khiển `finish`), `fail(kind)`. Hành vi:
   - Trả phản hồi theo đúng thứ tự kịch bản; bước có `error` thì ném `ProviderError` đó.
   - Ghi bản sao sâu của mọi request vào `requests`, để test khác kiểm tra sau (ví dụ quét secret ở Step 043).
   - Hết kịch bản → `ScriptExhaustedError` nêu số bước đã dùng và tóm tắt request cuối.
   - Assertion của từng bước (`expect`) và assertion dựng sẵn: danh sách tool không đổi (so `tools_fingerprint` với request đầu); `job_brief` (nếu truyền) xuất hiện trong một `TextBlock` thuộc L0–L3; `prefix_bytes(..., "L3")` không đổi giữa các request, đây là cách kiểm "L0–L3 giữ nguyên sau nén". Vi phạm → `ScriptAssertionError` (lớp con của `AssertionError`, không phải `ProviderError`, để Core không nuốt nó như lỗi provider), nêu tầng hoặc tool khác biệt đầu tiên.
   - `usage` không có trong kịch bản thì tính tất định từ heuristic; id tool call mặc định là `call_<chỉ số bước>`.
   - `stream()` phát sự kiện từ phản hồi của bước (chia text thành đoạn 16 ký tự) và kết thúc bằng `StreamCompleted`.
   - `from_file(path)` đọc kịch bản JSON `[ĐỀ XUẤT]`, dùng cho e2e (Step 042).
9. Viết test theo mục 8.
10. Theo ADR-034, định nghĩa bộ mã lỗi chuẩn cho lời gọi model trong định dạng canonical: `context_window_exceeded`, `empty_response`, `timeout`, `rate_limited`, `auth_failed`, `aborted`, `provider_error`. ScriptedProvider phát được từng mã; adapter (Step 022–025) ánh xạ lỗi của provider sang bộ mã này.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True, slots=True)
class ToolCallBlock:
    id: str
    name: str                                   # tên đầy đủ "group.tool"
    arguments: Mapping[str, Any]
    raw_arguments: str | None = None
    parse_error: str | None = None

@dataclass(frozen=True, slots=True)
class CanonicalRequest:
    model: str                                  # ProviderProfile.model
    messages: tuple[Message, ...]
    tools: tuple[ToolDefinition, ...]
    max_tokens: int
    tier_ends: Mapping[str, BlockPos]           # "L1".."L3" → block cuối của tầng; L0 = cuối `tools`
    temperature: float | None = None
    stop_sequences: tuple[str, ...] = ()
    response_schema: Mapping[str, Any] | None = None   # ép output theo JSON Schema (Step 025)

@dataclass(frozen=True, slots=True)
class CanonicalResponse:
    blocks: tuple[Block, ...]
    stop_reason: StopReason                     # end_turn | tool_use | max_tokens | error
    usage: Usage                                # input đã gồm cache_read và cache_write
    model: str
    stop_detail: str | None = None              # lý do khi stop_reason = error

class ProviderError(Exception):
    kind: ProviderErrorKind                     # rate_limit | overloaded | context_overflow | auth
                                                # | invalid_request | server | network
    retryable: bool                             # mặc định: kind ∈ RETRYABLE_KINDS
    retry_after: float | None                   # giây
    status: int | None
    provider: str
    request_id: str | None

class ProviderAdapter(Protocol):
    name: str
    def capabilities(self, model: str) -> Capabilities: ...
    async def complete(self, request: CanonicalRequest) -> CanonicalResponse: ...
    def stream(self, request: CanonicalRequest) -> AsyncIterator[StreamEvent]: ...
    def estimate_tokens(self, request: CanonicalRequest) -> int: ...
    def normalize_error(self, exc: BaseException) -> ProviderError: ...
```

- `Capabilities` (= `ModelCapabilities` của contracts: `tool_calling: "native" | "text"`, `parallel_tool_calls`, `strict_schema`, `prompt_cache: "explicit" | "automatic" | "none"`) cùng `context_window`, `max_output` lấy từ `ProviderProfile` (contracts §7). `capabilities(model)` trả năng lực của `ProviderProfile` mà adapter được dựng; `model` khác `ProviderProfile.model` → `ProviderError(invalid_request)`. Không suy năng lực từ tên model. `pinned_extra` không thuộc adapter: Context Manager và Tool Registry dùng nó để dựng danh sách tool cố định của phiên.
- Sự kiện stream: `TextDelta(text)`, `ToolCallStarted(id, name)`, `ToolCallArgsDelta(id, fragment)`, `ToolCallFinished(id)`, `StreamCompleted(response)`.

**Hành vi:**
- `stop_reason = tool_use` khi và chỉ khi response có ít nhất một `ToolCallBlock` không có `parse_error`; `RETRYABLE_KINDS` = {`rate_limit`, `overloaded`, `server`, `network`}.
- `collect_stream` của một stream cho kết quả bằng `complete` với cùng request (adapter phải giữ tính chất này).
- Kiểu canonical bất biến; adapter không sửa request nhận được.

**Xử lý lỗi:**
- `ValueError` cho message sai ràng buộc và codec trùng tên. `ScriptExhaustedError`, `ScriptAssertionError` chỉ dùng trong test và không bao giờ bị chuyển thành `ProviderError`.

**Bảo mật:**
- `ProviderError.message` phải được adapter che bằng Redactor trước khi ném (Step 021 làm ở tầng transport). `ScriptedProvider` không mở kết nối mạng.

**Giới hạn và hiệu năng:**
- `heuristic_estimate_tokens` cho request 1 MiB dưới 20 ms. `ToolNameCodec`: tối đa 64 ký tự mặc định, cấu hình được theo adapter.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 016 – Contracts as code và quy tắc phân lớp package](STEP_016_contracts_as_code.md): `Usage`, `ProviderProfile` và `ModelCapabilities`, `canonical_json`, quy tắc phân lớp (providers ở L2).

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-005 (Accepted: danh sách tool cố định trong phiên); ADR-023 (provider do người dùng cấu hình); tên trường usage thống nhất trong contracts v1 (Step 010).

**Công cụ / môi trường:** Không có yêu cầu riêng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/providers/canonical.py` | Message, block, request, response, serialize tất định |
| Module | `python/providers/base.py` | `ProviderError`, `ProviderAdapter`, sự kiện stream, `ToolNameCodec`, heuristic; re-export `Capabilities` |
| Module | `python/providers/scripted.py` | `ScriptedProvider`, `ScriptStep`, hàm dựng kịch bản |
| Test | `python/tests/unit/providers/test_canonical.py`, `test_base.py`, `test_scripted.py` | Unit test |
| Fixture | `python/tests/fixtures/providers/scripted/` | Kịch bản JSON mẫu |

## 7. Acceptance Criteria

- [ ] AC1. Bảng ít nhất 8 tình huống message sai (ví dụ `system` chứa `ToolCallBlock`, `tool` chứa `TextBlock`, danh sách block rỗng) đều ném `ValueError` nêu role; mọi tổ hợp hợp lệ trong bảng dựng được.
- [ ] AC2. Hai danh sách tool cùng nội dung, khác thứ tự chèn khoá trong `input_schema`, cho cùng `tools_fingerprint`; đổi một ký tự trong `description` làm fingerprint đổi.
- [ ] AC3. `ProviderError(kind=k).retryable` đúng với `RETRYABLE_KINDS` cho cả 7 loại (test tham số hoá).
- [ ] AC4. Kịch bản 3 bước trả 3 phản hồi đúng thứ tự; lần gọi thứ 4 → `ScriptExhaustedError` có chuỗi "3"; `requests` có 3 phần tử bằng các request đã gửi, và sửa đối tượng gốc sau khi gửi không làm đổi bản đã ghi.
- [ ] AC5. Lượt 2 có `description` của một tool khác lượt 1 → `ScriptAssertionError` nêu tên tool; `job_brief` vắng mặt → lỗi; nội dung L2 đổi giữa hai lượt → lỗi nêu `L2`; thêm message vào L5 → không lỗi.
- [ ] AC6. `collect_stream(provider.stream(req))` bằng `await provider.complete(req)` cho phản hồi text, một tool call và hai tool call.
- [ ] AC7. `ToolNameCodec`: `operating_system.write` mã hoá rồi giải mã về đúng tên; tên đã mã hoá khớp `^[a-zA-Z0-9_-]{1,64}$`; hai tên `x_.y` và `x._y` (cùng thành `x___y`) → `ValueError` khi dựng codec; tên lạ được giải mã nguyên văn.
- [ ] AC8. `heuristic_estimate_tokens` không nhỏ hơn `số ký tự / 4` trên mọi fixture request (ước lượng thừa).
- [ ] AC9. `python -m pytest python/tests/unit/providers -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/providers` không import lớp L2 trở lên ngoài chính nó).
- [ ] AC10. Mỗi mã lỗi chuẩn có ít nhất một kịch bản ScriptedProvider và một test cho thấy lớp gọi nhận đúng mã (ADR-034).

## 8. Testing

- **Unit:** ràng buộc message; serialize tất định và fingerprint; `prefix_bytes` theo từng tầng; `ProviderError`; codec tên; heuristic; ScriptedProvider (thứ tự, hết kịch bản, ghi request, từng assertion dựng sẵn, `expect` của bước, `fail(kind)`, stream).
- **Scripted-agent:** chưa có Core ở Step này; Step 037 dùng `ScriptedProvider` cho bộ scripted-agent test.
- **Lệnh:** `python -m pytest python/tests/unit/providers -q`; `ruff check .`; `ruff format --check .`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 10 và AC10 (bộ mã lỗi chuẩn cho lời gọi model) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2 |
