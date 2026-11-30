# Step 024 – Adapter gemini (P2-05)

> **Giai đoạn:** B — Plugin hoá và nhóm công việc · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Important · **Ánh xạ:** P2-05; ADR-007; [model-provider](../../architecture/model-provider.md) §4.1, §4.2; ADR-036
> **Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md) · **Cập nhật:** 2026-11-30

## 1. Objective

`GeminiAdapter` hiện thực `ProviderAdapter` cho Gemini qua `generateContent` và `streamGenerateContent`: function declarations ↔ canonical, JSON Schema của tool được chuyển sang tập con Gemini hỗ trợ (lỗi rõ khi không chuyển được), usage chuẩn hoá, phản hồi bị chặn bởi safety trả `stop_reason = error` kèm lý do. Mọi schema tool cơ bản chuyển được, kiểm bằng test tự phát hiện schema.

## 2. Description

Gemini mô tả tham số function bằng một tập con của OpenAPI Schema, không phải JSON Schema 2020-12 đầy đủ. Một số version API có thêm trường nhận JSON Schema trực tiếp (ví dụ `parametersJsonSchema`); dùng trường nào phải đối chiếu tài liệu provider lúc làm và ghi vào docstring. Shiro tự validate tham số ở Tool Registry ([Step 031](STEP_031_tool_registry.md)), nên chuyển schema được phép bỏ ràng buộc (provider ép lỏng hơn), nhưng không được đổi nghĩa; không chuyển được thì báo lỗi, không đoán.

Quy ước usage ([model-provider](../../architecture/model-provider.md) §4.2): `promptTokenCount` đã gồm `cachedContentTokenCount` → `input`; `cachedContentTokenCount` → `cache_read`.

Provider khai báo rõ `adapter: gemini` (mặc định của trường này là `openai_compatible`) cùng `base_url` (ví dụ `https://generativelanguage.googleapis.com/v1beta`), `model` và đúng một `api_key: env:NAME` hoặc `api_key: secret:NAME` (ADR-023, cập nhật 2026-11-28). Key gửi bằng header `x-goog-api-key`, không bao giờ qua tham số `?key=` của URL, để key không lọt vào log, exception hay cassette. `adapter_options` `[ĐỀ XUẤT]`: `schema_field` (`parameters` | `parametersJsonSchema`), `headers` (không chứa secret).

Phân loại Important: thiếu adapter này agent vẫn chạy với hai adapter còn lại.

**Trong phạm vi:**
- Chuyển canonical ↔ `contents`, `systemInstruction`, `functionCall`, `functionResponse`, `tools.functionDeclarations`.
- `to_gemini_schema`; usage; `finishReason`, `promptFeedback`; lỗi (gồm `RetryInfo`); stream SSE (`alt=sse`).
- Cassette, test replay, test chuyển schema tự phát hiện.

**Ngoài phạm vi:**
- Context caching tường minh của Gemini (`cachedContents`), chỉnh safety setting, nhiều candidate: không làm ở Step này.

## 3. Tasks

1. Plugin `python/plugins/provider/gemini/` (`manifest.json` theo Step 095; chỉ import `shiro.contracts`, ADR-037): `GeminiAdapter(profile, *, api_key, transport, retry)`. Kiểm khi dựng: `profile.adapter == "gemini"`, `base_url` là `https://`. URL `<base_url>/models/<model>:generateContent` và `<base_url>/models/<model>:streamGenerateContent?alt=sse`. Header `x-goog-api-key`.
2. Request:
   - Message `system` → `systemInstruction: {"parts": [{"text": ...}]}`.
   - `user` → `{"role": "user", "parts": [{"text"} | {"inlineData": {"mimeType", "data"}}]}`; `assistant` → `{"role": "model", "parts": [{"text"} | {"functionCall": {"name", "args"}}]}`.
   - `ToolResultBlock` → part `functionResponse` với `name` tra từ `call_id` trong lịch sử (Gemini cần tên function), `response: {"content": <text>}`, hoặc `{"error": <text>}` khi `is_error`; kèm `id` nếu version API hỗ trợ. Role của message chứa `functionResponse` theo tài liệu provider lúc làm.
   - `tools: [{"functionDeclarations": [{"name", "description", <schema_field>: ...}]}]`, tên qua `ToolNameCodec`, đúng thứ tự; `toolConfig.functionCallingConfig.mode = "AUTO"`.
   - `generationConfig`: `maxOutputTokens`, `temperature`, `stopSequences`; `response_schema` → `responseMimeType: "application/json"` và `responseSchema` đã chuyển.
