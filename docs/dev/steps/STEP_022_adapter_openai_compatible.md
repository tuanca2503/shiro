# Step 022 – Adapter openai_compatible (OpenAI, vLLM) (P2-04)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-04; ADR-007; ADR-023; [model-provider](../../architecture/model-provider.md) §4.1; [ISSUES I-20](../ISSUES.md#i-20); ADR-036; ADR-038
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

`OpenAICompatibleAdapter` hiện thực `ProviderAdapter` cho OpenAI và mọi endpoint tương thích, gồm model local qua vLLM. Adapter chọn Chat Completions hoặc Responses theo cấu hình của provider, gọi tool native (kể cả nhiều tool call song song), chuẩn hoá usage theo quy ước của Shiro và hỗ trợ stream. Mọi hành vi được kiểm bằng cassette replay, không gọi mạng.

## 2. Description

**Theo ADR-036:** Step 008 (đo khả năng gọi tool) ở giai đoạn D; adapter theo API OpenAI-compatible chuẩn, số đo của Step 008 bổ sung sau.

ADR-023: cấu hình là danh sách provider, mỗi provider có `base_url`, `model` và đúng một `api_key` dạng tham chiếu `env:NAME` hoặc `secret:NAME`; model local chỉ là một provider. Phần cập nhật 2026-11-28 của ADR-023 chốt trường `adapter` với mặc định `openai_compatible`, vì phần lớn model local và nhiều dịch vụ cloud có endpoint tương thích ([ISSUES I-20](../ISSUES.md#i-20)). Vì vậy adapter này là đường chính cho cả OpenAI lẫn vLLM nội bộ. [model-provider](../../architecture/model-provider.md) §10 lưu ý parser tool call của vLLM phụ thuộc chat template của từng model; model gọi tool yếu dùng chế độ `text` ([Step 025](STEP_025_text_tool_calling.md)).

Adapter được dựng từ một `ProviderProfile` (Step 016, 020) và giá trị key đã đọc qua SecretStore (Step 026 làm việc này). Năng lực (`tool_calling`, `parallel_tool_calls`, `strict_schema`, `prompt_cache`) đọc từ hồ sơ, không suy từ tên model. Thiết lập riêng của adapter nằm trong `adapter_options` `[ĐỀ XUẤT]`, chốt ở contracts v1:

| Khoá | Giá trị | Mặc định |
|---|---|---|
| `api` | `chat_completions` \| `responses` | `chat_completions` |
| `headers` | header bổ sung, không chứa secret (secret duy nhất của provider là `api_key`; Step 018 từ chối header chứa secret) | rỗng |
| `auth_header` | header mang key: `Authorization` (gửi `Bearer <key>`) hoặc tên khác cho gateway nội bộ (gửi key nguyên văn) | `Authorization` |
| `system_role` | `system` \| `developer` | `system` |
| `max_tokens_field` | `max_tokens` \| `max_completion_tokens` (kiểm tài liệu provider lúc làm) | `max_tokens` |
| `send_parallel_tool_calls` | gửi trường `parallel_tool_calls` hay không (một số server từ chối trường lạ) | `true` |
| `store` | chỉ cho `responses`: cho phép provider lưu response | `false` |
| `allow_insecure_http` | cho phép `http://` tới host không phải loopback (vLLM trong mạng nội bộ) | `false` |

**Trong phạm vi:**
- Chuyển canonical ↔ Chat Completions và ↔ Responses (message, tool, tool call, tool result, ảnh, `response_schema`).
- Tool call song song, arguments hỏng thành block lỗi, ánh xạ `stop_reason`, usage, strict schema, stream SSE.
- Phân loại lỗi riêng của OpenAI và vLLM; cassette và test replay.

**Ngoài phạm vi:**
- Chế độ `text`: [Step 025](STEP_025_text_tool_calling.md). Đọc key, chọn provider, factory adapter: [Step 026](STEP_026_model_registry.md).
- Tool tích hợp sẵn của OpenAI, giữ reasoning item giữa các lượt khi `store: false`, tokenizer riêng (`tiktoken` là dependency mới, không thêm).

## 3. Tasks

1. Plugin `python/plugins/provider/openai_compatible/` (`manifest.json` theo Step 095; chỉ import `shiro.contracts`, ADR-037): lớp `OpenAICompatibleAdapter(profile, *, api_key, transport, retry)`. Kiểm khi dựng: `profile.adapter == "openai_compatible"`; `base_url` là `https://`, hoặc `http://` tới `localhost`/`127.0.0.1`/`::1`, hoặc `http://` khác khi `allow_insecure_http: true` (ghi log cảnh báo một lần); `base_url` không chứa thông tin đăng nhập (`user:pass@`). Sai → `ValueError` nêu trường.
2. URL: `<base_url bỏ "/" cuối>/chat/completions` hoặc `/responses`. Header: key trong `auth_header` (mặc định `Authorization: Bearer <key>`); provider local không bật xác thực (vLLM chạy không có `--api-key`) bỏ qua header này, nên người dùng trỏ `api_key` tới một biến env chứa giá trị giữ chỗ. Thêm `adapter_options.headers` nguyên văn.
3. Request Chat Completions:
   - `system` → một message `{"role": <system_role>, "content": <các TextBlock nối bằng "\n\n">}`; `user` chỉ có text → `content` là chuỗi, có ảnh → danh sách part `text` và `image_url` (data URL base64).
   - `assistant` → `content` (text hoặc `null`) và `tool_calls` `[{"id", "type": "function", "function": {"name": <tên đã mã hoá>, "arguments": <canonical JSON; hoặc raw_arguments nếu block có parse_error>}}]`.
   - Mỗi `ToolResultBlock` → một message `{"role": "tool", "tool_call_id", "content"}`. Định dạng này không có cờ lỗi; `is_error` đã nằm trong nội dung ToolResult do Core định dạng.
   - `tools` → `[{"type": "function", "function": {"name", "description", "parameters", "strict"?}}]`, tên qua `ToolNameCodec` (Step 020, [ISSUES I-25](../ISSUES.md#i-25)), đúng thứ tự trong request; `tool_choice: "auto"`.
   - `strict: true` chỉ khi `capabilities.strict_schema` và schema tương thích (mọi object có `additionalProperties: false` và mọi property nằm trong `required`); ngược lại bỏ trường `strict`.
   - `parallel_tool_calls: false` khi capability là `false` và `send_parallel_tool_calls` là `true`.
   - `max_tokens` (hoặc `max_completion_tokens`), `temperature`, `stop` (tối đa 4); `response_schema` → `response_format: {"type": "json_schema", "json_schema": {"name": "shiro_output", "schema": ..., "strict": true}}`.
4. Response Chat Completions (`choices[0]`): `content` khác rỗng → `TextBlock`; mỗi `tool_calls[i]` → `ToolCallBlock` với tên đã giải mã; `arguments` không parse được hoặc không phải object → `ToolCallBlock(arguments={}, raw_arguments=..., parse_error=...)`, không ném exception. Thiếu `id` (một số parser của vLLM) → `call_<i>` và log cảnh báo. `finish_reason`: `tool_calls` → `tool_use`; `stop` → `end_turn`, hoặc `tool_use` nếu có tool call hợp lệ; `length` → `max_tokens`; `content_filter` → `error` (`stop_detail="content_filter"`).
5. Usage: `prompt_tokens` (đã gồm phần cache) → `input`; `completion_tokens` → `output`; `prompt_tokens_details.cached_tokens` → `cache_read` (vắng → 0); `cache_write` = 0.
6. Request và response Responses API: message thành item `message` với part `input_text`/`input_image` (người dùng, system) và `output_text` (assistant); tool call → item `function_call` (`call_id`, `name`, `arguments`); tool result → `function_call_output` (`call_id`, `output`); tool → `{"type": "function", "name", "description", "parameters", "strict"?}`; `max_output_tokens`; `store` theo `adapter_options`. Response: item `message` → `TextBlock`, `function_call` → `ToolCallBlock`; `status: incomplete` với lý do `max_output_tokens` → `max_tokens`; usage từ `input_tokens`, `output_tokens`, `input_tokens_details.cached_tokens`. Đối chiếu tên trường với tài liệu API lúc làm.
7. Stream qua `Transport.stream_sse` (Step 021):
   - Chat: `stream: true`, `stream_options: {"include_usage": true}`; `delta.content` → `TextDelta`; `delta.tool_calls[*]` gom theo `index` (chunk đầu có `id`, `function.name`; các chunk sau nối `function.arguments`); chunk usage (danh sách `choices` rỗng) ở cuối; `data: [DONE]` kết thúc.
   - Responses: `response.output_text.delta`, `response.output_item.added`, `response.function_call_arguments.delta`, `response.completed`, `response.incomplete`, `response.failed`, `error`. Loại event lạ bị bỏ qua (log DEBUG).
   - Kết quả của `collect_stream` phải bằng kết quả non-stream cho cùng nội dung.
8. `normalize_error`: dùng `default_status_error` của Step 021 rồi tinh chỉnh: 429 có `error.code == "insufficient_quota"` → `rate_limit`, `retryable=False`; 400 có `error.code == "context_length_exceeded"` hoặc message khớp `maximum context length` (thông báo của vLLM) → `context_overflow`; 404 (model không tồn tại) → `invalid_request` có tên model trong thông báo.
9. `estimate_tokens` → `heuristic_estimate_tokens` (Step 020). `complete` bọc lời gọi bằng `with_retry` (Step 021).
10. Cassette trong `python/tests/fixtures/providers/openai_compatible/chat/` và `.../responses/`: `text`, `tool_call_1`, `tool_call_parallel_2`, `malformed_args`, `max_tokens`, `rate_limit_429`, `auth_401`, cùng bản stream của 5 kịch bản đầu. Ghi bằng test `live` với OpenAI và, nếu chủ dự án có cấu hình, với một provider vLLM local. Kịch bản khó tạo từ model thật (`malformed_args`, `rate_limit_429`) được viết tay và có `"synthetic": true` trong cassette.
11. Viết test theo mục 8.
12. Theo ADR-038: thêm test mô phỏng. Một server OpenAI giả chạy trên `127.0.0.1` (cổng ngẫu nhiên), trả theo kịch bản: text, tool call, stream SSE, lỗi 429 kèm `retry-after`, lỗi 500, đứt kết nối giữa stream. Adapter thật và transport thật (Step 021) gọi tới server đó. Test này bổ sung cho cassette, không thay cassette.

## 4. Technical Requirements

**Interface:**

```python
class OpenAICompatibleAdapter:            # hiện thực ProviderAdapter (Step 020)
    name = "openai_compatible"
    def __init__(self, profile: ProviderProfile, *, api_key: SecretValue,
                 transport: Transport, retry: RetryPolicy) -> None: ...
    def capabilities(self, model: str) -> Capabilities: ...
    async def complete(self, request: CanonicalRequest) -> CanonicalResponse: ...
    def stream(self, request: CanonicalRequest) -> AsyncIterator[StreamEvent]: ...
    def estimate_tokens(self, request: CanonicalRequest) -> int: ...
    def normalize_error(self, exc: BaseException) -> ProviderError: ...
```

**Hành vi:**
- Adapter không có trạng thái giữa các lời gọi ngoài connection pool; cùng request cho cùng body (serialize tất định), nên prefix ổn định cho cache tự động của provider.
- Không có tên model nào trong code: mọi khác biệt giữa model đi qua `capabilities` và `adapter_options`.

**Xử lý lỗi:**
- Response 2xx nhưng JSON không đúng cấu trúc mong đợi → `ProviderError(server)` có đoạn đầu body (đã che). Arguments hỏng không phải lỗi provider (Task 4).

**Bảo mật:**
- Key chỉ nằm trong header `auth_header` lúc gửi; không có secret nào khác trong request. `store: false` mặc định với Responses `[ĐỀ XUẤT]`, để provider không lưu code. `http://` tới máy khác phải bật rõ `allow_insecure_http` (Task 1).

**Giới hạn và hiệu năng:**
- Chuyển đổi request 1 MiB dưới 20 ms. Stream không gom toàn bộ body trước khi phát event.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)](STEP_002_owner_decisions.md): ADR-023 (danh sách provider, model local là một provider, người dùng chọn provider).
- [Step 021 – Provider transport: HTTP client, retry, lỗi chuẩn hoá, SSE, record/replay](STEP_021_provider_transport.md): `Transport`, `with_retry`, `SseParser`, `default_status_error`, cassette.
- [Step 095 – Plugin loader v0: nạp plugin đi kèm từ manifest](STEP_095_plugin_loader_v0.md): định dạng manifest, nạp plugin `provider`.

**Phụ thuộc đã cắt (ADR-036):** Step 008: Step 008 (đo khả năng gọi tool) ở giai đoạn D; adapter theo API OpenAI-compatible chuẩn, số đo của Step 008 bổ sung sau.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-023 (đã chốt, gồm trường `adapter` mặc định `openai_compatible` và một `api_key` mỗi provider); `adapter_options` theo contracts v1 (`[ĐỀ XUẤT]`); ADR-007.

**Công cụ / môi trường:** key OpenAI và/hoặc một endpoint vLLM local để ghi cassette và chạy test `live` thủ công; test mặc định không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/plugins/provider/openai_compatible/` | Adapter, chuyển đổi Chat Completions và Responses, stream, phân loại lỗi |
| Fixture | `python/tests/fixtures/providers/openai_compatible/chat/`, `.../responses/` | Cassette (thật và `synthetic`) |
| Test | `python/tests/unit/providers/test_openai_compatible.py` | Replay, chuyển đổi, usage, strict, lỗi |
| Test | `python/tests/integration/providers/test_openai_compatible_live.py` | Ghi cassette, đánh dấu `live`, bỏ qua mặc định |

## 7. Acceptance Criteria

- [ ] AC1. Replay Chat Completions: `text` → một `TextBlock`, `end_turn`, usage đúng; `tool_call_1` → `ToolCallBlock` tên `operating_system.write` (đã giải mã) và `arguments` là dict, `tool_use`; `tool_call_parallel_2` → 2 block đúng thứ tự, id khác nhau; `malformed_args` → `ToolCallBlock` có `parse_error` và `raw_arguments`, không exception; `max_tokens` → `max_tokens`; `rate_limit_429` → `ProviderError(rate_limit)` retryable với `retry_after` từ header; `auth_401` → `ProviderError(auth)` không retry (cassette có đúng 1 interaction).
- [ ] AC2. Bản stream của 5 kịch bản đầu cho kết quả `collect_stream` bằng bản non-stream.
- [ ] AC3. Replay Responses API cho `text`, `tool_call_1`, `tool_call_parallel_2`, `malformed_args`, `max_tokens` đạt cùng kết quả như AC1.
- [ ] AC4. Response dựng tay có `prompt_tokens=1200`, `cached_tokens=1000`, `completion_tokens=50` → `Usage(input=1200, output=50, cache_read=1000, cache_write=0)`.
- [ ] AC5. Body request (đọc từ cassette): `strict: true` khi capability bật và schema tương thích; không có `strict` khi schema có trường tuỳ chọn hoặc capability tắt; `parallel_tool_calls: false` khi capability tắt.
- [ ] AC6. `base_url` `http://10.0.0.5:8000/v1` → `ValueError` khi không có `allow_insecure_http`; `http://localhost:8000/v1` hợp lệ; `https://user:pass@x/v1` → `ValueError`.
- [ ] AC7. Test quét mã nguồn `openai_compatible.py` không thấy tên model (regex `gpt-|o[1-9]-|llama|qwen|mistral`, không phân biệt hoa thường); đổi `capabilities.parallel_tool_calls` trong hồ sơ làm body đổi theo mà không sửa code.
- [ ] AC8. Không file nào dưới `python/tests/fixtures/providers/openai_compatible/` chứa header `authorization` hay chuỗi khớp mẫu key của Redactor.
- [ ] AC9. `python -m pytest python/tests/unit/providers/test_openai_compatible.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC10. Test mô phỏng chạy adapter thật qua server giả: stream có tool call được ghép đúng; 429 có `retry-after` được retry; đứt kết nối giữa stream → `ProviderError` loại `network` với `delivery == "ambiguous"` (ADR-038).

## 8. Testing

- **Unit:** chuyển đổi từng loại message và block (bảng); tool name codec; strict; `response_schema`; usage; `finish_reason`; phân loại lỗi (`insufficient_quota`, `context_length_exceeded`, thông báo của vLLM); kiểm `base_url`.
- **Replay:** các cassette ở Task 10, cả non-stream và stream, với fixture chặn mạng của Step 021.
- **Live (thủ công, `@pytest.mark.live`):** ghi lại cassette với OpenAI và vLLM local nếu có; chạy khi đổi version API.
- **Lệnh:** `python -m pytest python/tests/unit/providers/test_openai_compatible.py -q`; `ruff check .`; `ruff format --check .`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2; Bỏ phụ thuộc Step 008 |
| 2026-11-30 | NOT_STARTED | Theo ADR-037: plugin đi kèm ở `python/plugins/`, thêm phụ thuộc Step 095 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 12 và AC10 (test mô phỏng với server OpenAI giả) |
