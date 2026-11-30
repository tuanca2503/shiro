# Step 023 – Adapter anthropic (P2-05)

> **Giai đoạn:** B — Plugin hoá và nhóm công việc · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-05; ADR-005; ADR-007; [model-provider](../../architecture/model-provider.md) §4.2, §4.6; ADR-036
> **Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md) · **Cập nhật:** 2026-11-30

## 1. Objective

`AnthropicAdapter` hiện thực `ProviderAdapter` cho Claude qua Messages API: system prompt tách riêng, tool use và tool result native, cache breakpoint đặt đúng ranh giới các tầng ổn định L0–L3, usage chuẩn hoá theo quy ước "input đã gồm cache", stream theo loại event của Messages API. Một test chứng minh hai lượt liên tiếp có tiền tố giống hệt từng byte tới breakpoint cuối của L3.

## 2. Description

ADR-005 (Accepted) giữ danh sách tool cố định suốt phiên vì với Anthropic, sửa tool definition làm mất toàn bộ prompt cache. [model-provider](../../architecture/model-provider.md) §4.6 cố định thứ tự prefix theo tầng: tool definitions (L0) → prompt vai trò (L1) → project instructions và danh mục (L2) → job brief (L3) → working state (L4) → lịch sử (L5). Thứ tự cache của Anthropic là tools → system → messages, khớp với thứ tự này. Context Manager ([Step 036](STEP_036_context_manager_v0.md)) đánh dấu ranh giới tầng trong `CanonicalRequest.tier_ends` (Step 020); adapter đặt `cache_control` tại đó, tối đa số breakpoint provider cho phép (kiểm tài liệu provider lúc làm; tại thời điểm viết là 4, vừa đủ cho L0–L3).

Quy ước usage ([model-provider](../../architecture/model-provider.md) §4.2): `input` = `input_tokens` + `cache_read_input_tokens` + `cache_creation_input_tokens`, vì `input_tokens` của Anthropic không gồm phần cache.

Provider khai báo rõ `adapter: anthropic` (mặc định của trường này là `openai_compatible`) cùng `base_url`, `model` và đúng một `api_key: env:NAME` hoặc `api_key: secret:NAME` (ADR-023, cập nhật 2026-11-28). `adapter_options` `[ĐỀ XUẤT]`: `anthropic_version` (mặc định `2023-06-01`), `headers` (không chứa secret; secret duy nhất là `api_key`).

**Trong phạm vi:**
- Chuyển canonical ↔ Messages API: system, message, `tool_use`, `tool_result` (có `is_error`), ảnh base64, tool.
- Đặt `cache_control` theo `tier_ends`; usage; `stop_reason`; lỗi (gồm HTTP 529 → `overloaded`); stream SSE.
- Cassette, test replay, test ổn định cache.

**Ngoài phạm vi:**
- Ánh xạ khám phá tool sang cơ chế tool search/defer loading native của Anthropic: [Step 086](STEP_086_cost_cache_registry_calibration.md).
- Extended thinking, TTL cache dài hơn mặc định, tool chạy phía server: không bật ở Step này. Đo tỷ lệ cache hit: [Step 044](STEP_044_metrics_eval_runner.md).

## 3. Tasks

1. Plugin `python/plugins/provider/anthropic/` (`manifest.json` theo Step 095; chỉ import `shiro.contracts`, ADR-037): `AnthropicAdapter(profile, *, api_key, transport, retry)`. Kiểm khi dựng: `profile.adapter == "anthropic"`, `base_url` là `https://`, có `api_key`. URL `<base_url>/v1/messages`. Header `x-api-key`, `anthropic-version`, `content-type: application/json`.
2. System: mọi message `role=system` (theo thứ tự) thành mảng `system` gồm các block `{"type": "text", "text": ...}`; không có message `system` nào trong `messages`. Dùng dạng mảng để đặt `cache_control` trên từng block.
3. Messages:
   - `user` → block `text`, `image` (`source.type = "base64"`, `media_type`, `data`).
   - `assistant` → block `text` và `tool_use` (`id`, `name` đã mã hoá bằng `ToolNameCodec`, `input`). `ToolCallBlock` có `parse_error` trong lịch sử → `input: {}`.
   - `tool` → chuyển thành message `user` chứa block `tool_result` (`tool_use_id`, `content`, `is_error`). Các message `tool` liên tiếp được gộp vào **một** message `user`, vì mọi `tool_result` của các tool call song song phải nằm ngay trong message user kế tiếp.
   - Hai message cùng role liền nhau sau bước chuyển được gộp, để chuỗi `user`/`assistant` luân phiên đúng.
