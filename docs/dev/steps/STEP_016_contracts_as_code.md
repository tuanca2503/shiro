# Step 016 – Contracts as code và quy tắc phân lớp package

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** [contracts](../../design/contracts.md) v1 §12; ADR-003; ADR-019; ADR-023 (kiểu provider); [ISSUES I-05](../ISSUES.md#i-05), [I-18](../ISSUES.md#i-18); ADR-036; ADR-039
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Mọi kiểu dữ liệu đi qua ranh giới giữa các thành phần trong contracts v1 có mặt trong `python/contracts/` dưới dạng dataclass bất biến kèm JSON Schema 2020-12, có serialize tất định và hàm validate. Một test AST bắt buộc quy tắc phân lớp import trên toàn bộ `python/`. Từ Step 017 trở đi, mọi Step dùng kiểu dùng chung từ đây thay vì tự định nghĩa.

## 2. Description

**Theo ADR-036:** Step 010 (contracts v1) ở giai đoạn D; Step này dùng contracts.md bản hiện tại và các ADR, Step 010 đối chiếu lại với code sau.

[contracts](../../design/contracts.md) §12 nói chữ ký Python được viết ở Phase 2 nhưng không nói đặt ở đâu. Nếu đặt kiểu trong package sở hữu (JobSpec ở runtime, ToolResult ở tools…) sẽ sinh vòng import. Đề xuất `[ĐỀ XUẤT — ISSUES I-05]`: package trung lập `python/contracts/`, chỉ phụ thuộc stdlib và thư viện JSON Schema, cộng quy tắc phân lớp có test tự động. Ranh giới thành phần không đổi. Đề xuất này phải được chủ dự án chấp nhận, hoặc có ADR mới (số kế tiếp trong decisions.md), trước khi viết code (Task 1).

Thứ tự lớp (lớp N chỉ import lớp nhỏ hơn N):

| Lớp | Package |
|---|---|
| L0 | `shiro.contracts` |
| L1 | `shiro.platforms`, `shiro.security` |
| L2 | `shiro.execution`, `shiro.providers` |
| L3 | `shiro.tools`, `shiro.context`, `shiro.evaluation`, `shiro.planning`, `shiro.skills` |
| L4 | `shiro.core` |
| L5 | `shiro.multi_agent` |
| L6 | `shiro.runtime` |
| L7 | `shiro.interfaces` |

Hai package cùng lớp không import lẫn nhau; dữ liệu đi qua kiểu trong contracts hoặc được lớp trên truyền vào. Riêng ràng buộc "Agent Core không phụ thuộc Planning Engine" ([agent-core](../../architecture/agent-core.md) §6) không suy ra được từ thứ tự lớp (core L4 nằm trên planning L3), nên cần luật cấm bổ sung `shiro.core` → `shiro.planning` `[ĐỀ XUẤT · I-05]`. Ràng buộc "Runtime không gọi model trực tiếp" ([overview](../../architecture/overview.md) §4.2) không kiểm được bằng import (runtime ở L6 được import providers ở L2 để dựng registry và tính giá), nên được kiểm bằng review ở Step 038.

**Trong phạm vi:**
- `python/contracts/`: id và bộ sinh id, enum, dataclass, kiểu cấu hình provider `ProviderProfile` (ADR-023), Protocol xuyên lớp, tập loại event, serialize tất định, JSON Schema và validate.
- Chọn thư viện validate (ISSUES I-18), thêm vào `python/requirements.txt` theo ADR-019.
- `python/tests/unit/test_layering.py` cho mọi file trong `python/`.
- Cập nhật overview §10 và danh sách `packages` trong `python/pyproject.toml` (ADR-030).

**Ngoài phạm vi:**
- Interface riêng của từng thành phần (ProviderAdapter, ToolRegistry, PermissionGate…): Step sở hữu thành phần đó.
- Hiện thực EventStore và ArtifactStore: [Step 019](STEP_019_session_store.md). Redactor và đọc secret từ tham chiếu `env:NAME` hoặc `secret:NAME`: [Step 017](STEP_017_secrets_redaction_logging.md).
- Kiểm ngữ nghĩa của provider (giá trị hợp lệ, dự phòng, provider đang dùng): [Step 026](STEP_026_model_registry.md).

## 3. Tasks

1. Trình chủ dự án đề xuất I-05 (package `python/contracts/` và bảng lớp ở mục 2, kèm luật cấm `core` → `planning`). Ghi kết quả vào I-05; nếu chủ dự án yêu cầu ADR thì viết ADR mới (số kế tiếp trong decisions.md) trước khi code.
2. Đọc contracts v1 (Step 010). Lập bảng ánh xạ "mục contracts → dataclass → file schema" trong docstring của `python/contracts/__init__.py`.
3. `python/contracts/ids.py`: kiểu `SessionId`, `JobId`, `ArtifactId` (`typing.NewType` trên `str`); regex hợp lệ theo contracts v1 (ví dụ `job_\d{4,}`, `art_\d{4,}`); `is_valid_*()`; `DefaultIdGenerator` sinh session id duy nhất trong workspace và id job/artifact tăng dần trong session; `seed(job_max, artifact_max)` để Runtime tiếp tục bộ đếm khi resume (Step 039).
4. `python/contracts/types.py`, enum kiểu `StrEnum`: `Effects` (read, write, exec, network, destructive); `JobStatus` (9 trạng thái của lifecycle §2); `VerdictResult` (pass, needs_attention, fail, unverified, inconclusive); `ErrorCode` (9 mã của contracts §3); `StopReason` (turn_limit, budget_exhausted, no_progress, needs_human, malformed_output, provider_error, context_exhausted, system_error — agent-core §4.3); `Decision` (allow, ask, deny); `AutonomyMode` (plan, ask, auto).
5. Trong cùng file, dataclass `@dataclass(frozen=True, slots=True, kw_only=True)`: `ArtifactRef`, `ToolError`, `ToolResult`, `Usage`, `Budget`, `AgentSpec`, `JobSpec`, `JobResult`, `Event`, `PermissionRequest`, `PermissionDecision`. Trường theo contracts v1; danh sách dùng `tuple`. Nếu contracts v1 còn hai cách đặt tên usage (`input_tokens…` ở §6 và `input…` ở [model-provider](../../architecture/model-provider.md) §4.2) thì chỉ có một dataclass `Usage` (quy ước: `input` đã gồm `cache_read` và `cache_write`); khác biệt tên xử lý trong serialize và chốt ở Step 010 ([ISSUES I-23](../ISSUES.md#i-23)).
6. Kiểu cho cấu hình provider theo ADR-023 (cả phần cập nhật 2026-11-28 chốt [ISSUES I-19](../ISSUES.md#i-19), [I-20](../ISSUES.md#i-20)) và [contracts](../../design/contracts.md) §7: `ProviderProfile` gồm `id`, `base_url`, `model`, `api_key` (đúng một key cho mỗi provider, dạng tham chiếu `env:NAME` hoặc `secret:NAME`, không bao giờ là giá trị), `adapter` (tên plugin `provider`, mặc định `openai_compatible`; không có `enum`, ADR-039), `tier`, `roles`, `context_window`, `max_output`, `pricing`, `capabilities`, `pinned_extra` (tên tool nạp thêm trực tiếp cho provider này, theo dõi của ADR-005), `eval`. Kiểu con: `Pricing` (`input_per_mtok`, `output_per_mtok`, `cache_read_per_mtok`, thêm `cache_write_per_mtok` tuỳ chọn `[ĐỀ XUẤT]`) và `ModelCapabilities` (`tool_calling`, `parallel_tool_calls`, `strict_schema`, `prompt_cache`). Thiết lập riêng của từng adapter (loại API của `openai_compatible`, header bổ sung không chứa secret) đặt trong trường mở rộng `adapter_options` `[ĐỀ XUẤT]`, chốt ở contracts v1. Không có `data_policy` (ADR-023). Kiểu nằm ở L0 vì providers (L2), context (L3) và runtime (L6) cùng dùng.
7. Hằng `EVENT_TYPES: frozenset[str]` và `EVENT_SCHEMA_VERSION: int` theo contracts v1 §9 (Step 019 dùng để từ chối loại event lạ); `SHIRO_API_VERSION` theo header của contracts.
8. `python/contracts/protocols.py` (`typing.Protocol`): `Clock`, `IdGenerator`, `EventSink`, `ArtifactStore` (đúng các thao tác Step 019 hiện thực), `RuntimeHandle` (`emit`, `request_approval`, `spawn_child`, `budget_remaining` — agent-runtime §5), `ApprovalRequester`. Hiện thực `SystemClock` trong `python/contracts/clock.py`.
9. `python/contracts/serialization.py`: `canonical_json(obj) -> str` = `json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)`; `canonical_bytes(obj) -> bytes` (UTF-8); `to_jsonable(value)` (dataclass → dict, enum → value, tuple → list, `datetime` → ISO-8601 có múi giờ); `from_jsonable(cls, data)` validate theo schema trước rồi mới dựng dataclass.
10. `python/contracts/schemas/*.json`: một file JSON Schema 2020-12 cho mỗi mục contracts v1 §1–§11 (manifest tool group, meta-tool, ToolResult, AgentSpec, team manifest, JobSpec, JobResult, provider trong Model Registry, workflow, event envelope, skill frontmatter, permission request, permission decision). Mỗi file có `"$schema": "https://json-schema.org/draft/2020-12/schema"` và `$id` dạng URN (`urn:shiro:schema:<tên>`) `[ĐỀ XUẤT]`; `additionalProperties: false`, trừ các trường mở rộng (`payload`, `data`, `metadata`, `adapter_options`). Provider có hai biến thể: `provider_config.json` (dạng người dùng khai trong cấu hình: bắt buộc `id`, `base_url`, `model`, `api_key`; `adapter` có `default: "openai_compatible"`; các trường hồ sơ khác tuỳ chọn vì Step 026 lấy từ catalog) và `provider_profile.json` (hồ sơ đã đầy đủ, mọi trường bắt buộc trừ `pinned_extra`, `adapter_options`, `eval`). Cả hai ép `api_key` khớp `^(env|secret):[A-Za-z_][A-Za-z0-9_]*$` (ADR-023, ADR-032), nên giá trị literal bị từ chối ngay ở bước validate.
11. Hàm `validate(schema_name, data)` và `load_schema(name)` dùng thư viện đã chọn. Registry `$ref` chỉ gồm schema cục bộ; `$ref` trỏ ra mạng → lỗi, không tải. Cache validator đã biên dịch.
12. Chọn thư viện: khuyến nghị `jsonschema` (hỗ trợ 2020-12; kéo theo `attrs`, `referencing`, `rpds-py`, `jsonschema-specifications`). Kiểm lại lúc làm khả năng 2020-12 của phương án khác (ví dụ `fastjsonschema`). Thêm gói và mọi gói kéo theo vào `python/requirements.txt` với `==`, `--hash=sha256:` cho wheel Windows x64 của version Python đã chốt ở [ISSUES I-17](../ISSUES.md#i-17) (`rpds-py` là wheel biên dịch theo version Python), cùng một dòng lý do.
13. `python/contracts/testing.py` `[ĐỀ XUẤT]`: `ManualClock`, `SequentialIdGenerator`, `RecordingEventSink` (chỉ stdlib) để test của các lớp dưới không cần Runtime.
14. `python/tests/unit/test_layering.py`: hàm `check_tree(root: Path) -> list[Violation]` phân tích AST mọi `.py` dưới `python/` theo các luật ở mục 4, kèm meta-test trên cây package giả trong `tmp_path`.
15. Thêm `shiro.contracts` vào `packages` của `python/pyproject.toml` (ADR-030); cập nhật overview §10 (thêm `contracts/` và bảng lớp) trong cùng thay đổi.
16. Viết test theo mục 8.

## 4. Technical Requirements

**Interface** (tên trường theo contracts v1):

```python
class Clock(Protocol):
    def now(self) -> datetime: ...        # có tzinfo
    def monotonic(self) -> float: ...

class EventSink(Protocol):
    def emit(self, type: str, payload: Mapping[str, Any], *, job: str | None = None) -> Event: ...

@dataclass(frozen=True, slots=True, kw_only=True)
class Event:
    seq: int
    ts: datetime
    session: str
    job: str | None
    type: str
    schema: int
    payload: Mapping[str, Any]

@dataclass(frozen=True, slots=True, kw_only=True)
class ProviderProfile:                    # contracts §7, ADR-023
    id: str
    base_url: str
    model: str
    api_key: str                          # đúng một key, tham chiếu "env:NAME" hoặc "secret:NAME", không bao giờ là giá trị
    adapter: str                          # tên plugin provider, mặc định openai_compatible (ADR-039)
    tier: str
    roles: tuple[str, ...]
    context_window: int
    max_output: int
    pricing: Pricing
    capabilities: ModelCapabilities
    pinned_extra: tuple[str, ...] = ()
    adapter_options: Mapping[str, Any] = field(default_factory=dict)
    eval: Mapping[str, Any] | None = None

def canonical_json(obj: Any) -> str: ...
def validate(schema_name: str, data: Any) -> None: ...      # ContractValidationError
def from_jsonable(cls: type[T], data: Any) -> T: ...
```

**Luật phân lớp** (kiểm bằng AST, kể cả import trong `if TYPE_CHECKING:`):
- Import trong cùng package cấp một (`shiro.tools.x` → `shiro.tools.y`) luôn được phép.
- Lớp N chỉ import package lớp nhỏ hơn N; không import chéo giữa hai package cùng lớp.
- Cấm mọi import `shiro.interfaces.cli` và `shiro.platforms.posix`. Cấm `shiro.core` → `shiro.planning` `[ĐỀ XUẤT · I-05]`.
- `python/__init__.py` không import subpackage. `shiro.contracts` chỉ import stdlib và thư viện JSON Schema.
- Import tương đối được quy về tên tuyệt đối trước khi kiểm. `importlib.import_module("...")` và `__import__("...")` với chuỗi hằng cũng được kiểm; import động không phải chuỗi hằng (plugin loader) không kiểm được, cần ghi rõ giới hạn này trong docstring.
- Gói bên thứ ba phải nằm trong `ALLOWED_THIRD_PARTY` của test, cập nhật cùng `python/requirements.txt` `[ĐỀ XUẤT]`.

**Hành vi:**
- Cùng giá trị cho cùng byte khi serialize, bất kể thứ tự chèn khoá. Tiếng Việt giữ nguyên, không bị escape `\uXXXX`.
- Dataclass `frozen`: gán thuộc tính → `FrozenInstanceError`. `slots`: không có `__dict__`. Trường mapping không được đông cứng sâu; docstring ghi rõ caller không sửa.
- Không kiểm `format: date-time` bằng thư viện, vì `jsonschema` cần gói tuỳ chọn mới kiểm được. Kiểm `ts` trong `from_jsonable` bằng `datetime.fromisoformat` và yêu cầu có múi giờ.

**Xử lý lỗi:**
- `ContractValidationError(schema, pointer, message)` với `pointer` là JSON Pointer của trường lỗi. Trường lạ → lỗi (không âm thầm bỏ qua). `NaN`/`Infinity` → `ValueError`.

**Bảo mật:**
- Không tải schema từ mạng. Kiểu trong contracts không chứa secret; Redactor nằm ở `shiro.security`.

**Giới hạn và hiệu năng:**
- `validate` một Event 64 KiB dưới 5 ms sau lần biên dịch đầu (đo trên máy dev, ghi số đo vào docstring).
- Test phân lớp chạy dưới 2 giây trên toàn bộ `python/`.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 014 – Khung project và công cụ phát triển (P2-01)](STEP_014_project_skeleton.md): khung package, pytest, ruff, quy tắc requirements.
- [Step 015 – CI trên Windows, script kiểm tra và kiểm tra tài liệu](STEP_015_ci_and_checks.md): version Python đã chốt ([ISSUES I-17](../ISSUES.md#i-17)), vì hash của wheel biên dịch (`rpds-py`) phụ thuộc version đó; CI chạy test của Step này.

**Phụ thuộc đã cắt (ADR-036):** Step 010: Step 010 (contracts v1) ở giai đoạn D; Step này dùng contracts.md bản hiện tại và các ADR, Step 010 đối chiếu lại với code sau.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** chấp nhận đề xuất I-05 hoặc ADR mới; thư viện JSON Schema (I-18, chốt trong Step này kèm dòng lý do); version Python (I-17, chốt ở Step 015) để ghim hash wheel biên dịch; các bổ sung contract gom ở [ISSUES I-23](../ISSUES.md#i-23) (tên trường usage, `adapter_options`, `cache_write_per_mtok`); trường provider theo ADR-023 (đã chốt, gồm `api_key` dạng `env:NAME` hoặc `secret:NAME` và trường `adapter` mặc định `openai_compatible` — I-19, I-20); `adapter_options` và `cache_write_per_mtok` còn `[ĐỀ XUẤT]`, chốt ở contracts v1 (Step 010).

**Công cụ / môi trường:** Python theo I-17; không cần mạng ngoài lúc cài gói.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/contracts/__init__.py`, `ids.py`, `types.py`, `protocols.py`, `clock.py`, `serialization.py`, `testing.py` | Kiểu, id, Protocol, serialize, validate, đồ giả cho test |
| Schema | `python/contracts/schemas/*.json` | JSON Schema 2020-12 cho §1–§11 của contracts v1 |
| Test | `python/tests/unit/contracts/`, `python/tests/unit/test_layering.py` | Round-trip, schema, serialize; luật phân lớp và meta-test |
| Fixture | `python/tests/fixtures/contracts/` | Ví dụ trong contracts v1 chép sang JSON, cùng mẫu sai |
| Cấu hình | `python/requirements.txt` | `jsonschema` và gói kéo theo, ghim hash, có lý do |
| Tài liệu | `docs/architecture/overview.md` §10, `docs/dev/ISSUES.md` (I-05, I-18) | Package mới, bảng lớp; kết quả đề xuất |

## 7. Acceptance Criteria

- [ ] AC1. I-05 có kết quả "chấp nhận" (hoặc có ADR mới) được ghi trước commit code đầu tiên của Step.
- [ ] AC2. Mỗi dataclass trong Task 5 và Task 6 có ít nhất một mẫu: `from_jsonable(cls, to_jsonable(x)) == x`; `to_jsonable(x)` validate được bằng schema tương ứng; gán thuộc tính → `FrozenInstanceError`; `hasattr(x, "__dict__")` là `False`.
- [ ] AC3. Ví dụ provider của contracts v1 §7 validate thành công. Cùng ví dụ đó với `api_key: "sk-abc…"` (giá trị literal) hoặc có thêm trường `data_policy` → `ContractValidationError` với `pointer` lần lượt là `/api_key` và `/data_policy`; bỏ `api_key` → `ContractValidationError` nêu trường bắt buộc `api_key`; bỏ `adapter` vẫn hợp lệ với `provider_config.json` nhưng không hợp lệ với `provider_profile.json`.
- [ ] AC4. Mỗi file trong `python/contracts/schemas/` qua `check_schema` của meta-schema 2020-12. Số file bằng số mục trong danh sách của test (khớp §1–§11 của contracts v1).
- [ ] AC5. Mọi ví dụ của contracts v1 trong `python/tests/fixtures/contracts/` validate thành công. Mỗi schema có ít nhất một mẫu sai bị từ chối, và `pointer` trong lỗi đúng trường bị làm sai.
- [ ] AC6. `canonical_json` của hai dict cùng nội dung, khác thứ tự chèn, cho cùng chuỗi; chuỗi `"Tiếng Việt"` giữ nguyên trong output; `float("nan")` → `ValueError`.
- [ ] AC7. Test phân lớp pass trên code hiện tại. Meta-test phát hiện đúng từng loại vi phạm, kèm file và dòng: lớp dưới import lớp trên; import chéo cùng lớp (`tools` → `context`); import `shiro.interfaces.cli`; `core` → `planning`; import tương đối vượt package; `importlib.import_module` chuỗi hằng; gói bên thứ ba ngoài allowlist.
- [ ] AC8. Schema có `$ref` tới `https://example.com/x.json` → lỗi rõ ràng; test chạy với socket bị chặn vẫn pass (không có lần tải mạng nào).
- [ ] AC9. `python/requirements.txt` có `jsonschema` và mọi gói kéo theo với `==`, hash và dòng lý do; `pip install --require-hashes -r python/requirements-dev.txt` thành công trong venv sạch của version Python đã chốt.
- [ ] AC10. `EVENT_TYPES` chứa đúng các loại event của contracts v1 §9; `packages` trong `python/pyproject.toml` có `shiro.contracts`; overview §10 có `contracts/` và bảng lớp.
- [ ] AC11. `python -m pytest python/tests/unit/contracts python/tests/unit/test_layering.py -q` pass; `ruff check .` và `ruff format --check .` sạch.

## 8. Testing

- **Unit:** round-trip mọi dataclass; mẫu đúng và sai cho mọi schema; serialize tất định; `NaN`; id hợp lệ và không hợp lệ; `DefaultIdGenerator` tăng dần và `seed`; `ManualClock`.
- **Contract:** ví dụ của contracts v1 trong `python/tests/fixtures/contracts/`.
- **Phân lớp:** `check_tree` trên `python/` thật và trên cây package giả cho từng luật.
- **Lệnh:** `python -m pytest python/tests/unit/contracts python/tests/unit/test_layering.py -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc bảng ánh xạ trong docstring `python/contracts/__init__.py`, đối chiếu từng mục với contracts v1.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2; Bỏ phụ thuộc Step 010 |
| 2026-11-30 | NOT_STARTED | Theo ADR-039: `adapter` là tên plugin provider, bỏ `enum` |
