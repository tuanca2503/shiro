# Model Provider System

> Draft 0.1 · 2026-11-28 · Liên quan: ADR-005, ADR-007, ADR-008, ADR-023

## 1. Purpose

Cho phép dùng nhiều provider và model, đổi model theo vai trò hoặc nhiệm vụ mà không phải sửa phần còn lại của hệ thống.

**Yêu cầu đa provider:** `[THỐNG NHẤT]`. **Cách hiện thực:** `[ĐỀ XUẤT]`.

## 2. Scope

- **Trong:** interface adapter, định dạng message trung lập, các adapter cụ thể, Model Registry, phân giải model, retry, caching, usage và chi phí.
- **Ngoài:** prompt nghiệp vụ, chọn workflow.

## 3. Responsibilities

1. Chuyển đổi qua lại giữa định dạng canonical và API của từng hãng (message, tool schema, tool call, usage).
2. Công bố năng lực của từng model: tool calling, gọi song song, strict schema, cache, context window.
3. Chuẩn hoá lỗi và retry có kiểm soát.
4. Báo usage cho Budget Manager.
5. Quản lý Model Registry và phân giải selector thành model cụ thể.

## 4. Architecture

### 4.1 Adapter `[ĐỀ XUẤT · ADR-007]`

| Adapter | Phủ | Ghi chú |
|---|---|---|
| `openai_compatible` | OpenAI, vLLM, các endpoint tương thích | Chọn Chat Completions hoặc Responses theo cấu hình endpoint |
| `anthropic` | Claude | Hỗ trợ cache breakpoint; có thể ánh xạ khám phá tool sang cơ chế tool search/defer loading |
| `gemini` | Gemini | |

Mỗi adapter là một plugin `provider` riêng (ADR-037). Trường `adapter` của provider là tên plugin, không phải danh sách cố định; vendor khác là một plugin mới, không sửa lõi `[THỐNG NHẤT · ADR-039]`.

Không dùng thư viện gộp nhiều provider. Lý do:
- Giảm bề mặt tấn công supply chain (xem sự cố LiteLLM 3/2026 trong `research/reference-systems.md`).
- Kiểm soát chi tiết caching và định dạng tool.

### 4.2 Định dạng canonical `[ĐỀ XUẤT]`

- **Message:** `role` (`system` / `user` / `assistant` / `tool`) và danh sách block `text`, `tool_call{id, name, arguments}`, `tool_result{call_id, content, is_error}`, `image`.
- **Tool definition:** `name`, `description`, `input_schema` (JSON Schema).
- **Response:** danh sách block, `stop_reason`, `usage{input, output, cache_read, cache_write}`.
- **Quy ước usage:** `input` là tổng token input, **đã gồm** `cache_read` và `cache_write`. Adapter chuẩn hoá về quy ước này. Ví dụ với Anthropic: `input` = `input_tokens` + `cache_read_input_tokens` + `cache_creation_input_tokens`, vì `input_tokens` của Anthropic không gồm phần cache.

### 4.3 Chế độ gọi tool `[ĐỀ XUẤT]`

| Chế độ | Khi nào dùng | Cách hoạt động |
|---|---|---|
| `native` | Model hoặc endpoint gọi tool ổn định | Dùng tool API của provider |
| `text` | Model gọi tool yếu (một số model tự host) | Mô tả tool trong prompt; model trả về khối JSON theo quy ước; adapter tự phân tích |

### 4.4 Model Registry `[ĐỀ XUẤT · ADR-008]`

Nguồn của registry là danh sách provider do người dùng cấu hình `[THỐNG NHẤT · ADR-023]`: mỗi provider gồm `base_url`, `model`, `api_key`; model local (ví dụ qua vLLM) chỉ là một provider trong danh sách. Người dùng chọn provider, và qua đó kiểm soát việc gửi code ra ngoài.

Mỗi provider có một hồ sơ cấu hình (schema trong `contracts.md` §7), gồm thêm: tier, vai trò phù hợp, context window, giá, năng lực, chỉ số từ eval nội bộ. Không có `data_policy` (ADR-023).

Agent **không** tự đánh giá các model khác bằng hiểu biết nội tại của nó, vì hiểu biết đó bị giới hạn bởi thời điểm huấn luyện. Việc chọn model dựa trên dữ liệu trong registry.

### 4.5 Phân giải model