4. Tools: `[{"name", "description", "input_schema"}]` đúng thứ tự trong request, tên qua `ToolNameCodec`.
5. `cache_control` chỉ khi `capabilities.prompt_cache == "explicit"`, theo hằng `MAX_CACHE_BREAKPOINTS` (đặt từ tài liệu provider lúc làm):
   - L0: tool cuối cùng trong `tools`. L1, L2, L3: block cuối của tầng theo `tier_ends`, nằm trong `system` hoặc trong `messages`.
   - Tầng rỗng hoặc vắng trong `tier_ends` thì bỏ qua. Số tầng vượt `MAX_CACHE_BREAKPOINTS` → bỏ bớt từ L0 trở lên, vì breakpoint ở tầng sau đã phủ prefix của tầng trước.
   - Giá trị `{"type": "ephemeral"}`; không đặt TTL khác mặc định.
6. `max_tokens` bắt buộc với Messages API: lấy `request.max_tokens`, không quá `profile.max_output`. `temperature`, `stop_sequences` truyền thẳng.
7. Response: block `text` → `TextBlock`; `tool_use` → `ToolCallBlock` với tên đã giải mã; `input` không phải object (bị cắt khi chạm `max_tokens`) → `ToolCallBlock` có `parse_error`. `stop_reason`: `end_turn`, `stop_sequence` → `end_turn`; `tool_use` → `tool_use`; `max_tokens` → `max_tokens` (Core sẽ yêu cầu model tiếp tục); `refusal` → `error` (`stop_detail="refusal"`); giá trị khác → `end_turn` với `stop_detail` là giá trị gốc.
8. Usage: `input = input_tokens + cache_read_input_tokens + cache_creation_input_tokens`; `cache_read = cache_read_input_tokens`; `cache_write = cache_creation_input_tokens`; `output = output_tokens`. Trường vắng tính là 0.
9. Stream (`"stream": true`) theo event của Messages API: `message_start` (usage input), `content_block_start` (`text` hoặc `tool_use` có `id`, `name`), `content_block_delta` (`text_delta`, `input_json_delta` nối `partial_json`), `content_block_stop`, `message_delta` (`stop_reason`, usage output), `message_stop`, `ping`, `error`. Loại event hoặc loại delta lạ bị bỏ qua (log DEBUG) để không vỡ khi API thêm event. Event `error` giữa stream → `ProviderError` cùng cách phân loại như HTTP.
10. `normalize_error` (trên `default_status_error` của Step 021): 529 hoặc `error.type == "overloaded_error"` → `overloaded`; 429 → `rate_limit` có `retry_after`; 401, 403 → `auth`; 400 có message khớp `prompt is too long` → `context_overflow`; 400 khác, 404, 413 → `invalid_request`; 500 → `server`.
11. Cassette trong `python/tests/fixtures/providers/anthropic/`: `text`, `tool_use_1`, `tool_use_parallel_2`, `tool_input_truncated`, `max_tokens`, `rate_limit_429`, `overloaded_529`, `auth_401`, `cache_turn_1`, `cache_turn_2`, cùng bản stream của `text`, `tool_use_1` và một stream có event `error` overloaded. Kịch bản khó tạo từ model thật (`overloaded_529`, `rate_limit_429`, stream lỗi) viết tay, có `"synthetic": true`.
12. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
class AnthropicAdapter:                   # hiện thực ProviderAdapter (Step 020)
    name = "anthropic"
    def __init__(self, profile: ProviderProfile, *, api_key: SecretValue,
                 transport: Transport, retry: RetryPolicy) -> None: ...
    # capabilities / complete / stream / estimate_tokens / normalize_error như Protocol

def build_messages_body(request: CanonicalRequest, profile: ProviderProfile,
                        codec: ToolNameCodec) -> dict[str, Any]: ...   # hàm thuần, test trực tiếp
