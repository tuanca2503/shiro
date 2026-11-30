# Step 021 – Provider transport: HTTP client, retry, lỗi chuẩn hoá, SSE, record/replay

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** [model-provider](../../architecture/model-provider.md) §8; ADR-007; ADR-019; [ISSUES I-09](../ISSUES.md#i-09); ADR-034; ADR-036; ADR-038
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Ba adapter (Step 022–024) gửi HTTP qua một lớp transport dùng chung: client async có timeout, retry có kiểm soát (backoff mũ + jitter, tôn trọng `retry-after`), lỗi mạng chuẩn hoá về `ProviderError`, parser SSE đúng chuẩn, và cassette record/replay không chứa key. Nhờ đó test của adapter chạy offline, tất định.

## 2. Description

[model-provider](../../architecture/model-provider.md) §8: `rate_limit`, `overloaded`, `server`, `network` được thử lại có jitter, tối đa N lần, tôn trọng `retry-after`; `auth`, `invalid_request` không thử lại; `context_overflow` trả lên để Context Manager nén rồi thử lại một lần; hết retry thì Core chuyển sang provider dự phòng nếu người dùng cho phép (Step 026). ADR-007 chọn adapter tự viết, mỏng, nên phần HTTP dùng chung phải gánh việc khó. Thư viện client theo ADR chọn stack HTTP của [Step 003](STEP_003_http_api_design.md), ưu tiên cùng stack với server ([ISSUES I-09](../ISSUES.md#i-09)); thêm dependency theo ADR-019.

Transport ở `python/providers/` (L2), không đọc cấu hình: Runtime đọc mục `transport` (Step 018) và truyền `RetryPolicy`, `Timeouts` vào. `base_url` lấy từ `ProviderProfile` (ADR-023); provider local qua `http://localhost` cũng đi qua transport này.

**Trong phạm vi:**
- `HttpTransport` (POST JSON, stream SSE), `RetryPolicy`, `Timeouts`, `with_retry`, đọc `retry-after`.
- Ánh xạ lỗi mạng và timeout sang `ProviderError(network)`; ánh xạ mã HTTP mặc định để adapter tinh chỉnh.
- `SseParser` theo chuẩn WHATWG.
- `CassetteTransport` (replay và record), fixture chặn mạng cho test, marker `live`.
- Log của transport không có header hay body chứa key.

**Ngoài phạm vi:**
- Ánh xạ request/response và lỗi riêng của từng provider: [Step 022](STEP_022_adapter_openai_compatible.md), [023](STEP_023_adapter_anthropic.md), [024](STEP_024_adapter_gemini.md).
- Chọn provider dự phòng: [Step 026](STEP_026_model_registry.md), [Step 037](STEP_037_agent_core_v0.md). Giới hạn đồng thời theo provider (OQ-14): [Step 074](STEP_074_parallel_scheduler.md). HTTP server: [Step 040](STEP_040_http_api_v0.md).

## 3. Tasks

1. Đọc ADR chọn stack HTTP (Step 003). Thêm thư viện client và mọi gói kéo theo vào `python/requirements.txt` với `==`, `--hash=sha256:` cho wheel Windows x64 của version Python đã chốt ([ISSUES I-17](../ISSUES.md#i-17)) và một dòng lý do; thêm tên import vào `ALLOWED_THIRD_PARTY` của test phân lớp (Step 016). Mọi class và exception của thư viện chỉ xuất hiện trong `transport.py`; adapter không import thư viện HTTP.
2. `HttpTransport`: một client cho mỗi adapter, giữ connection pool, đóng bằng `aclose()`. Header `User-Agent: shiro/<version>`. TLS dùng `ssl.create_default_context()` (kho chứng chỉ của Windows, nhận được CA nội bộ) thay vì gói `certifi` `[ĐỀ XUẤT]`. Proxy đọc từ `HTTPS_PROXY`/`NO_PROXY` nếu thư viện hỗ trợ.
3. `post_json(url, headers, body)`: serialize body bằng `canonical_json` (Step 016), gửi, trả `HttpResponse` khi mã < 400; mã ≥ 400 → ném `HttpStatusError(status, headers, body)` để adapter phân loại bằng `normalize_error`.
4. `stream_sse(url, headers, body)`: gửi như trên, kiểm mã trước khi đọc body, rồi trả `AsyncIterator[SseEvent]` qua `SseParser`.
5. Timeouts: `connect_s` (mặc định 10), `read_idle_s` (khoảng lặng tối đa giữa hai lần nhận byte, mặc định 120), `total_s` (chỉ cho `post_json`, mặc định 600). Hết hạn → `ProviderError(kind=network, retryable=True)` có thông báo nói rõ loại timeout.
6. Lỗi kết nối, DNS, reset, TLS handshake → `ProviderError(network, retryable=True)`. Lỗi xác minh chứng chỉ TLS → `ProviderError(network, retryable=False)` vì thử lại không giúp gì.
7. `default_status_error(err) -> ProviderError` (adapter gọi rồi tinh chỉnh): 429 → `rate_limit`; 503, 529 → `overloaded`; 500, 502, 504 và 5xx khác → `server`; 401, 403 → `auth`; 400, 404, 413, 422 → `invalid_request`; 408 → `network`. Kèm `retry_after`, `status`, `request_id` (header `request-id` hoặc `x-request-id` nếu có).
8. `parse_retry_after(headers, now) -> float | None`: đọc `retry-after-ms`, `retry-after` dạng giây hoặc HTTP-date; giá trị âm hoặc hỏng → `None`.
9. `with_retry(call, policy, *, sleep, rng, on_retry)`: lần thứ n (n ≥ 1) thất bại với lỗi `retryable` → chờ `max(retry_after hoặc 0, uniform(0, min(max_delay_s, base_delay_s × 2^(n-1))))` (full jitter); `retry_after > max_retry_after_s` → ném ngay, không chờ. Lỗi không `retryable` → ném ngay. Hết `max_attempts` → ném lỗi cuối. `sleep` và `rng` được inject để test tất định; `on_retry(attempt, error, delay)` cho Core phát event và log.
10. Stream: chỉ retry khi lỗi xảy ra **trước** event đầu tiên được trả cho caller. Đã trả ít nhất một event thì lỗi được ném ngay dưới dạng `ProviderError(network)`, không retry (không phát lại được phần đã nhận).
11. `SseParser` theo chuẩn WHATWG: tách dòng theo `\r\n`, `\n`, `\r` (kể cả khi `\r\n` bị cắt giữa hai chunk); bỏ BOM ở đầu stream; dòng bắt đầu bằng `:` là comment (keep-alive); trường `event`, `data` (nhiều dòng `data` nối bằng `\n`), `id` (bỏ nếu chứa NUL), `retry` (bỏ qua ở client); bỏ đúng một dấu cách sau dấu `:`; trường lạ bị bỏ qua; dòng trống phát event nếu bộ đệm `data` không rỗng; hết stream thì bỏ event dở. Decode UTF-8 tăng dần (không vỡ ký tự nhiều byte ở ranh giới chunk).
12. Cassette: file JSON `python/tests/fixtures/providers/<adapter>/<tên>.json` với cấu trúc `{"version": 1, "adapter": "...", "interactions": [{"request": {"method", "url", "headers", "body"}, "response": {"status", "headers", "body" | "body_text" | "sse": [chunk...]}}]}`.
    - **Replay** (mặc định): trả response theo đúng thứ tự; so method, URL (không gồm tham số `key`) và body (canonical JSON) với request thật; khác → `CassetteMismatchError` nêu JSON Pointer khác biệt đầu tiên. Hết interaction → lỗi rõ. Không mở socket.
    - **Record**: chỉ khi env `SHIRO_RECORD_CASSETTES=1` và test có marker `live`. Trước khi ghi: bỏ header `authorization`, `x-api-key`, `x-goog-api-key`, `api-key`, `cookie`, `set-cookie` và mọi header mà Redactor che được; bỏ tham số query `key`; chạy `Redactor.redact` trên toàn bộ văn bản cassette; quét lại, còn giá trị đã đăng ký hoặc mẫu key → huỷ ghi và báo lỗi.
13. Log: mức INFO chỉ ghi method, host, path (không query), mã trạng thái, thời gian, lần thử, request id. Không bao giờ ghi header hay body ở INFO; ở DEBUG, body đã che và cắt còn 4 KiB, header đã lọc như Task 12.
14. Test: `python/tests/conftest.py` có fixture autouse chặn mạng cho mọi test không có marker `live`: `socket.socket.connect` ném lỗi khi địa chỉ đích không phải loopback (`127.0.0.1`, `::1`), để server giả do chính test mở trên loopback vẫn dùng được. Dùng marker `live` của Step 015; nếu Step 015 chưa làm thì đăng ký marker và cơ chế skip ở đây.
15. Viết test theo mục 8.
16. Theo ADR-034, thêm timeout khi stream đứng im: không nhận chunk nào trong `transport.timeouts.stream_idle_s` (mặc định 300 giây `[ĐỀ XUẤT]`) thì huỷ request, đóng kết nối và trả mã `timeout`; đồng hồ chỉ chạy khi đang chờ chunk.
17. Theo ADR-038: `ProviderError` có thêm `delivery`: `not_sent` (lỗi trước khi request được gửi, ví dụ DNS, từ chối kết nối), `ambiguous` (request đã gửi nhưng kết nối mất trước khi có phản hồi), `sent` (đã nhận phản hồi lỗi). `with_retry` nhận callback `on_retry(attempt, error, delay_s)` để Core ghi event (Step 037). Lỗi `ambiguous` vẫn retry theo bảng loại lỗi; log ghi rõ lần gọi đó có thể đã bị tính phí.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True, slots=True)
class RetryPolicy:
    max_attempts: int = 4            # gồm lần gọi đầu
    base_delay_s: float = 1.0
    max_delay_s: float = 30.0
    max_retry_after_s: float = 120.0

@dataclass(frozen=True, slots=True)
class SseEvent:
    event: str                       # mặc định "message"
    data: str
    id: str | None

class Transport(Protocol):
    async def post_json(self, url: str, *, headers: Mapping[str, str], body: Mapping[str, Any]) -> HttpResponse: ...
    def stream_sse(self, url: str, *, headers: Mapping[str, str], body: Mapping[str, Any]) -> AsyncIterator[SseEvent]: ...
    async def aclose(self) -> None: ...

class HttpStatusError(Exception):    # status, headers (khoá chữ thường), body: bytes
    ...

async def with_retry(call: Callable[[], Awaitable[T]], policy: RetryPolicy, *,
                     sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
                     rng: random.Random | None = None,
                     on_retry: Callable[[int, ProviderError, float], None] | None = None) -> T: ...

class SseParser:
    def feed(self, chunk: bytes) -> list[SseEvent]: ...
    def close(self) -> list[SseEvent]: ...

class CassetteTransport:             # hiện thực Transport
    def __init__(self, path: Path, *, mode: Literal["replay", "record"],
                 inner: Transport | None = None, redactor: Redactor | None = None) -> None: ...
```

**Hành vi:**
- Header khoá chữ thường trong `HttpResponse` và `HttpStatusError`. Giá trị key chỉ được đưa vào header ngay lúc gửi (`SecretValue.reveal()`), không lưu trong đối tượng nào khác của transport.
- `with_retry` tất định khi `rng` có seed và `sleep` giả: cùng chuỗi lỗi cho cùng chuỗi thời gian chờ.

**Xử lý lỗi:**
- Adapter không bao giờ thấy exception của thư viện HTTP: chỉ có `HttpStatusError` và `ProviderError`. Thông báo của `ProviderError` đi qua Redactor trước khi ném.

**Bảo mật:**
- Cassette không chứa key (Task 12); test record chỉ chạy thủ công trên máy dev có key thật. CI không có secret nên mọi test cassette chạy ở chế độ replay.
- Không ghi URL có query `key=` vào log hay exception.

**Giới hạn và hiệu năng:**
- `SseParser` xử lý 10 MiB dữ liệu SSE trong dưới 1 giây trên máy dev. Body response non-stream tối đa 32 MiB `[ĐỀ XUẤT]`; vượt → `ProviderError(invalid_request)`.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 003 – Thiết kế HTTP API v0 và chọn stack HTTP](STEP_003_http_api_design.md): ADR chọn stack HTTP (thư viện client async có SSE).
- [Step 017 – Secrets, redaction và logging có cấu trúc](STEP_017_secrets_redaction_logging.md): `Redactor`, `SecretValue`, logging JSON.
- [Step 020 – Định dạng canonical, ProviderAdapter và provider giả](STEP_020_canonical_format_scripted_provider.md): `ProviderError`, `ProviderErrorKind`, `RETRYABLE_KINDS`.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR chọn stack HTTP (Step 003); version Python (I-17) để ghim hash; giá trị mặc định của retry và timeout (cấu hình `transport` của Step 018).

**Công cụ / môi trường:** mạng và key thật chỉ khi ghi cassette hoặc chạy test `live` thủ công trên máy dev; test mặc định không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/providers/transport.py` | `HttpTransport`, `RetryPolicy`, `Timeouts`, `with_retry`, `SseParser`, `CassetteTransport`, `HttpStatusError` |
| Test | `python/tests/unit/providers/test_transport.py`, `test_sse.py` | Retry, timeout, ánh xạ lỗi, SSE, cassette |
| Test | `python/tests/conftest.py` | Fixture chặn mạng; marker `live` nếu Step 015 chưa có |
| Fixture | `python/tests/fixtures/providers/` | Thư mục cassette theo adapter; cassette mẫu cho test transport |
| Cấu hình | `python/requirements.txt` | Thư viện HTTP client và gói kéo theo, ghim hash, có lý do |

## 7. Acceptance Criteria

- [ ] AC1. `SseParser` pass ít nhất 15 vector test: nhiều dòng `data`; `data:` không có dấu cách; trường `data` không có dấu `:`; comment `:keep-alive`; ba kiểu xuống dòng; BOM; `id` chứa NUL; trường `retry`; trường lạ; dòng trống khi chưa có `data`; event dở ở cuối stream bị bỏ; ký tự UTF-8 nhiều byte bị cắt giữa hai chunk. Cấp dữ liệu từng byte một cho cùng danh sách event như cấp một lần.
- [ ] AC2. Với 7 loại lỗi (test tham số hoá): số lần gọi bằng `max_attempts` cho `rate_limit`, `overloaded`, `server`, `network`; bằng 1 cho `auth`, `invalid_request`, `context_overflow`.
- [ ] AC3. Với `rng = random.Random(0)` và `sleep` giả: chuỗi thời gian chờ khớp giá trị mong đợi ghi trong test; mọi giá trị ≤ `max_delay_s`; khi có `retry-after: 3` thì lần chờ đó ≥ 3 giây; `retry-after-ms: 1500` được đọc thành 1,5 giây.
- [ ] AC4. `retry-after` lớn hơn `max_retry_after_s` → lỗi được ném sau đúng 1 lần gọi, `retry_after` của lỗi bằng giá trị header.
- [ ] AC5. Stream lỗi trước event đầu → được retry; lỗi sau khi đã trả 1 event → caller nhận `ProviderError(network)`, tổng số lần gọi là 1.
- [ ] AC6. Ghi cassette qua một `inner` giả có header `Authorization: Bearer <secret>`, `x-api-key: <secret>` và body chứa secret: file kết quả không chứa hai header đó và không có byte nào của secret (đọc file thô). Replay cassette đó trả đúng các response; body request khác → `CassetteMismatchError` có JSON Pointer.
- [ ] AC7. Với fixture chặn mạng, toàn bộ `python/tests/unit/providers` pass; một test `live` bị skip khi chạy mặc định.
- [ ] AC8. Log INFO và DEBUG ghi được trong một request có header chứa secret và URL có `?key=`: không có secret, không có chuỗi `key=`.
- [ ] AC9. `python/requirements.txt` có thư viện client và mọi gói kéo theo với `==`, hash, dòng lý do; `pip install --require-hashes -r python/requirements-dev.txt` thành công trong venv sạch.
- [ ] AC10. `python -m pytest python/tests/unit/providers -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (chỉ `transport.py` import thư viện HTTP).
- [ ] AC11. Stream giả dừng giữa chừng lâu hơn `stream_idle_s` (đặt nhỏ trong test) → request bị huỷ với mã `timeout`, kết nối được đóng; stream chậm nhưng đều không bị huỷ (ADR-034).
- [ ] AC12. Server giả từ chối kết nối → `delivery == "not_sent"`; đọc xong request rồi đóng kết nối không trả lời → `"ambiguous"`; trả 500 → `"sent"`; `on_retry` được gọi đúng một lần cho mỗi lần retry với `attempt`, lỗi và `delay_s` đúng (ADR-038).

## 8. Testing

- **Unit:** SSE (vector của AC1); `parse_retry_after`; `with_retry` theo từng loại lỗi với `sleep` và `rng` giả; timeout và lỗi kết nối bằng server giả do test mở (`asyncio.start_server` trên `127.0.0.1`: trả chậm, đóng kết nối giữa chừng, trả mã 429/529/500); ánh xạ mã HTTP mặc định; cassette replay, record, mismatch, quét secret.
- **Lệnh:** `python -m pytest python/tests/unit/providers/test_transport.py python/tests/unit/providers/test_sse.py -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** trên máy dev, chạy `$env:SHIRO_RECORD_CASSETTES = "1"; python -m pytest python -m live --run-live -k <test>` trong PowerShell để ghi một cassette thật, mở file và xác nhận không có key.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 16 và AC11 (timeout khi stream đứng im) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 17 và AC12 (trường `delivery`, callback `on_retry`) |