3. `to_gemini_schema(schema, *, tool) -> dict` (hàm thuần) khi `schema_field = parameters`:
   - Bỏ: `$schema`, `$id`, `$comment`, `examples`, `default`, `additionalProperties` và các từ khoá khác không có trong tập con (danh sách đối chiếu tài liệu lúc làm); ghi danh sách từ khoá đã bỏ ở log DEBUG.
   - Biến đổi: `const: v` → `enum: [v]` (chỉ với string); `type: ["X", "null"]` → `type: X` + `nullable: true`; `oneOf` → `anyOf` nếu API hỗ trợ `anyOf`; `$ref` cục bộ (`#/$defs/...`) được inline.
   - Lỗi `SchemaConversionError(tool, pointer, keyword)` khi: `$ref` đệ quy hoặc ra ngoài; `type` là danh sách nhiều kiểu khác `null`; từ khoá đổi nghĩa không bỏ được (ví dụ `not`, `if`/`then`, `patternProperties`); độ sâu lồng vượt giới hạn của API.
   - Khi `schema_field = parametersJsonSchema`: chỉ bỏ `$schema`, giữ phần còn lại.
4. Response (`candidates[0]`): part `text` → `TextBlock`; `functionCall` → `ToolCallBlock` (id lấy từ `functionCall.id` nếu có, nếu không là `gm_` + 12 ký tự hex đầu của sha256 của `canonical_json([name, args, vị trí part])`); `args` không phải object → block có `parse_error`.
5. `finishReason`: `STOP` → `end_turn`, hoặc `tool_use` nếu có `functionCall`; `MAX_TOKENS` → `max_tokens`; `SAFETY`, `RECITATION`, `BLOCKLIST`, `PROHIBITED_CONTENT`, `SPII` → `error` với `stop_detail` là lý do kèm danh mục trong `safetyRatings`; `MALFORMED_FUNCTION_CALL` → `error`, `stop_detail="malformed_function_call"` (Core đếm như output sai định dạng); không có candidate mà có `promptFeedback.blockReason` → `error` với lý do đó.
6. Usage: `promptTokenCount` → `input`; `cachedContentTokenCount` → `cache_read` (vắng → 0); `candidatesTokenCount` cộng `thoughtsTokenCount` (nếu có, vì được tính tiền như output — kiểm tài liệu lúc làm) → `output`; `cache_write` = 0.
7. Stream: mỗi event SSE `data:` là một `GenerateContentResponse` từng phần; nối text theo thứ tự; `functionCall` thường đến trọn trong một chunk; usage ở chunk cuối.
8. `normalize_error`: 429 / `RESOURCE_EXHAUSTED` → `rate_limit`, `retry_after` đọc từ `RetryInfo.retryDelay` (dạng `"12s"`) trong `error.details` nếu không có header; 503 / `UNAVAILABLE` → `overloaded`; 500 / `INTERNAL` → `server`; 401, 403 / `UNAUTHENTICATED`, `PERMISSION_DENIED` → `auth`; 400 / `INVALID_ARGUMENT` có message vượt giới hạn token → `context_overflow`, còn lại → `invalid_request`; 404 → `invalid_request`.
9. Cassette trong `python/tests/fixtures/providers/gemini/`: `text`, `function_call_1`, `function_call_parallel_2`, `malformed_function_call`, `max_tokens`, `safety_blocked`, `rate_limit_429`, `auth_401`, cùng bản stream của `text` và `function_call_1`. Kịch bản khó tạo từ model thật viết tay, có `"synthetic": true`.
10. Test chuyển schema tự phát hiện: tham số hoá theo mọi file `*.json` dưới `python/plugins/tool_group/**/` và `python/tests/fixtures/providers/gemini/schemas/`. Tool cơ bản ([Step 032](STEP_032_tools_operating_system.md)–[034](STEP_034_tools_shell_run.md)) được làm sau Step này, nên ở thời điểm làm Step này thư mục fixture có ít nhất 6 schema đại diện (đọc theo dải dòng, ghi file, sửa file theo định dạng tạm của Step 005, liệt kê thư mục, grep, chạy lệnh); khi Step 032–034 thêm schema thật, test tự bao phủ chúng mà không sửa code test.
11. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
class GeminiAdapter:                      # hiện thực ProviderAdapter (Step 020)
    name = "gemini"
    def __init__(self, profile: ProviderProfile, *, api_key: SecretValue,
                 transport: Transport, retry: RetryPolicy) -> None: ...

class SchemaConversionError(ValueError):
    tool: str; pointer: str; keyword: str

