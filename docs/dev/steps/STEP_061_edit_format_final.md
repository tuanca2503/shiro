# Step 061 – Thử nghiệm và chốt định dạng edit (OQ-06)

> **Giai đoạn:** E — Nâng cao · **Khối:** P4 — Coding Workflow · **Phân loại:** Core · **Ánh xạ:** OQ-06; [roadmap](../../planning/roadmap.md) Phase 4; [tool-system](../../architecture/tool-system.md) §4.6; [benchmark](../../testing/benchmark-and-metrics.md) §5–§6; ADR-036; ADR-038
> **Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md) · **Cập nhật:** 2026-11-30

## 1. Objective

`operating_system.edit` dùng đúng một định dạng sửa code, được chọn bằng số đo: mỗi định dạng ứng viên chạy trên nhóm task sửa code của eval ≥3 lần với ≥2 model, so sánh tool call error rate, task success rate và token. Kết quả chốt OQ-06 bằng ADR. Định dạng thua bị gỡ hẳn, không còn cờ cấu hình hay code chết.

## 2. Description

Phase 2 dùng định dạng tạm do [Step 005](STEP_005_research_tool_interface_edit.md) (T3) đề xuất, hiện thực ở [Step 032](STEP_032_tools_operating_system.md). OQ-06 hỏi chọn search/replace, unified patch hay ghi lại toàn file, và quy định quyết định bằng thử trên eval với ≥2 model. Định dạng edit ảnh hưởng trực tiếp tới tool call error rate (model viết sai khối sửa, khớp nhầm chỗ) và tới token (ghi lại toàn file tốn nhiều output).

`edit` thuộc nhóm tool cơ bản nạp sẵn (ADR-005): schema đầy đủ nằm trong L0 và cố định trong suốt phiên. Vì vậy định dạng được chọn lúc mở session bằng cờ cấu hình; đổi giữa phiên không có hiệu lực. Cờ chỉ tồn tại trong thời gian thí nghiệm và bị gỡ cùng các định dạng thua.

**Trong phạm vi:**
- Tách phần áp dụng sửa thành interface chung; thêm 1–2 định dạng ứng viên sau cờ cấu hình.
- Bộ test dùng chung cho mọi định dạng (đặc thù Windows: CRLF, BOM, encoding).
- Thí nghiệm trên eval, báo cáo, ADR đóng OQ-06.
- Gỡ định dạng thua và cờ cấu hình.

**Ngoài phạm vi:**
- `operating_system.write` (ghi toàn file) vẫn là tool riêng, không thuộc phép so sánh này.
- Tool group khác, `code_intel`: [Step 062](STEP_062_code_intel.md).

## 3. Tasks

**Chuẩn bị:**

1. Đọc báo cáo T3 (`docs/research/t3-tool-interface.md`, Step 005) và code `operating_system.edit` (Step 032). Gọi định dạng hiện tại là F0. Chọn 1–2 ứng viên F1, F2 theo đề xuất của T3, trong ba họ của OQ-06 (search/replace, unified patch, ghi lại toàn file). Ghi lựa chọn và lý do vào đầu báo cáo thí nghiệm trước khi chạy.
2. Tách phần áp dụng sửa ra `python/plugins/tool_group/operating_system/edit_formats/`: mỗi định dạng một module gồm schema tham số, mô tả cho model và hàm thuần `apply(original, args) -> EditOutcome`. Cờ `tools.operating_system.edit_format` `[ĐỀ XUẤT]` chọn định dạng lúc tạo session.
3. Yêu cầu chung cho mọi định dạng, kiểm bằng một bộ test chạy cho từng định dạng:
   - Giữ nguyên kiểu xuống dòng của file (CRLF hay LF), BOM UTF-8 và encoding; so khớp chịu được khác biệt CRLF/LF giữa nội dung model gửi và file.
   - Khớp phải duy nhất. Không khớp hoặc khớp nhiều chỗ → `ToolResult` lỗi `execution_failed`, `hint` chỉ ra vùng gần nhất (số dòng và vài dòng ngữ cảnh); file không đổi.
   - Unified patch chỉ được sửa đúng file trong tham số `path`; header trỏ tới file khác, tạo hay xoá file → lỗi.
   - Ghi nguyên tử qua workspace API (Step 029), có checkpoint trước thay đổi đầu tiên như Step 032; file bí mật bị từ chối như các tool đọc (ADR-023).
   - Kết quả thành công kèm diff rút gọn và số dòng thay đổi.