- Model cho PM do người dùng chọn. `[THỐNG NHẤT]`
- Các vai trò khác theo thứ tự ưu tiên: người dùng trong phiên → thiết lập theo dự án của người dùng (trong `~/.shiro/`, ADR-025) → team manifest → registry gợi ý theo tier và vai trò. `[ĐỀ XUẤT · OQ-16]`

### 4.6 Prompt caching `[ĐỀ XUẤT · ADR-005]`

- Thứ tự prefix cố định theo các tầng của `context-and-memory.md` §4.1: tool definitions (L0) → prompt vai trò (L1) → project instructions và danh mục (L2) → job brief (L3) → working state (L4) → lịch sử (L5).
- Danh sách tool không đổi trong suốt phiên, vì với Anthropic, sửa tool definition làm mất toàn bộ cache.
- Serialize schema một cách tất định (thứ tự khoá cố định).
- Theo dõi tỷ lệ cache hit như một chỉ số chất lượng.

## 5. Interfaces

**`ProviderAdapter`:**

| Thao tác | Mô tả |
|---|---|
| `capabilities(model)` | Trả về năng lực của model |
| `complete(request)` / `stream(request)` | Gọi model |
| `estimate_tokens(request)` | Ước lượng số token |
| `normalize_error(exc)` | Phân loại lỗi: `rate_limit`, `overloaded`, `context_overflow`, `auth`, `invalid_request`, `server`, `network` |

**`ModelRegistry`:** `get(id)`, `resolve(selector, role)`, `list(filter)`, `active()` (provider và model đang dùng, để hiển thị cho người dùng — ADR-023).

## 6. Dependencies

SDK chính thức của từng hãng hoặc HTTP client (ghim version). Secrets lấy từ biến môi trường hoặc `~/.shiro/secrets.json` (ADR-032).

## 7. Data Flow

`AgentSpec.model` → `resolve` → hồ sơ model → adapter → API → response + usage → Budget Manager + event `model_called` (không chứa key).

## 8. Failure Handling

| Lỗi | Xử lý |
|---|---|
| `rate_limit`, `overloaded`, `server`, `network` | Backoff có jitter, tối đa N lần; tôn trọng `retry-after` |
| `context_overflow` | Yêu cầu Context Manager nén, thử lại một lần |
| `auth`, `invalid_request` | Không retry; báo lỗi rõ ràng |
| Hết số lần retry | Chuyển sang model dự phòng cùng tier nếu có cấu hình |
| Phản hồi bị cắt vì `max_tokens` | Báo Core để yêu cầu model tiếp tục |

## 9. Security Considerations

- API key không bao giờ xuất hiện trong context, event log hay artifact.
- Người dùng chọn provider và qua đó quyết định code được gửi tới đâu (ADR-023). Shiro không tự lọc theo chính sách dữ liệu, nhưng luôn hiển thị provider và model đang dùng: trong `status()`, trong event `model_called` và khi bắt đầu session.
- Mỗi provider một `api_key` dạng tham chiếu `env:NAME` hoặc `secret:NAME` (khoá trong `~/.shiro/secrets.json`); giá trị literal trong cấu hình bị từ chối (ADR-023, ADR-032). Mỗi provider có trường `adapter` là tên một plugin `provider` đang bật (mặc định `openai_compatible`) `[THỐNG NHẤT · ADR-039]`. Plugin nhiều key để sau (ADR-039); trước mắt muốn dùng nhiều key thì khai nhiều mục provider, mỗi mục một key.

## 10. Implementation Considerations

- Kiểm thử adapter bằng fixture record/replay.
- Parser tool call của vLLM phụ thuộc vào chat template của từng model, vì vậy cần có chế độ `text` làm dự phòng.
- Cập nhật chỉ số trong registry sau mỗi đợt eval.
- Adapter ánh xạ lỗi của provider sang bộ mã chuẩn: `context_window_exceeded`, `empty_response`, `timeout`, `rate_limited`, `auth_failed`, `aborted`, `provider_error`. Stream không nhận chunk nào quá `stream_idle_s` (mặc định 300 giây `[ĐỀ XUẤT]`) thì bị huỷ với mã `timeout` `[THỐNG NHẤT · ADR-034]`.
- Lỗi lời gọi model có `delivery`: `not_sent` (request chưa được gửi), `ambiguous` (đã gửi nhưng mất kết nối trước khi có phản hồi), `sent` (đã nhận phản hồi lỗi), để quyết định retry và ghi chi phí `[THỐNG NHẤT · ADR-038]`.

## 11. Open Questions

OQ-12, OQ-16. (OQ-01 đã đóng bằng ADR-023.)