```

**Hành vi:**
- `build_messages_body` tất định: cùng request cho cùng dict, và `canonical_json` của nó giống từng byte.
- Tiền tố ổn định: khi L0–L3 của hai request giống nhau, phần `tools`, `system` và các message tới block mang breakpoint L3 serialize giống hệt nhau, kể cả vị trí `cache_control`.

**Xử lý lỗi:**
- `tier_ends` trỏ ra ngoài danh sách message hoặc block → `ValueError` (lỗi lập trình của Context Manager), không gửi request.

**Bảo mật:**
- Key chỉ nằm trong header `x-api-key` lúc gửi; cassette bỏ header này (Step 021).

**Giới hạn và hiệu năng:**
- Số breakpoint không vượt `MAX_CACHE_BREAKPOINTS`. Dựng body cho request 1 MiB dưới 20 ms.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 021 – Provider transport: HTTP client, retry, lỗi chuẩn hoá, SSE, record/replay](STEP_021_provider_transport.md): `Transport`, `with_retry`, `SseParser`, `default_status_error`, cassette; qua Step 021 có kiểu canonical, `ToolNameCodec` của Step 020.
- [Step 095 – Plugin loader v0: nạp plugin đi kèm từ manifest](STEP_095_plugin_loader_v0.md): định dạng manifest, nạp plugin `provider`.

**Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md).

**Quyết định cần có:** ADR-005 (Accepted); ADR-007; ADR-023 (trường `adapter`, một `api_key` mỗi provider); `adapter_options` theo contracts v1 (`[ĐỀ XUẤT]`).

**Công cụ / môi trường:** key Anthropic để ghi cassette và chạy test `live` thủ công; test mặc định không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/plugins/provider/anthropic/` | Adapter, `build_messages_body`, đặt breakpoint, stream, phân loại lỗi |
| Fixture | `python/tests/fixtures/providers/anthropic/` | Cassette (thật và `synthetic`) |
| Test | `python/tests/unit/providers/test_anthropic.py` | Chuyển đổi, breakpoint, usage, replay, ổn định cache |
| Test | `python/tests/integration/providers/test_anthropic_live.py` | Ghi cassette, kiểm cache hit thật, đánh dấu `live` |

## 7. Acceptance Criteria

- [ ] AC1. Replay: `text` → `TextBlock`, `end_turn`; `tool_use_1` → `ToolCallBlock` tên đã giải mã, `input` là dict; `tool_use_parallel_2` → 2 block đúng thứ tự; `tool_input_truncated` → `ToolCallBlock` có `parse_error`, `stop_reason = max_tokens`; `max_tokens` → `max_tokens`; `rate_limit_429` → `rate_limit` có `retry_after`; `overloaded_529` → `overloaded`, retryable; `auth_401` → `auth`, không retry.
- [ ] AC2. Response có `input_tokens=50`, `cache_read_input_tokens=1000`, `cache_creation_input_tokens=200`, `output_tokens=30` → `Usage(input=1250, output=30, cache_read=1000, cache_write=200)`.
- [ ] AC3. `build_messages_body`: không có message `system` trong `messages`; hai message `tool` liên tiếp thành đúng một message `user` có 2 block `tool_result`; `is_error=True` được giữ; chuỗi role sau chuyển đổi luân phiên `user`/`assistant`.
- [ ] AC4. `cache_control` nằm đúng ở tool cuối và ở block cuối của L1, L2, L3 theo `tier_ends`; tổng số ≤ `MAX_CACHE_BREAKPOINTS`; với `prompt_cache: none` không có `cache_control` nào.
- [ ] AC5. Ổn định cache: hai request liên tiếp (lượt 2 thêm lịch sử ở L5) cho `canonical_json` của `tools`, của `system` và của `messages[0..k]` (k = message chứa breakpoint L3) giống hệt từng byte, và vị trí `cache_control` giống nhau.
- [ ] AC6. Stream: replay `text` và `tool_use_1` cho `collect_stream` bằng non-stream; event `error` overloaded giữa stream → `ProviderError(overloaded)`; event lạ được thêm vào cassette không làm hỏng kết quả.
- [ ] AC7. Test `live` (thủ công): hai lời gọi liên tiếp với L0–L3 trên ngưỡng cache tối thiểu của model → lời gọi thứ hai có `cache_read > 0`; kết quả ghi vào mục 9.
- [ ] AC8. Không file nào dưới `python/tests/fixtures/providers/anthropic/` chứa `x-api-key` hay chuỗi khớp mẫu key.
- [ ] AC9. `python -m pytest python/tests/unit/providers/test_anthropic.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** `build_messages_body` (bảng chuyển đổi, gộp tool result, luân phiên role, ảnh); đặt breakpoint theo `tier_ends` (đủ tầng, thiếu tầng, vượt trần); usage; `stop_reason`; phân loại lỗi.
- **Replay:** cassette ở Task 11, non-stream và stream, với fixture chặn mạng.
- **Live (thủ công, `@pytest.mark.live`):** ghi cassette; kiểm cache hit thật (AC7).
- **Lệnh:** `python -m pytest python/tests/unit/providers/test_anthropic.py -q`; `ruff check .`; `ruff format --check .`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn B, khối P2 |
| 2026-11-30 | NOT_STARTED | Theo ADR-037: plugin đi kèm ở `python/plugins/`, thêm phụ thuộc Step 095 |
