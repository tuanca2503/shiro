# Step 079 – Chọn model theo vai trò từ registry; chốt OQ-16 (P6b)

> **Giai đoạn:** E — Nâng cao · **Khối:** P6 — Multi-Agent & Advanced Capabilities · **Phân loại:** Advanced · **Ánh xạ:** Phase 6b; ADR-008; OQ-16; ADR-036
> **Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md) · **Cập nhật:** 2026-11-30

## 1. Objective

`ModelRegistry` phân giải model cho từng vai trò theo thứ tự chốt ở ADR đóng OQ-16 (đề xuất: người dùng trong phiên > thiết lập theo dự án của người dùng ở `~/.shiro/` > team manifest > gợi ý của registry theo tier và vai trò). Mọi nhánh chỉ chọn trong các provider người dùng đã cấu hình và cho phép dùng trong session (`session.allowed_providers`, ADR-023). Lý do chọn và provider được chọn được ghi vào event và hiện trong `status()`. Model của PM chỉ đến từ lựa chọn của người dùng. Step 083 dùng cơ chế này để chạy các cấp điều phối với cấu hình model ghi rõ.

## 2. Description

ADR-008: agent không tự đánh giá model bằng hiểu biết nội tại; chọn model dựa trên dữ liệu trong registry. [model-provider](../../architecture/model-provider.md) §4.4: nguồn của registry là danh sách provider do người dùng cấu hình (ADR-023, Accepted) — mỗi mục có `base_url`, `model`, `api_key` (chỉ dạng `env:NAME` hoặc `secret:NAME`), `adapter` (mặc định `openai_compatible`) và các trường hồ sơ tier, roles, context window, giá, năng lực, `eval`, `pinned_extra` ([contracts](../../design/contracts.md) §7). Không có `data_policy`: người dùng kiểm soát việc gửi code ra ngoài bằng cách chọn provider, và Shiro luôn hiển thị provider đang dùng ([security](../../architecture/security.md) §4.7). model-provider §4.5: PM do người dùng chọn (THỐNG NHẤT); các vai trò khác theo OQ-16 (ĐỀ XUẤT). [multi-agent](../../architecture/multi-agent.md) §3: dùng model mạnh cho dự án lớn, model nhỏ cho việc đơn giản; chạy được với một hoặc nhiều provider.