**Thí nghiệm:**

4. Model: ≥2 provider trong cấu hình, ưu tiên hai model của baseline Step 012. Nếu người dùng đã cấu hình một provider model local (ví dụ vLLM, ADR-023), thêm model đó, vì định dạng edit ảnh hưởng mạnh nhất ở model gọi tool yếu.
5. Tập task: nhóm task sửa code của eval v0 (sửa bug, feature nhỏ, refactor, thay đổi nhiều file); ghi danh sách id task vào báo cáo. Nhóm có ít task hơn số tối thiểu đặt ở Step 012 thì bổ sung ở repo eval trước ([ISSUES I-12](../ISSUES.md#i-12)).
6. Giao thức (benchmark §6): mỗi tổ hợp (model × định dạng) chạy ≥3 lần, cùng commit, cùng ngân sách, cùng prompt; chỉ khác schema và mô tả của `edit`. Đo bằng Step 044: tool call error rate của riêng `edit` (gồm `invalid_arguments` và `execution_failed` do không khớp, khớp nhiều, patch không áp được), tool call error rate chung, task success rate, false completion rate, token output trên mỗi lần sửa thành công, tổng token và chi phí mỗi task thành công, số lần sửa lại trên mỗi task.
7. Luật quyết định, ghi vào báo cáo trước khi chạy:
   - Định dạng có false completion > 0 ở bất kỳ model nào bị loại cho tới khi điều tra xong.
   - A thắng B nếu success rate của A cao hơn B vượt khoảng dao động quan sát được ở ít nhất một model, và không thấp hơn B quá khoảng dao động ở model nào.
   - Không bên nào thắng theo success rate → chọn định dạng có tool call error rate của `edit` thấp hơn (vượt khoảng dao động); vẫn hoà → token output thấp hơn; vẫn hoà → giữ F0, không đổi khi không có lợi.
8. Ghi báo cáo `docs/research/oq06-edit-format.md` (cấu hình, bảng trung bình và khoảng dao động, id các lần chạy, kết luận theo luật) và ADR mới (số kế tiếp trong decisions.md) đóng OQ-06; cập nhật open-questions.md và tool-system.md (§4.6, §11).

**Chốt:**

9. Gỡ hẳn định dạng thua: xoá module, schema, mô tả, test riêng của chúng và cờ `edit_format` (kể cả khoá trong schema config của Step 018). Không giữ code chết hay cờ không còn tác dụng. Test của định dạng thắng giữ nguyên nội dung.
10. Nếu định dạng thắng khác F0: cập nhật prompt vai trò mặc định (Step 041) ở chỗ nhắc tới cách sửa file, rồi chạy lại smoke eval.
11. Theo ADR-038: nếu Step 005 đề xuất chọn định dạng theo provider, đưa cách chọn đó vào thử nghiệm như một ứng viên; ADR chốt OQ-06 ghi rõ dùng một định dạng chung hay định dạng theo provider.

## 4. Technical Requirements

**Interface** (chỉ tồn tại tới khi gỡ định dạng thua; sau đó có thể gộp lại nếu chỉ còn một định dạng):

```python
@dataclass(frozen=True)
class EditOutcome:
    ok: bool
    new_content: str | None
    changed_lines: int
    error_code: str | None     # no_match | ambiguous_match | invalid_patch | wrong_target | ...
    hint: str | None

class EditFormat(Protocol):
    name: str
    input_schema: Mapping[str, Any]
    description: str
    def apply(self, original: str, args: Mapping[str, Any]) -> EditOutcome: ...
```

**Hành vi:**
- `apply` là hàm thuần; đọc/ghi file do tool làm qua workspace API.
- Cờ được đọc một lần khi tạo session; schema của `edit` trong L0 không đổi trong suốt phiên (ADR-005).
- Thông báo lỗi giống nhau về cấu trúc giữa các định dạng, để so sánh tool call error rate công bằng.

**Xử lý lỗi:**
- Lỗi khớp và lỗi patch là `ToolResult` có cấu trúc, không ném exception ra Core.
- Lỗi ghi file (khoá file trên Windows, hết quyền) → `execution_failed` kèm thông báo của workspace API; file gốc không bị ghi dở.

**Bảo mật:**
- Mọi đường dẫn đi qua workspace API (chặn thoát khỏi `workspace_root`).
- Nội dung model gửi là dữ liệu: không thực thi, không nội suy.

**Giới hạn và hiệu năng:**
- Giới hạn kích thước file và khối sửa theo cấu hình của Step 032; `apply` trên file 5 MiB < 1 giây.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 005 – Nghiên cứu T3: giao diện tool và định dạng edit](STEP_005_research_tool_interface_edit.md): danh sách định dạng ứng viên và lý do, đề xuất cho OQ-06.
- [Step 032 – Tool group operating_system (P2-10 phần)](STEP_032_tools_operating_system.md): `operating_system.edit` với định dạng tạm, workspace API, test hiện có.
- [Step 044 – Chỉ số từ event log và eval runner](STEP_044_metrics_eval_runner.md): eval runner, tool call error rate, success rate, token và chi phí theo task.

**Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md).

