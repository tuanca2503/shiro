# Step 008 – Nghiên cứu T7: khả năng gọi tool của các model dự kiến

> **Giai đoạn:** D — Evals · **Khối:** P1 — Research & Architecture · **Phân loại:** Core · **Ánh xạ:** P1-07, T7, OQ-01, OQ-16, ADR-008; ADR-005, ADR-023; [model-provider](../../architecture/model-provider.md) §4.2–§4.6, §10; [contracts](../../design/contracts.md) §7; ADR-036
> **Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả) · **Cập nhật:** 2026-11-30

## 1. Objective

Có `docs/research/t7-provider-tool-calling.md` với số đo cho từng provider trong danh sách mà team dự định dùng (ADR-023), gồm ít nhất một model local nếu team có: tỷ lệ tool call đúng schema, gọi song song, strict schema, hành vi khi có 50+ tool, khả năng đi hết chuỗi khám phá qua meta-tool, cache, parser tool call của vLLM, context window và max output thực tế, giá. Báo cáo kết luận model nào cần chế độ `text` ([Step 025](STEP_025_text_tool_calling.md)), model local nào hay lỗi ở bước khám phá tool và cần `pinned_extra` ([Step 048](STEP_048_tool_discovery.md)), và có bảng hồ sơ provider theo contracts §7 làm dữ liệu cho Model Registry v0 ([Step 026](STEP_026_model_registry.md)). Script thăm dò nằm ở `python/scripts/research/t7/`, chỉ dùng stdlib.

## 2. Description

OQ-01 đã đóng bằng ADR-023: agent chạy cục bộ; cấu hình là danh sách provider (`base_url`, `model`, `api_key`); model local chỉ là một provider; người dùng chọn provider và qua đó kiểm soát việc gửi code. Vì vậy Step này đo đúng các provider mà team dự định cấu hình.

