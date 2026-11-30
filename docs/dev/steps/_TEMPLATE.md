# Step XXX – <Tên công việc>

> **Giai đoạn:** A–E — <tên giai đoạn> · **Khối:** Px — <tên khối> · **Phân loại:** Core | Important | Advanced · **Ánh xạ:** <task-breakdown ID, ADR, OQ, mục tài liệu>
> **Cổng giai đoạn:** [Step YYY – <tên>](STEP_YYY_<tên>.md) | Không áp dụng (<lý do>) · **Cập nhật:** YYYY-MM-DD

## 1. Objective

<1–3 câu: kết quả đạt được khi Step xong, nói được bằng hành vi hoặc đầu ra quan sát được.>

## 2. Description

<Bối cảnh và lý do; cách tiếp cận; liên hệ với tài liệu kiến trúc (link tương đối, ví dụ ../../architecture/agent-core.md).>

**Trong phạm vi:**
- ...

**Ngoài phạm vi:**
- ... (Step nào làm)

## 3. Tasks

1. <Việc cụ thể: file/module, hàm/lớp, hành vi.>
2. ...

## 4. Technical Requirements

**Interface:**
- `<chữ ký Python hoặc schema>`

**Hành vi:**
- ...

**Xử lý lỗi:**
- ...

**Bảo mật:**
- ...

**Giới hạn và hiệu năng:**
- ...

## 5. Dependencies

**Step phụ thuộc:**
- [Step NNN – <tên>](STEP_NNN_<tên>.md): <dùng gì từ Step đó>

**Cổng giai đoạn:** <Step kết thúc giai đoạn trước (trong E: mốc của khối trước), hoặc "Không áp dụng" + lý do>

**Quyết định cần có:** <OQ/ADR, hoặc "Không có">

**Công cụ / môi trường:** <git, Windows, model thật..., hoặc "Không có yêu cầu riêng">

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/...` | ... |
| Test | `python/tests/...` | ... |
| Tài liệu | `docs/...` | ... |

## 7. Acceptance Criteria

- [ ] AC1. <Điều kiện kiểm chứng được: lệnh + kết quả, con số, file tồn tại, hành vi quan sát được.>
- [ ] AC2. ...

## 8. Testing

- **Unit:** ...
- **Integration / e2e:** ...
- **Lệnh:** `python -m pytest <đường dẫn> -q`; `ruff check .`
- **Kiểm tra thủ công (nếu có):** ...

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| YYYY-MM-DD | NOT_STARTED | Tạo Step |