ADR-025: Shiro không đọc cấu hình từ repo đích; nguồn "dự án" trong thứ tự trên là thiết lập theo dự án của chính người dùng, đặt ở phía agent trong `~/.shiro/` (cách định danh dự án theo [ISSUES I-23](../ISSUES.md#i-23)). Vì không còn lớp cấu hình trong repo, repo đích không tự chọn được provider hay model.

Phân lớp: `python/providers` nằm dưới `multi_agent`, nên resolver nhận selector của team dưới dạng dữ liệu thuần, không import TeamRegistry.

**Trong phạm vi:**
- ADR đóng OQ-16 và cập nhật model-provider §4.5.
- Dùng các khoá `session.provider`, `session.fallback_providers`, `session.allowed_providers` khi phân giải; `resolve_for_role` theo thứ tự nguồn; chọn tất định theo dữ liệu registry.
- Ghi lý do và provider được chọn vào event; hiển thị trong `status()`; tool chỉ đọc cho PM xem dữ liệu registry.

**Ngoài phạm vi:**
- Hiệu chỉnh chỉ số `eval` trong registry từ eval v1: [Step 086](STEP_086_cost_cache_registry_calibration.md).
- Cơ chế chọn model PM ở request: đã có từ [Step 077](STEP_077_pm_agent_orchestration.md); Step này chỉ bảo đảm resolver không tự chọn model cho PM.

## 3. Tasks

1. Chốt OQ-16 trước khi code:
   - Phương án: thứ tự khuyến nghị (người dùng > dự án > team manifest > registry); hoặc đảo dự án và team manifest; vị trí của gợi ý `{tier, role}` từ PM trong thứ tự; vị trí của `session.provider` (đề xuất: mặc định cho vai trò không có nguồn nào chọn, để routing theo tier vẫn hoạt động; người dùng muốn một provider duy nhất thì thu hẹp `session.allowed_providers`); khi lựa chọn tường minh trỏ tới provider không được phép trong session thì báo lỗi hay rơi xuống nguồn kế tiếp (đề xuất: báo lỗi); quy tắc phá hoà khi nhiều provider cùng đạt.
   - Dữ liệu cần: các trường hợp dùng thật ở Step 077–078 (vai trò nào cần model mạnh); dữ liệu registry hiện có (Step 008, 026); cách người dùng thường cấu hình (một provider hay nhiều).
   - Người quyết định: chủ dự án. Kết quả: ADR mới (số kế tiếp trong [decisions.md](../../design/decisions.md)), đóng OQ-16 trong [open-questions](../../open-questions.md); cập nhật model-provider §4.5.
2. Khoá chọn provider của session (`providers` là danh sách mục provider theo ADR-023, nên không dùng làm khoá chọn). Tên khoá theo [ISSUES I-23](../ISSUES.md#i-23), chốt ở contracts v1 cùng Step 018 và 026:
   - `session.provider`: id provider được chọn cho session.
   - `session.fallback_providers`: danh sách id dự phòng, theo thứ tự.
   - `session.allowed_providers`: tập con của danh sách provider đã cấu hình; mặc định là toàn bộ danh sách. Options của request chỉ thu hẹp được tập này, không mở rộng được.
   - `session.provider` và mọi phần tử của `session.fallback_providers` phải thuộc `session.allowed_providers`; sai → lỗi cấu hình nêu khoá và id.
   - Shiro không đọc cấu hình từ repo đích (ADR-025), nên `providers` và các khoá `session.*` chỉ đến từ `~/.shiro/` (kể cả thiết lập theo dự án), env hoặc options của request trong allowlist. Resolver chỉ đọc giá trị đã gộp từ Step 018, không tự đọc file nào.
   - Tập được phép và provider đang chọn hiện ở event bắt đầu session và trong `status()`.
3. `python/providers/registry.py`: thêm `resolve_for_role(inputs) -> Resolution` theo interface ở mục 4.
4. Duyệt nguồn theo thứ tự của ADR; nguồn đầu tiên có selector quyết định:
   - Selector id: provider phải thuộc `inputs.allowed` (`session.allowed_providers`); không thuộc → `model_not_allowed` nêu lý do, không âm thầm đổi model.
   - Selector `{tier, role}`: lọc provider trong `inputs.allowed` theo `roles`, `tier` và năng lực bắt buộc của vai trò (ví dụ `capabilities.tool_calling`), rồi chọn tất định: `eval.success_rate` cao hơn trước (thiếu dữ liệu xếp sau), rồi giá thấp hơn, rồi `id` theo thứ tự chữ cái. Ghi các tiêu chí đã dùng vào `reason`.
   - Không nguồn nào có selector → dùng `session.provider` theo vị trí chốt ở ADR; không có `session.provider` → `no_eligible_model`. Không còn ứng viên → `no_eligible_model`. Chỉ có một provider được phép → mọi vai trò phân giải về provider đó, `reason` ghi rõ.
5. PM: `role == "pm"` chỉ nhận nguồn người dùng (Step 077); không có → lỗi; không bao giờ dùng gợi ý registry cho PM.
6. Gợi ý của PM cho job con: chỉ là selector `{tier, role}` hoặc id thuộc `session.allowed_providers`; id ngoài → `delegate` trả `invalid_arguments`. PM xem dữ liệu registry qua tool điều khiển chỉ đọc `model_registry_list` `[ĐỀ XUẤT]`: trả id, `model`, tier, roles, giá, `eval` của provider được phép; không trả `api_key`. PM không chọn model bằng hiểu biết riêng (ADR-008); prompt của template PM nêu rõ điều này.
7. Ghi lý do và provider: payload `job_created` có `model: {provider, model, source, reason}`; `status()` liệt kê provider và model của từng job đang chạy (ADR-023); `model_called` giữ trường provider theo ADR-023. Nếu contracts v1 chưa có các trường này, đề xuất bổ sung contracts trước khi code. Không ghi `api_key`.
8. Dự phòng: lần lượt theo `session.fallback_providers`, rồi provider cùng tier theo Step 026; chỉ chọn trong `session.allowed_providers`; `source: fallback`; ghi lý do (lỗi của provider chính) vào event.
9. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class RoutingInputs:
    role: str                               # "pm", "coding", "review", …
    user: ModelSelector | None              # lựa chọn của người dùng trong phiên/request
    project: ModelSelector | None           # thiết lập theo dự án của người dùng ở ~/.shiro/ (ADR-025)
    team: ModelSelector | None              # AgentSpec.model trong team manifest
    hint: ModelSelector | None              # gợi ý {tier, role} từ PM; vị trí theo ADR OQ-16
    session_provider: str | None            # session.provider
    fallback: tuple[str, ...]               # session.fallback_providers
    allowed: frozenset[str]                 # session.allowed_providers (ADR-023, I-23)

@dataclass(frozen=True)
class Resolution:
    profile: ModelProfile
    source: Literal["user", "project", "team", "registry", "fallback"]
    reason: str
    candidates: tuple[str, ...]             # id đã xét, theo thứ tự xếp hạng

class ModelRegistry:                        # bổ sung vào Step 026
    def resolve_for_role(self, inputs: RoutingInputs) -> Resolution: ...
```

**Hành vi:**
- Hàm thuần trên dữ liệu registry: cùng dữ liệu và cùng input → cùng kết quả.
- Không có nhánh nào trả provider ngoài `session.allowed_providers`; không có nhánh nào dùng hiểu biết của model về model khác.
- Lựa chọn tường minh của người dùng luôn thắng mọi nguồn khác khi hợp lệ.

**Xử lý lỗi:**
- `model_not_allowed` (id không có hoặc không được phép), `no_eligible_model` (không còn ứng viên), `pm_model_required` (vai trò PM không có lựa chọn của người dùng). Thông báo nêu id hợp lệ, không chứa `api_key`.

**Bảo mật:**
- Người dùng quyết định code được gửi tới đâu qua danh sách provider và `session.allowed_providers`; resolver không mở rộng được tập này (ADR-023). Repo đích không đặt được các khoá này vì Shiro không đọc cấu hình từ repo (ADR-025).
- `api_key` chỉ là tham chiếu `env:NAME` hoặc `secret:NAME` (ADR-023, [ISSUES I-19](../ISSUES.md#i-19)); không xuất hiện trong `Resolution`, event, `status()` hay tool `model_registry_list`.

**Giới hạn và hiệu năng:**
- `resolve_for_role` O(số provider); gọi một lần khi tạo job, kết quả cố định trong job (danh sách tool và prefix không đổi, ADR-005).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 026 – Model Registry v0 (P2-06)](STEP_026_model_registry.md): registry dựng từ danh sách provider (ADR-023), phân giải selector theo id/tier/role, provider dự phòng cùng tier, `active()`; Step này mở rộng `registry.py`.
- [Step 076 – Team Registry và team plugin (P6b)](STEP_076_team_registry_plugins.md): selector `AgentSpec.model` trong template team (nguồn "team manifest").
- [Step 077 – PM agent và quyết định cấp điều phối (P6b)](STEP_077_pm_agent_orchestration.md): model PM do người dùng chọn; gợi ý `{tier, role}` của PM cho job con.

**Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md).

**Quyết định cần có:** OQ-16 (chốt trong Step này bằng ADR); ADR-023 (Accepted: danh sách provider do người dùng cấu hình và chọn); ADR-008; `api_key` dạng `env:NAME` hoặc `secret:NAME` và trường `adapter` mặc định `openai_compatible` đã chốt trong ADR-023 ([ISSUES I-19](../ISSUES.md#i-19), [I-20](../ISSUES.md#i-20)); tên khoá `session.provider`, `session.fallback_providers`, `session.allowed_providers` ([ISSUES I-23](../ISSUES.md#i-23), chốt ở contracts v1); ADR-025 (cấu hình chỉ ở `~/.shiro/`, không đọc từ repo đích).

**Công cụ / môi trường:** Không có yêu cầu riêng; unit test dùng dữ liệu registry giả, không gọi model thật.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/providers/registry.py` | `resolve_for_role`, `RoutingInputs`, `Resolution`, áp `session.provider`/`fallback_providers`/`allowed_providers` |
| Plugin | `python/plugins/tool_group/models/` | Tool điều khiển chỉ đọc `model_registry_list` `[ĐỀ XUẤT]` |
| Test | `python/tests/unit/providers/test_routing.py` | Thứ tự nguồn, tập được phép, phá hoà, lỗi |
| Test | `python/tests/e2e/test_model_routing.py` | Event và `status()` có provider và lý do |
| ADR | `docs/design/decisions.md`, `docs/open-questions.md` | ADR đóng OQ-16 |
| Tài liệu | `docs/architecture/model-provider.md` | §4.5 theo ADR |

## 7. Acceptance Criteria

- [ ] AC1. ADR đóng OQ-16 có trong decisions.md; OQ-16 trong open-questions.md trỏ tới ADR; model-provider §4.5 khớp ADR.
- [ ] AC2. Bảng 16 tổ hợp có/không của 4 nguồn (người dùng, dự án, team, gợi ý registry) → nguồn thắng đúng thứ tự ADR (test tham số hoá).
- [ ] AC3. Với mọi tổ hợp nguồn và mọi giá trị `session.allowed_providers` sinh ngẫu nhiên (seed cố định, 500 trường hợp): kết quả luôn thuộc `session.allowed_providers`; id tường minh ngoài tập này → `model_not_allowed`; không ứng viên → `no_eligible_model`; dự phòng (`session.fallback_providers`, rồi cùng tier) cũng chỉ trong tập này.
- [ ] AC4. Options của request thu hẹp `session.allowed_providers` → áp dụng; mở rộng ra ngoài tập đã cấu hình → bị từ chối; `session.provider` hoặc phần tử của `session.fallback_providers` ngoài tập được phép → lỗi cấu hình nêu khoá và id. Không nguồn nào chọn → kết quả là `session.provider` theo vị trí chốt ở ADR.
- [ ] AC5. Cùng dữ liệu registry chạy 100 lần → cùng kết quả; bảng phá hoà (eval → giá → id) cho đúng thứ tự mong đợi.
- [ ] AC6. `role = "pm"` không có lựa chọn của người dùng → `pm_model_required`, kể cả khi registry có model phù hợp.
- [ ] AC7. E2E (kịch bản cấp 2 của Step 078 với ScriptedProvider): mọi `job_created` có `model.provider`, `model.model`, `model.source`, `model.reason` khác rỗng; `status()` hiện provider đang chọn, tập được phép và provider/model của từng job đang chạy; quét byte thô event log và output `status()` không thấy giá trị `api_key` của fixture.
- [ ] AC8. PM gợi ý id ngoài `session.allowed_providers` → `delegate` trả `invalid_arguments`; `model_registry_list` chỉ trả provider được phép và không có trường `api_key`.
- [ ] AC9. `python -m pytest python/tests/unit/providers python/tests/e2e -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/providers` không import `python/multi_agent`).

## 8. Testing

- **Unit:** bảng thứ tự nguồn; property test `session.allowed_providers`; thu hẹp/mở rộng qua options; `session.provider` và `session.fallback_providers`; phá hoà; lỗi; một provider duy nhất; dự phòng cùng tier.
- **E2E:** qua HTTP API với ScriptedProvider và 3 provider giả (tier khác nhau): kiểm `job_created`, `status()` và `model_registry_list`.
- **Lệnh:** `python -m pytest python/tests/unit/providers python/tests/e2e -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc `reason` của các job trong một kịch bản cấp 2, xác nhận người dùng hiểu vì sao từng vai trò dùng model đó.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P6 |