ADR-008: việc chọn model dựa trên dữ liệu trong registry, không dựa trên hiểu biết nội tại của model. Hồ sơ provider ([contracts](../../design/contracts.md) §7) gồm `id`, `base_url`, `model`, `api_key` (tham chiếu), `adapter`, `tier`, `roles`, `context_window`, `max_output`, `pricing`, `capabilities` (`tool_calling` `native` | `text`, `parallel_tool_calls`, `strict_schema`, `prompt_cache`), `pinned_extra`, `eval`. ADR-005 (`Accepted`) chốt meta-tool cố định + nhóm tool cơ bản nạp sẵn, kèm theo dõi: model local hay lỗi ở bước khám phá thì nạp thêm tool trực tiếp theo provider (`pinned_extra`). Parser tool call của vLLM phụ thuộc chat template của từng model, nên cần biết model nào phải dùng chế độ `text` ([model-provider](../../architecture/model-provider.md) §10, [ISSUES I-14](../ISSUES.md#i-14)).

Prompt thăm dò dùng dữ liệu tổng hợp, không chứa code nội bộ. Script chỉ dùng stdlib (ADR-019); key lấy từ biến môi trường và không bao giờ được ghi ra file hay log. Số liệu còn là đầu vào cho thứ tự chọn model theo vai trò (OQ-16, chốt ở [Step 079](STEP_079_model_routing.md)) và cho việc chọn 2 model baseline ở [Step 012](STEP_012_baseline_and_thresholds.md).

**Trong phạm vi:**
- Script thăm dò stdlib cho các định dạng API có trong danh sách provider: Anthropic Messages, OpenAI-compatible (OpenAI, vLLM, endpoint tương thích), Gemini.
- Đo các chỉ số ở Task 3 cho mỗi provider; bảng hồ sơ theo contracts §7; kết luận `native`/`text` và nhu cầu `pinned_extra`.

**Ngoài phạm vi:**
- Adapter thật: [Step 022](STEP_022_adapter_openai_compatible.md), [Step 023](STEP_023_adapter_anthropic.md), [Step 024](STEP_024_adapter_gemini.md).
- Model Registry: [Step 026](STEP_026_model_registry.md). Chế độ `text`: [Step 025](STEP_025_text_tool_calling.md). Cơ chế `pinned_extra`: [Step 048](STEP_048_tool_discovery.md).
- Chốt thứ tự chọn model theo vai trò (OQ-16): [Step 079](STEP_079_model_routing.md). Chốt định nghĩa trường của §7: [Step 010](STEP_010_contracts_v1_config_format.md).

## 3. Tasks

1. Lập danh sách provider dự kiến của team, do chủ dự án cung cấp và xác nhận: `id`, `base_url` (URL nội bộ chỉ ghi dạng tên cấu hình), `model`, `adapter` dự kiến, tên biến môi trường chứa key. Với model local qua vLLM: version vLLM, `--tool-call-parser`, chat template.
2. Viết script trong `python/scripts/research/t7/`, chỉ dùng stdlib (`urllib.request`, `json`, `ssl`, `time`, `argparse`): một module gọi từng định dạng API; một bộ kịch bản thăm dò; mỗi lần chạy ghi một file kết quả JSON. Có `README.md` ghi cách chạy và tên biến môi trường chứa key.
3. Kịch bản thăm dò, dữ liệu tổng hợp, mỗi model ≥20 lượt gọi tool cho mỗi kịch bản chính:
   - **Đúng schema:** 5–8 tool có schema khác nhau (enum, object lồng, array, `required`); đếm lời gọi sai schema và lời gọi tool không tồn tại (Tool call error rate, [benchmark](../../testing/benchmark-and-metrics.md) §5).
   - **Gọi song song:** yêu cầu cần ≥2 tool độc lập; model có trả nhiều tool call trong một lượt không; có tôn trọng tuỳ chọn tắt song song không.
   - **Strict schema:** bật chế độ strict hoặc structured output của provider nếu có; ghi giới hạn tập con JSON Schema được nhận.
   - **50+ tool:** gửi 50–60 tool tổng hợp; đo tỷ lệ chọn đúng, token input, độ trễ.
   - **Khám phá qua meta-tool (ADR-005):** danh sách tool gồm 5 meta-tool và nhóm tool cơ bản; yêu cầu cần một tool không nạp sẵn. Đo tỷ lệ đi hết chuỗi `tool_groups` → `tool_list` → `tool_describe` → `tool_call` với tham số hợp lệ, số lượt dùng, loại lỗi. So với kịch bản 50+ tool cùng yêu cầu.
   - **Cache:** hai request cùng prefix dài; đọc `cache_read_input_tokens` và `cache_creation_input_tokens` (Anthropic, `cache_control`), `prompt_tokens_details.cached_tokens` (OpenAI), trường tương ứng của Gemini và vLLM (prefix caching); quy đổi theo quy ước usage ở model-provider §4.2.
   - **vLLM:** với từng model local, parser có trả `tool_calls` đúng không; tỷ lệ phải rơi về phân tích văn bản.
   - **Giới hạn thật:** context window và max output, đo khi chi phí chấp nhận được; nếu quá đắt thì lấy từ tài liệu provider và ghi rõ nguồn.
4. Ước tính chi phí trước khi chạy (giá × token dự kiến). **Chủ dự án duyệt ngân sách đo.** Đặt `max_tokens` nhỏ cho mỗi lượt; dừng khi chạm ngân sách; ghi tổng chi phí thực tế.
5. Ghi ngày đo, version model (chuỗi model trong response), version API và `id` provider.
6. Viết báo cáo: bảng số đo từng model; bảng hồ sơ theo contracts §7 với `id`, `base_url` (dạng tên cấu hình nếu nội bộ), `model`, `adapter`, `tier`, `roles`, `context_window`, `max_output`, `pricing`, `capabilities.*`, `pinned_extra` (đề xuất); `api_key` chỉ ghi dạng `env:<TÊN_BIẾN>` (đã chốt trong ADR-023), không bao giờ ghi giá trị; `adapter` mặc định `openai_compatible`. Mỗi giá trị ghi nguồn ("đo ngày …" hoặc "tài liệu provider ngày …"). `tier` và `roles` là đầu vào cho OQ-16, không chốt.
7. Kết luận, mỗi kết luận kèm ngưỡng đề xuất rút ra từ số đo và lý do:
   - Model nào đặt `tool_calling: text` (ví dụ tỷ lệ lỗi schema vượt X% — X do Step này đề xuất).
   - Model local nào cần `pinned_extra` và tool nào nên nạp thêm (ví dụ tỷ lệ đi hết chuỗi khám phá dưới Y% — Y do Step này đề xuất).
   - Khuyến nghị cho Step 022 (tham số vLLM, Chat Completions hay Responses), Step 025, Step 026, Step 048; chọn 2 model cho baseline ở Step 012 từ danh sách (gồm một model local nếu team dùng).
8. Trước khi commit: chạy kiểm tra secret ở AC7 trên `python/scripts/research/t7/`, kể cả thư mục kết quả.

## 4. Technical Requirements

**Script:**
- Chạy bằng `python -I python/scripts/research/t7/<script>.py`; không import `shiro`; không thêm dependency.
- Tham số: `id` provider, kịch bản, số lượt, thư mục kết quả. `--dry-run` in request đã che key và không gọi mạng.
- Retry tối thiểu cho 429 và 5xx, có backoff, tôn trọng `retry-after`; dừng khi vượt ngân sách đã duyệt.

**Dữ liệu:**
- Prompt, tool và nội dung đều tổng hợp; không có code hay dữ liệu nội bộ ([ISSUES I-12](../ISSUES.md#i-12)).
- Kết quả thô lưu ở `python/scripts/research/t7/results/` dạng JSON: request đã che header, response, usage, độ trễ, thời điểm, `id` provider.

**Bảo mật:**
- Key chỉ đọc từ biến môi trường theo tham chiếu trong danh sách provider. Không ghi key, header `Authorization` / `x-api-key` hay query chứa key ra file, log, stdout hoặc thông điệp exception. Khi lỗi HTTP chỉ ghi status và body đã che.

**Giới hạn:**
- Không gửi quá số lượt cần thiết; ghi lại nếu provider rate limit làm thiếu lượt.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)](STEP_002_owner_decisions.md): ADR-023 (OQ-01 đã chốt: cấu hình là danh sách provider, model local là một provider, người dùng chọn provider); ADR-005 `Accepted` (meta-tool cố định, nhóm tool cơ bản, theo dõi `pinned_extra`) cho kịch bản khám phá.

**Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả).

**Quyết định cần có:** ADR-023, ADR-005 (đã có). OQ-16 chỉ nhận đầu vào từ Step này; chốt ở Step 079.

**Công cụ / môi trường:** mạng; key API của các provider trong danh sách, do chủ dự án cung cấp qua biến môi trường; endpoint model local (vLLM) nếu team dùng; ngân sách đo đã được duyệt.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Tài liệu | `docs/research/t7-provider-tool-calling.md` | Số đo từng model, bảng hồ sơ theo contracts §7, kết luận `native`/`text` và `pinned_extra`, khuyến nghị cho Step 012, 022, 025, 026, 048 |
| Script | `python/scripts/research/t7/` | Script thăm dò chỉ dùng stdlib, kèm `README.md` |
| Dữ liệu | `python/scripts/research/t7/results/*.json` | Kết quả thô từng lần chạy, không có key |

## 7. Acceptance Criteria

- [ ] AC1. Danh sách provider đo được chủ dự án xác nhận và ghi trong báo cáo; nếu team có model local thì danh sách có ít nhất một model local.
- [ ] AC2. Mỗi model trong danh sách có ≥20 lượt gọi tool cho mỗi kịch bản chính và đủ chỉ số ở Task 3, gồm kịch bản khám phá qua meta-tool; ô nào không đo được ghi lý do.
- [ ] AC3. Bảng hồ sơ có một dòng cho mỗi provider với đủ trường của contracts §7 (trừ `eval`); `api_key` chỉ ở dạng `env:<TÊN_BIẾN>`; mỗi giá trị có nguồn.
- [ ] AC4. Báo cáo ghi ngày đo, version model trả về và tổng chi phí thực tế; tổng chi phí ≤ ngân sách đã duyệt.
- [ ] AC5. Mỗi model có kết luận `native` hoặc `text`; mỗi model local có kết luận cần hay không cần `pinned_extra` (kèm danh sách tool nếu cần); mọi kết luận có ngưỡng và số liệu dẫn tới.
- [ ] AC6. `python -I python/scripts/research/t7/<script>.py --dry-run …` chạy được khi không có mạng và không in giá trị key.
- [ ] AC7. `git grep -n -i -E "(sk-[a-z0-9_-]{10,}|aiza[0-9a-z_-]{20,}|bearer [a-z0-9._-]{20,})" -- python/scripts/research/t7` → rỗng.
- [ ] AC8. Script chỉ import module stdlib (kiểm danh sách import); `python/` và `python/requirements*.txt` không đổi.

## 8. Testing

- **Unit:** Không bắt buộc (script nghiên cứu). Nếu có hàm che key, kiểm bằng vài assert trong chính script ở chế độ `--self-check` `[ĐỀ XUẤT]`.
- **Integration:** `--dry-run` cho từng định dạng API; một lần chạy thật với 1 provider × 1 kịch bản × 3 lượt trước khi chạy đủ.
- **Lệnh:** `ruff check python/scripts/research/t7`; lệnh `git grep` ở AC7.
- **Kiểm tra thủ công:** mở ngẫu nhiên 3 file kết quả, xác nhận không có header bí mật và số liệu trong báo cáo tính đúng từ file thô.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn D, khối P1 |