def to_gemini_schema(schema: Mapping[str, Any], *, tool: str) -> dict[str, Any]: ...
```

**Hành vi:**
- `to_gemini_schema` tất định, không sửa input. Chỉ bỏ hoặc biến đổi từ khoá theo bảng ở Task 3; mọi trường hợp khác giữ nguyên hoặc báo lỗi.
- Lỗi chuyển schema xảy ra khi dựng request, trước khi gửi; adapter trả `ProviderError(invalid_request)` nêu tool và JSON Pointer.

**Xử lý lỗi:**
- Response 2xx không có `candidates` và không có `promptFeedback` → `ProviderError(server)`.

**Bảo mật:**
- URL không bao giờ có `key=`; test kiểm URL của mọi interaction trong cassette.

**Giới hạn và hiệu năng:**
- Chuyển schema của 50 tool dưới 50 ms.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 021 – Provider transport: HTTP client, retry, lỗi chuẩn hoá, SSE, record/replay](STEP_021_provider_transport.md): `Transport`, `with_retry`, `SseParser`, `default_status_error`, cassette; qua Step 021 có kiểu canonical và `ToolNameCodec` của Step 020.
- [Step 095 – Plugin loader v0: nạp plugin đi kèm từ manifest](STEP_095_plugin_loader_v0.md): định dạng manifest, nạp plugin `provider`.

**Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md).

**Quyết định cần có:** ADR-007; ADR-023 (trường `adapter`, một `api_key` mỗi provider); `adapter_options` theo contracts v1 (`[ĐỀ XUẤT]`).

**Công cụ / môi trường:** key Gemini để ghi cassette và chạy test `live` thủ công; test mặc định không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/plugins/provider/gemini/` | Adapter, `to_gemini_schema`, stream, phân loại lỗi |
| Fixture | `python/tests/fixtures/providers/gemini/`, `.../gemini/schemas/` | Cassette; schema đại diện |
| Test | `python/tests/unit/providers/test_gemini.py`, `test_gemini_schema.py` | Replay, chuyển đổi, chuyển schema tự phát hiện |
| Test | `python/tests/integration/providers/test_gemini_live.py` | Ghi cassette, đánh dấu `live` |

## 7. Acceptance Criteria

- [ ] AC1. Bảng ít nhất 15 trường hợp `to_gemini_schema`: `const` → `enum`; kiểu hợp với `null` → `nullable`; `$ref` cục bộ được inline; `$ref` đệ quy → `SchemaConversionError` có `pointer`; `not` → lỗi; `additionalProperties` và `$schema` bị bỏ; schema lồng 3 cấp giữ nguyên `required` và `enum`.
- [ ] AC2. Test tự phát hiện chạy trên mọi schema dưới `python/plugins/tool_group/**/` và `python/tests/fixtures/providers/gemini/schemas/` (≥6 schema tại thời điểm làm Step này): tất cả chuyển được, hoặc nằm trong danh sách lỗi mong đợi có ghi lý do.
- [ ] AC3. Replay: `text` → `TextBlock`, `end_turn`; `function_call_1` → `ToolCallBlock` tên đã giải mã, `tool_use`; `function_call_parallel_2` → 2 block, id khác nhau; `malformed_function_call` → `error`, `stop_detail="malformed_function_call"`; `max_tokens` → `max_tokens`; `safety_blocked` → `error` với `stop_detail` có danh mục safety; `rate_limit_429` → `rate_limit` với `retry_after` đọc từ `retryDelay`; `auth_401` → `auth`.
- [ ] AC4. Response có `promptTokenCount=1500`, `cachedContentTokenCount=1000`, `candidatesTokenCount=40` → `Usage(input=1500, output=40, cache_read=1000, cache_write=0)`.
- [ ] AC5. Request: key chỉ nằm ở header `x-goog-api-key`; không URL nào trong cassette chứa `key=`; `functionResponse.name` của một tool result bằng tên của tool call cùng `call_id` trong lịch sử.
- [ ] AC6. Bản stream của `text` và `function_call_1` cho `collect_stream` bằng non-stream.
- [ ] AC7. `python -m pytest python/tests/unit/providers/test_gemini.py python/tests/unit/providers/test_gemini_schema.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** chuyển đổi message và part (bảng); tra tên function theo `call_id`; id tất định cho function call; `to_gemini_schema` (AC1, AC2); `finishReason`; usage; phân loại lỗi và `retryDelay`.
- **Replay:** cassette ở Task 9 với fixture chặn mạng.
- **Live (thủ công, `@pytest.mark.live`):** ghi cassette; kiểm schema thật của tool cơ bản được API chấp nhận khi Step 032–034 xong.
- **Lệnh:** `python -m pytest python/tests/unit/providers/test_gemini.py python/tests/unit/providers/test_gemini_schema.py -q`; `ruff check .`; `ruff format --check .`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn B, khối P2 |
| 2026-11-30 | NOT_STARTED | Theo ADR-037: plugin đi kèm ở `python/plugins/`, thêm phụ thuộc Step 095 |
