# Step 001 – Rà soát nhất quán bộ tài liệu planning (P1-01)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P1 — Research & Architecture · **Phân loại:** Core · **Ánh xạ:** P1-01; [docs/README.md](../../README.md) (quy tắc cập nhật); ADR-036
> **Cổng giai đoạn:** Không áp dụng (đã hoàn thành) · **Cập nhật:** 2026-11-30

## 1. Objective

Bộ tài liệu planning trong `docs/` nhất quán với chính nó: cùng một khái niệm có cùng tên và cùng định nghĩa ở mọi file, không có file trùng, các bảng trạng thái và sơ đồ khớp với văn bản. Chỗ nào chưa quyết được thì đã được ghi thành OQ trong [open-questions.md](../../open-questions.md) hoặc thành mục trong [ISSUES.md](../ISSUES.md), không nằm lẫn trong văn bản như một sự thật.

## 2. Description

Phạm vi của P1-01 là rà soát tính nhất quán bên trong bộ tài liệu planning hiện tại.

Việc rà soát đã làm trong ngày 2026-11-28: đọc toàn bộ 24 file trong `docs/`, đối chiếu chéo, sửa mâu thuẫn và commit (f9d5576). Các quyết định của chủ dự án sau đó (ADR-022 đến ADR-029) được ghi vào ADR trước rồi mới sửa tài liệu thành phần, đúng quy tắc của [docs/README.md](../../README.md).

**Trong phạm vi:**
- Đọc và đối chiếu chéo toàn bộ `docs/`.
- Sửa mâu thuẫn rõ ràng giữa các tài liệu.
- Ghi điểm thiết kế cần chủ dự án quyết định thành OQ hoặc mục ISSUES.

**Ngoài phạm vi:**
- Kiểm tra tự động tính nhất quán (ADR/OQ được nhắc tới, link, file Step): [Step 015](STEP_015_ci_and_checks.md).
- Giữ tài liệu khớp với hành vi khi triển khai: trách nhiệm của từng Step ([README](../README.md) §2).

## 3. Tasks

1. Đọc toàn bộ 24 file trong `docs/` (overview, 11 tài liệu thành phần, ADR, contracts, lifecycle, roadmap, task breakdown, nghiên cứu, testing). (Đã làm.)
2. Bỏ file trùng `docs/architecture/decisions.md`, bản sao y hệt của `docs/design/decisions.md` và không có trong mục lục. (Đã làm.)
3. Sửa các mâu thuẫn giữa tài liệu (đã làm):
   - thêm `needs_attention` vào Verdict ở contracts và evaluation-engine;
   - khớp tên trường team manifest (`workers[].max_instances`) và AgentSpec (`role_prompt_ref`, `permissions`);
   - bổ sung chuyển trạng thái `pending → blocked`, `blocked → cancelled`;
   - bổ sung điều kiện dừng `provider_error`, `context_exhausted`;
   - khớp thứ tự prefix cache với các tầng L0–L5;
   - sửa sơ đồ phụ thuộc của task-breakdown Phase 2.
4. Ghi các mâu thuẫn cần chủ dự án quyết định và đưa ra phương án (đã làm). Các điểm này sau đó đã được chốt:
   - Tool Registry là nơi duy nhất gọi Permission Gate;
   - thứ tự xét quyền cho phép luật phiên có hiệu lực;
   - checkpoint bằng ref riêng, không commit lên nhánh của người dùng;
   - phase của `AGENTS.md` và failure memory;
   - workflow `small_task` một agent;
   - quy ước `usage.input`;
   - lịch nghiên cứu T2 và T9.
5. Cập nhật toàn bộ tài liệu theo các quyết định của chủ dự án (ADR-022 đến ADR-029), theo thứ tự ADR trước, tài liệu thành phần sau. (Đã làm.)
6. Ghi các vấn đề còn lại vào [ISSUES.md](../ISSUES.md) và [open-questions.md](../../open-questions.md). (Đã làm.)

## 4. Technical Requirements

**Hành vi:**
- Mỗi khái niệm có một định nghĩa duy nhất; tài liệu thành phần tham chiếu ID (ADR, OQ) thay vì chép lại nội dung ([docs/README.md](../../README.md)).
- Quyết định đổi thì sửa ADR trước, tài liệu thành phần sau.
- Nhãn trạng thái `[THỐNG NHẤT]`, `[ĐỀ XUẤT]`, `[CHƯA QUYẾT]` khớp với trạng thái ADR/OQ tương ứng.

**Giới hạn:**
- Rà soát bằng đọc chéo thủ công. Kiểm tra tự động là việc của Step 015.

## 5. Dependencies

**Step phụ thuộc:** Không có.

**Cổng giai đoạn:** Không áp dụng (đã hoàn thành).

**Quyết định cần có:** Không có.

**Công cụ / môi trường:** Không có yêu cầu riêng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Tài liệu | `docs/` | 24 file đã rà soát và sửa (commit f9d5576), cập nhật tiếp theo ADR-023 đến ADR-029 (commit ce3a41c) |
| Tài liệu | `docs/dev/ISSUES.md` | Vấn đề còn lại và phương án đề xuất |

## 7. Acceptance Criteria

- [x] AC1. Không còn file ADR trùng: chỉ có `docs/design/decisions.md`. Bằng chứng: commit f9d5576.
- [x] AC2. Các mâu thuẫn liệt kê ở Task 3 đã được sửa trong tài liệu. Bằng chứng: commit f9d5576.
- [x] AC3. Các điểm cần quyết định ở Task 4 đã được chủ dự án chốt và ghi vào tài liệu. Bằng chứng: thay đổi trong `docs/architecture/` và `docs/design/` ở commit f9d5576 và ce3a41c.
- [x] AC4. Mọi quyết định của chủ dự án ngày 2026-11-28 có ADR tương ứng và dòng "**Đã chốt**" trong open-questions.md. Bằng chứng: ADR-022 đến ADR-029 trong `docs/design/decisions.md` (ADR-022 ở commit f9d5576, ADR-023 đến ADR-029 ở commit ce3a41c).

## 8. Testing

- **Unit / Integration:** Không áp dụng (tài liệu).
- **Kiểm tra thủ công:** đã đọc chéo các file. Kiểm tra tự động (ADR/OQ được nhắc tới, link, trạng thái file Step) sẽ chạy trong CI khi có `python/scripts/check_docs.py` của Step 015.

## 9. Status

**Trạng thái:** COMPLETED

**Bằng chứng:** Rà soát và sửa 24 file docs: commit f9d5576; cập nhật theo ADR-023 đến ADR-029: commit ce3a41c (2026-11-28). Mâu thuẫn và câu hỏi còn lại ghi ở `docs/dev/ISSUES.md` và `open-questions.md`.

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | IN_PROGRESS | Rà soát chéo nội bộ 24 file docs xong (commit f9d5576) |
| 2026-11-28 | COMPLETED | Các quyết định ADR-022 đến ADR-029 đã ghi vào tài liệu (commit f9d5576, ce3a41c); vấn đề còn lại ghi ở ISSUES.md |
| 2026-11-30 | COMPLETED | Theo ADR-036: giai đoạn A, khối P1 |