**Quyết định cần có:** OQ-06 (chốt trong Step này); số task tối thiểu của nhóm và cách tính khoảng dao động (Step 012).

**Công cụ / môi trường:** Windows; ≥2 model thật qua provider đã cấu hình; ngân sách eval cho (số định dạng × số model × ≥3 lần).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/plugins/tool_group/operating_system/edit_formats/` | Interface chung; sau khi chốt chỉ còn định dạng thắng |
| Module | `python/plugins/tool_group/operating_system/` (cập nhật) | `edit` dùng định dạng thắng; không còn cờ |
| Test | `python/tests/unit/tools/operating_system/test_edit_formats.py` | Bộ test dùng chung (CRLF, BOM, khớp duy nhất…) |
| Báo cáo | `docs/research/oq06-edit-format.md` | Thiết kế thí nghiệm, số liệu, kết luận |
| Tài liệu | `docs/design/decisions.md` (ADR mới), `docs/open-questions.md`, `docs/architecture/tool-system.md` | Đóng OQ-06 |

## 7. Acceptance Criteria

- [ ] AC1. Trước thí nghiệm, bộ test dùng chung (CRLF, LF, BOM, Unicode, file rỗng, không khớp, khớp nhiều chỗ, patch trỏ file khác, file 5 MiB) pass cho từng định dạng ứng viên: `python -m pytest python/tests/unit/tools/operating_system -q`.
- [ ] AC2. Đổi cờ khi session đang mở: schema của `edit` gửi cho model ở các lượt sau giống từng byte lúc mở session; session mới dùng định dạng mới.
- [ ] AC3. Báo cáo có bảng ≥2 model × (F0 + ứng viên) × ≥3 lần với mọi chỉ số ở Task 6 (trung bình và khoảng dao động), id các lần chạy, và kết luận khớp luật ở Task 7 khi kiểm lại từ bảng.
- [ ] AC4. ADR đóng OQ-06 tồn tại; dòng OQ-06 trong open-questions.md trỏ tới ADR đó.
- [ ] AC5. Sau khi gỡ: tìm tên module và tên định dạng thua trong `python/` và `python/tests/` cho 0 kết quả; schema config không còn khoá `edit_format`.
- [ ] AC6. `git diff <commit trước khi gỡ> -- <file test của định dạng thắng>` rỗng.
- [ ] AC7. False completion rate của định dạng thắng bằng 0 trên mọi lần chạy của thí nghiệm.
- [ ] AC8. `python -m pytest python/tests/unit/tools -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC9. ADR chốt OQ-06 nêu rõ dùng một định dạng chung hay theo provider, kèm số đo của cả hai cách nếu Step 005 đề xuất cách theo provider (ADR-038).

## 8. Testing

- **Unit:** bộ test dùng chung cho mọi định dạng; test riêng cho từng định dạng (cú pháp khối sửa, patch nhiều hunk); cờ cố định trong phiên.
- **Eval:** thí nghiệm theo Task 4–7 bằng eval runner của Step 044; không chạy trong CI.
- **Lệnh:** `python -m pytest python/tests/unit/tools -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** xem 10 lần `edit` thất bại ngẫu nhiên của mỗi định dạng trong event log; xác nhận `hint` đủ để model sửa ở lượt sau.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P4 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 11 và AC9 (ứng viên định dạng theo provider) |
