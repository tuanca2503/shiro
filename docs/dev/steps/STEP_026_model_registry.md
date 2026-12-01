# Step 026 – Model Registry v0 (P2-06)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-06; ADR-008; ADR-023; ADR-025; OQ-16; [contracts](../../design/contracts.md) §7; [model-provider](../../architecture/model-provider.md) §4.4, §4.5, §9; ADR-036; ADR-039
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

`ModelRegistry` dựng từ danh sách provider do người dùng cấu hình (ADR-023): mỗi provider được validate thành `ProviderProfile` đầy đủ, selector được phân giải theo id hoặc tier/role, provider dự phòng cùng tier chỉ lấy trong các provider người dùng đã cho phép, adapter được tạo theo trường `adapter` với key đọc qua SecretStore, chi phí được tính từ giá. `active()` cho biết provider và model đang dùng để Runtime hiển thị cho người dùng.

## 2. Description

**Theo ADR-036:** Step 008 ở giai đoạn D; catalog model v0 lấy từ tài liệu của provider, hiệu chỉnh bằng số đo của Step 008 sau.

ADR-023 (đóng OQ-01): agent chạy cục bộ; cấu hình là danh sách provider (`base_url`, `model`, `api_key`); model local chỉ là một provider; người dùng chọn provider và qua đó kiểm soát việc gửi code ra ngoài. Không có `data_policy`, registry không lọc theo chính sách dữ liệu. Provider và model đang dùng phải hiện trong `status()`, trong event `model_called` và khi bắt đầu session ([model-provider](../../architecture/model-provider.md) §9). Phần cập nhật 2026-11-28 của ADR-023 chốt hai điểm: mỗi provider đúng một `api_key` dạng tham chiếu `env:NAME` hoặc `secret:NAME`, giá trị literal bị từ chối ở mọi lớp cấu hình ([ISSUES I-19](../ISSUES.md#i-19)); mỗi provider có trường `adapter`, vắng thì là `openai_compatible` ([ISSUES I-20](../ISSUES.md#i-20)). ADR-008: chọn model dựa trên dữ liệu trong registry, không dựa trên hiểu biết của model.

Nguồn dữ liệu (cấu hình của Step 018):
- `providers`: danh sách provider của người dùng; tối thiểu `id`, `base_url`, `model`, `api_key`, có thể thêm mọi trường của contracts §7.
- `model_catalog`: hồ sơ mặc định theo tên model (`tier`, `roles`, `context_window`, `max_output`, `pricing`, `capabilities`), dữ liệu đo ở [Step 008](STEP_008_research_provider_tool_calling.md). Người dùng chỉ cần khai bộ ba của ADR-023, phần hồ sơ còn lại lấy từ catalog `[ĐỀ XUẤT]`.
- `session.provider` (provider được chọn) và `session.fallback_providers` (provider người dùng cho phép dùng thay khi lỗi); tên khoá chốt cùng contracts v1 ([ISSUES I-23](../ISSUES.md#i-23)).
- Các khoá trên chỉ nằm trong cấu hình ở phía agent: Shiro không đọc cấu hình từ repo đích (ADR-025), nên repo không đặt được provider hay chọn nơi code bị gửi tới.

Theo quy tắc phân lớp, `python/providers/registry.py` (L2) không import `shiro.runtime.config`; Runtime truyền các mục trên dưới dạng dữ liệu thuần. Adapter là plugin `provider` (ADR-037, ADR-039): registry nhận bảng `provider_plugins` (tên plugin → factory) do loader v0 (Step 095) dựng, không nạp module theo tên. Test thay plugin bằng `ScriptedProvider` (Step 020). Step 023 (Claude) là phụ thuộc vì test `live` của Step này gọi Claude thật qua plugin, là mốc của ADR-039.

**Trong phạm vi:**
- Dựng và validate `ProviderProfile` (gộp catalog, `adapter` mặc định), `get`, `list`, `resolve`, `fallback`, `active`, `switch_active`.
- Factory adapter (đọc key qua SecretStore, tạo transport, bọc chế độ `text` khi có), `cost_usd`.
- Dữ liệu `model_catalog` v0 trong cấu hình mặc định.

**Ngoài phạm vi:**
- Thứ tự ưu tiên đầy đủ khi chọn model theo vai trò (OQ-16) và tập provider được phép cho đa tác nhân: [Step 079](STEP_079_model_routing.md). Ở đây chỉ có: id cụ thể > tier/role.
- Quyết định khi nào dùng provider dự phòng và phát event: [Step 037](STEP_037_agent_core_v0.md), [Step 038](STEP_038_agent_runtime_v0.md). Cập nhật chỉ số eval trong catalog: [Step 086](STEP_086_cost_cache_registry_calibration.md).

## 3. Tasks

1. `python/providers/registry.py`: `ModelRegistry.from_config(providers, catalog, *, selected, fallbacks, secrets, transport_factory, provider_plugins)`. `selected` bắt buộc; thiếu → `RegistryError(no_provider_selected)` nêu khoá `session.provider`.
2. Dựng hồ sơ cho từng provider theo thứ tự khai báo:
   - Lấy mục catalog có `model` trùng khớp chính xác; trường khai ở provider thắng trường của catalog. Không có mục catalog và thiếu trường bắt buộc → `RegistryError(invalid_profile)` liệt kê các trường thiếu.
   - `adapter` vắng → `openai_compatible` (ADR-023). Nếu khi đó host của `base_url` là `api.anthropic.com` hoặc `generativelanguage.googleapis.com`, ghi cảnh báo gợi ý khai báo `adapter: anthropic` hoặc `gemini` để dùng được cache và tính năng riêng `[ĐỀ XUẤT]`; không tự đổi giá trị.
   - Dựng `ProviderProfile` (Step 016) và validate bằng `provider_profile.json` của contracts (mục cấu hình đã qua `provider_config.json` ở Step 018).
3. Kiểm ngữ nghĩa; lỗi → `RegistryError(invalid_profile, provider_id, field)`: `id` duy nhất, khớp `^[a-z0-9][a-z0-9_.-]{0,63}$`; `base_url` có scheme `http`/`https`, không có thông tin đăng nhập; `api_key` bắt buộc và là tham chiếu `env:NAME` hoặc `secret:NAME` (thiếu → `invalid_profile`; literal → `secret_literal`, kiểm lại dù Step 018 đã chặn); `context_window > 0`; `0 < max_output ≤ context_window`; mọi giá ≥ 0; `tier` ∈ {`large`, `medium`, `small`}; `roles` không rỗng; giá trị `capabilities` thuộc enum của contracts; `pinned_extra` là danh sách tên dạng `group.tool` (Tool Registry kiểm tool có tồn tại, Step 048); `tool_calling: text` mà không nạp được `shiro.providers.text_tools` (Step 025) → `capability_unsupported`.
4. `selected` và mọi id trong `fallbacks` phải có trong `providers`; sai → `RegistryError(unknown_provider)`. `session_providers()` = `[selected] + fallbacks` theo thứ tự, bỏ trùng.
5. `get(id)` → hồ sơ (mọi provider đã cấu hình); id lạ → `unknown_provider`. `list(*, tier=None, role=None, adapter=None)` → hồ sơ theo thứ tự khai báo.
6. `resolve(selector, role=None)` chỉ chọn trong `session_providers()`:
   - `selector.id` có giá trị → provider đó; có trong danh sách cấu hình nhưng ngoài `session_providers()` → `RegistryError(provider_not_allowed)`.
   - Ngược lại lọc theo `selector.tier` và `selector.role or role`, giữ thứ tự của `session_providers()`, trả phần tử đầu; rỗng → `RegistryError(no_model_available)` nêu selector.
   - Selector rỗng → provider đang `active()`.
7. `fallback(id) -> ProviderProfile | None`: phần tử đầu của `fallbacks` có cùng `tier` với `id` và khác `id`. Không bao giờ trả provider ngoài `fallbacks`, nên code không bị gửi tới provider người dùng chưa cho phép.
8. `active() -> ActiveProvider` (`id`, `adapter`, `model`, `base_url` không có thông tin đăng nhập, `tier`, `local`: host là loopback) cho `status()`, `session_started` và `model_called`; không có `api_key`. `switch_active(id, *, reason)` chỉ nhận id trong `session_providers()`; trả `ActiveProvider` mới để Runtime phát event và báo client.
9. `adapter_for(id) -> ProviderAdapter`, cache theo id:
   - `secrets.get(profile.api_key)` (Step 017; giá trị được đăng ký với Redactor ngay khi đọc). Biến thiếu → `RegistryError(secret_missing)` chỉ nêu tên biến.
   - Tạo transport bằng `transport_factory(profile)` (Runtime truyền vào cùng `RetryPolicy`, `Timeouts` từ mục `transport` của cấu hình).
   - Chọn factory trong `provider_plugins` theo `profile.adapter`. Tên không có trong bảng (không có plugin đó, hoặc plugin đang tắt) → `RegistryError(adapter_unavailable)` nêu tên plugin và gợi ý bật nó trong `plugins.enabled` (ADR-039).
   - `tool_calling: text` → bọc bằng `wrap_text_mode` của Step 025.
10. `cost_usd(id, usage) -> float` = `((input − cache_read − cache_write) × input_per_mtok + cache_read × cache_read_per_mtok + cache_write × cache_write_per_mtok + output × output_per_mtok) / 1_000_000`; `cache_write_per_mtok` vắng → bằng `input_per_mtok` `[ĐỀ XUẤT]`. Provider local có giá 0 thì chi phí 0; ngân sách token và thời gian vẫn áp dụng (Step 027).
11. Thêm `model_catalog` v0 vào `python/runtime/defaults/config.json` (file của Step 018) từ bảng của Step 008; mỗi mục có `source` ghi nguồn số liệu ("đo ngày …" hoặc "tài liệu provider ngày …") `[ĐỀ XUẤT]`. Cập nhật schema của Step 018 cho `model_catalog` nếu cần.
12. Viết test theo mục 8.
13. Theo ADR-039: Runtime (Step 038) truyền `provider_plugins` lấy từ `load_bundled` của Step 095. Thêm test `live` (`@pytest.mark.live`, chạy tay, cần key Claude dạng `env:` hoặc `secret:`): dựng registry từ cấu hình có một provider `adapter: anthropic`, tạo adapter qua plugin `anthropic` (Step 023) và gửi một request ngắn tới Claude thật. Test này là mốc phải đạt trước khi làm Agent Core (Step 037).

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True, slots=True)
class Selector:
    id: str | None = None
    tier: str | None = None
    role: str | None = None

@dataclass(frozen=True, slots=True)
class ActiveProvider:
    id: str; adapter: str; model: str; base_url: str; tier: str; local: bool

class ModelRegistry:
    @classmethod
    def from_config(cls, providers: Sequence[Mapping[str, Any]], catalog: Sequence[Mapping[str, Any]], *,
                    selected: str, fallbacks: Sequence[str], secrets: SecretStore,
                    transport_factory: Callable[[ProviderProfile], Transport],
                    provider_plugins: Mapping[str, AdapterFactory]) -> ModelRegistry: ...
    def get(self, id: str) -> ProviderProfile: ...
    def list(self, *, tier: str | None = None, role: str | None = None,
             adapter: str | None = None) -> list[ProviderProfile]: ...
    def session_providers(self) -> list[ProviderProfile]: ...
    def resolve(self, selector: Selector, role: str | None = None) -> ProviderProfile: ...
    def fallback(self, id: str) -> ProviderProfile | None: ...
    def active(self) -> ActiveProvider: ...
    def switch_active(self, id: str, *, reason: str) -> ActiveProvider: ...
    def adapter_for(self, id: str) -> ProviderAdapter: ...
    def cost_usd(self, id: str, usage: Usage) -> float: ...
```

**Hành vi:**
- Mỗi session có một registry. Hồ sơ bất biến sau khi dựng; chỉ `active` đổi qua `switch_active`.
- Tất định: cùng cấu hình cho cùng hồ sơ, cùng kết quả `resolve` và `fallback`.

**Xử lý lỗi:**
- `RegistryError(code, provider_id, field, message)` với `code` ∈ {`no_provider_selected`, `unknown_provider`, `invalid_profile`, `secret_literal`, `secret_missing`, `capability_unsupported`, `provider_not_allowed`, `no_model_available`, `adapter_unavailable`}. Lỗi dựng hồ sơ được gom và báo một lần, không dừng ở lỗi đầu.

**Bảo mật:**
- Không có giá trị key trong hồ sơ, trong `ActiveProvider`, trong thông báo lỗi hay log. Chỉ `adapter_for` cầm `SecretValue`, và chỉ chuyển cho adapter.
- `resolve`, `fallback`, `switch_active` không bao giờ ra ngoài `session_providers()` (ADR-023).

**Giới hạn và hiệu năng:**
- Dựng registry 50 provider dưới 20 ms (không tính lần biên dịch schema đầu). `resolve` O(số provider).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 018 – Cấu hình nhiều lớp (P2-03)](STEP_018_layered_config.md): mục `providers`, `model_catalog`, `session.provider`, `session.fallback_providers`, `transport`; tham chiếu `api_key` đã kiểm (qua Step 018 có SecretStore, Redactor của Step 017).
- [Step 020 – Định dạng canonical, ProviderAdapter và provider giả](STEP_020_canonical_format_scripted_provider.md): Protocol `ProviderAdapter`, `ScriptedProvider` để test factory.
- [Step 023 – Adapter anthropic (P2-05)](STEP_023_adapter_anthropic.md): plugin Claude cho test `live` (mốc ADR-039).
- [Step 095 – Plugin loader v0: nạp plugin đi kèm từ manifest](STEP_095_plugin_loader_v0.md): bảng `provider_plugins` từ `load_bundled`.

**Phụ thuộc đã cắt (ADR-036):** Step 008: Step 008 ở giai đoạn D; catalog model v0 lấy từ tài liệu của provider, hiệu chỉnh bằng số đo của Step 008 sau.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-023 (đã chốt, gồm `api_key` dạng `env:NAME` hoặc `secret:NAME` và `adapter` mặc định `openai_compatible`); ADR-008; OQ-16 phần v0 (id > tier/role), đầy đủ ở Step 079. Các điểm `[ĐỀ XUẤT]` (catalog, cảnh báo khi thiếu `adapter`, giá ghi cache, `session.fallback_providers`) cần chủ dự án chấp nhận.

**Công cụ / môi trường:** Không có yêu cầu riêng; test không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/providers/registry.py` | `ModelRegistry`, `Selector`, `ActiveProvider`, `RegistryError`, factory adapter, `cost_usd` |
| Dữ liệu | `python/runtime/defaults/config.json` (mục `model_catalog`) | Hồ sơ v0 theo tên model, có nguồn số liệu |
| Test | `python/tests/unit/providers/test_registry.py` | Dựng hồ sơ, validate, resolve, fallback, active, factory, chi phí |
| Fixture | `python/tests/fixtures/providers/registry/` | Bộ cấu hình provider mẫu, hợp lệ và không hợp lệ |

## 7. Acceptance Criteria

- [ ] AC1. Provider chỉ khai `id`, `base_url`, `model`, `api_key: env:X` cùng một mục catalog cho model đó → hồ sơ có đủ trường của catalog; trường khai ở provider (ví dụ `tier`) thắng catalog. Model không có trong catalog và thiếu `context_window` → `invalid_profile` liệt kê `context_window`.
- [ ] AC2. Bảng ít nhất 10 provider sai, mỗi cái bị từ chối với đúng `code` và `field`: `context_window: 0`, `max_output > context_window`, giá âm, `tool_calling: magic`, id trùng, id có ký tự hoa, `api_key` literal (`secret_literal`), `base_url` có `user:pass@`, `base_url` scheme `ftp`, `roles: []`.
- [ ] AC3. `adapter` vắng → `openai_compatible` với mọi `base_url`; với `https://api.anthropic.com` và `https://generativelanguage.googleapis.com/v1beta` có thêm đúng một cảnh báo gợi ý khai báo `adapter`; với `http://localhost:8000/v1` không có cảnh báo.
- [ ] AC4. `resolve(Selector(id="b"))` trả `b` khi `b` nằm trong `session_providers()`; `b` đã cấu hình nhưng không được chọn và không có trong `fallbacks` → `provider_not_allowed`; `Selector(tier="medium", role="coding")` trả phần tử đầu thoả điều kiện theo thứ tự của `session_providers()`; không có → `no_model_available`.
- [ ] AC5. `fallback`: trả provider cùng tier trong `fallbacks`; không có → `None`. Thử 200 cấu hình sinh ngẫu nhiên (seed cố định): kết quả của `fallback` và `resolve` luôn thuộc `session_providers()`.
- [ ] AC6. `active()` trả provider được chọn; sau `switch_active("fb", reason="rate_limit")` trả `fb`; `switch_active` với id ngoài `session_providers()` → `provider_not_allowed`. `ActiveProvider` không có trường nào chứa giá trị key, `base_url` không có thông tin đăng nhập.
- [ ] AC7. `adapter_for` với `provider_plugins` giả: chọn đúng constructor theo `adapter`; sau lời gọi, Redactor che giá trị của biến `X`; biến thiếu → `secret_missing`, thông báo có `X`, không có giá trị; gọi hai lần cùng id trả cùng instance; hồ sơ `tool_calling: text` nhận adapter đã bọc khi có module của Step 025.
- [ ] AC8. `cost_usd` với `Usage(input=1_000_000, cache_read=400_000, cache_write=100_000, output=10_000)` và giá cho trước bằng đúng giá trị tính tay ghi trong test; vắng `cache_write_per_mtok` thì dùng giá input.
- [ ] AC9. Mọi mục `model_catalog` trong cấu hình mặc định validate được, có `source`, `context_window > 0`.
- [ ] AC10. `python -m pytest python/tests/unit/providers/test_registry.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/providers` không import `shiro.runtime`).
- [ ] AC11. Test `live` gọi Claude thật qua plugin `anthropic` và registry, nhận response có usage; log không chứa key. `adapter: not_installed` → `RegistryError(adapter_unavailable)` nêu tên; tắt plugin `provider:anthropic` bằng `plugins.disabled` → cùng lỗi, thông báo gợi ý `plugins.enabled` (ADR-039).

## 8. Testing

- **Unit:** gộp catalog; `adapter` mặc định và cảnh báo; bảng validate; `get`, `list`; `resolve` theo id, theo tier/role, ngoài tập cho phép; `fallback`; `active`, `switch_active`; factory với `ScriptedProvider` và constructor giả; `secret_missing`; `cost_usd`; property test có seed cho AC5.
- **Lệnh:** `python -m pytest python/tests/unit/providers/test_registry.py -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** khai hai provider (một cloud, một vLLM local) trong `~/.shiro/config.json`, dựng registry trong REPL, in `active()` và `session_providers()`, đối chiếu với cấu hình.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2; Bỏ phụ thuộc Step 008 |
| 2026-11-30 | NOT_STARTED | Theo ADR-039: `provider_plugins` thay bảng tên module; thêm task 13, AC11 (gọi Claude thật qua plugin); thêm phụ thuộc Step 023, 095 |
