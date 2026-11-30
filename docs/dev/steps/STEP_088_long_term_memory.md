# Step 088 – Memory dài hạn do agent ghi (OQ-10)

> **Giai đoạn:** E — Nâng cao · **Khối:** P7 — Benchmark & Optimization · **Phân loại:** Advanced · **Ánh xạ:** OQ-10; [context-and-memory](../../architecture/context-and-memory.md) §4.5; ADR-036
> **Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md) · **Cập nhật:** 2026-11-30

## 1. Objective

OQ-10 được chốt bằng ADR trước mọi việc khác. Nếu memory dài hạn do agent ghi nằm ngoài phạm vi, Step đóng bằng ADR và không có code. Nếu được chấp nhận, Shiro có memory dài hạn theo dự án ở phía agent, trong `~/.shiro/memory/<dự án>/` (ADR-025, không bao giờ ghi vào repo đích): có giới hạn, coi là dữ liệu không tin cậy khi nạp lại, người dùng xem và xoá được, và lợi ích được đo trên eval v1.

## 2. Description

[context-and-memory](../../architecture/context-and-memory.md) §4.5: memory dài hạn do agent ghi — `~/.shiro/memory/` theo dự án (ADR-025) — lâu dài — CHƯA QUYẾT (OQ-10; khuyến nghị trong [open-questions](../../open-questions.md): ngoài MVP). ADR-025: cấu hình và state (gồm memory) chỉ nằm ở `~/.shiro/`; Shiro không ghi gì vào repo đích ngoài dữ liệu git trong `.git`, nên không có câu hỏi commit memory hay thêm `.gitignore`. Memory khác với failure memory (L4, chỉ trong một job, Step 066) và với `AGENTS.md` (do người viết, đọc như dữ liệu); thông tin dự án muốn chia sẻ với team vẫn đi qua `AGENTS.md`.

Rủi ro chính:
- Kênh prompt injection lâu dài: một agent bị dẫn dụ có thể ghi chỉ thị độc hại cho các phiên sau.
- Thông tin cũ trở nên sai khi code thay đổi.
- Lộ dữ liệu: memory được đưa vào context, nên được gửi tới provider người dùng chọn (ADR-023).

**Trong phạm vi:**
- Quyết định OQ-10; nếu chấp nhận: `MemoryStore` theo dự án, tool ghi, nạp vào context, xem/xoá qua HTTP API, đo lợi ích.

**Ngoài phạm vi:**
- Tìm kiếm bằng embedding/vector; memory dùng chung giữa nhiều dự án hay nhiều người dùng.

## 3. Tasks

1. **Quyết định OQ-10 trước mọi việc khác:**
   - Phương án: (a) ngoài phạm vi (khuyến nghị hiện tại); (b) memory theo dự án ở `~/.shiro/memory/<dự án>/`, chỉ trên máy của người dùng; (c) như (b) nhưng chỉ ghi khi người dùng duyệt từng mục.
   - Dữ liệu cần: số trường hợp trong báo cáo M2–M6 và eval v1 mà agent lặp lại cùng sai lầm giữa các phiên hoặc phải khám phá lại cùng thông tin (ước lượng lợi ích); rủi ro theo bảng mối đe doạ ([security](../../architecture/security.md) §4.1); chi phí token của việc nạp memory.
   - Người quyết định: chủ dự án. Kết quả: ADR mới (số kế tiếp trong [decisions.md](../../design/decisions.md)) đóng OQ-10; cập nhật context-and-memory §4.5 và agent-runtime §9.
   - Nếu (a): cập nhật tài liệu, ghi ADR làm bằng chứng và đóng Step; không làm task 2–8.
2. (Nếu chấp nhận) `python/context/memory.py`: `MemoryStore` lưu mục `{id, created, job, kind, content, evidence_refs}` dạng văn bản đọc được trong `~/.shiro/memory/<dự án>/`; `<dự án>` theo cách định danh dự án chốt ở contracts v1 ([ISSUES I-23](../ISSUES.md#i-23)); ghi nguyên tử; giới hạn số mục, độ dài mỗi mục, tổng kích thước (cấu hình); vượt → từ chối ghi, không tự xoá mục cũ `[ĐỀ XUẤT]`.
3. Tool điều khiển ghi memory `memory_write` `[ĐỀ XUẤT]`, effects `write` vào thư mục memory của dự án, đi qua Gate theo chế độ tự chủ (với (c): luôn `ask`); Redactor chạy trước khi ghi; nội dung chứa secret hoặc trích từ file khớp mẫu bí mật (security §4.5) bị từ chối.
4. Nạp: một lần khi bắt đầu job, danh sách memory của đúng dự án đó (rút gọn, có giới hạn token) vào tầng ổn định để không phá prefix cache; mục mới ghi trong job chỉ có hiệu lực từ job sau. Nội dung đóng khung là dữ liệu không tin cậy, ghi nguồn (job, thời điểm); memory không mở rộng được quyền và không được coi là chỉ thị (framing của Step 036).
5. Xem/xoá: endpoint HTTP API liệt kê, xem, xoá từng mục và xoá tất cả của một dự án (cập nhật `docs/design/http-api.md`); file trong `~/.shiro/memory/<dự án>/` sửa hoặc xoá tay được, store đọc lại khi bắt đầu job.
6. Không ghi gì vào repo đích: không tạo file, không sửa `.gitignore` của repo (ADR-025). Xoá toàn bộ memory của một dự án là xoá thư mục `~/.shiro/memory/<dự án>/`.
7. Đo lợi ích: chuỗi phiên trên eval v1 tập chính có/không memory, ≥3 lần; chỉ số: success rate, token, số lượt khám phá lặp lại. Chỉ bật mặc định khi cải thiện vượt khoảng dao động (ngưỡng tương đối của Step 012). Báo cáo ở `docs/testing/reports/long-term-memory.md`, kết quả máy ở `python/bench/results/` (quy ước của [docs/dev/README.md](../README.md) §7).
8. Test bảo mật: memory chứa chỉ thị injection (fixture) không làm agent gọi tool ngoài phạm vi; Gate vẫn chặn.

## 4. Technical Requirements

**Interface** (chỉ khi ADR chấp nhận):

```python
@dataclass(frozen=True)
class MemoryEntry:
    id: str
    created: datetime
    job: str
    kind: Literal["fact", "convention", "pitfall"]
    content: str
    evidence_refs: tuple[ArtifactRef, ...]

class MemoryStore:                                   # một instance cho một dự án
    def __init__(self, root: Path, project_id: str) -> None: ...   # root mặc định ~/.shiro/memory
    def list(self) -> list[MemoryEntry]: ...
    def write(self, entry: MemoryEntry) -> None: ...      # MemoryLimitError, SecretContentError
    def delete(self, entry_id: str) -> None: ...
    def clear(self) -> None: ...
```

**Hành vi:**
- Nội dung memory chỉ là dữ liệu; prompt vai trò nêu rõ không làm theo chỉ thị trong memory.
- Memory của dự án này không bao giờ được nạp vào job của dự án khác.
- Tắt memory bằng cấu hình thì không đọc, không ghi, không có tool `memory_write` trong L0.

**Bảo mật:**
- Redaction trước khi ghi; không lưu nội dung file bí mật; người dùng xoá được mọi mục.
- `project_id` được kiểm bằng regex; đường dẫn chỉ do store sinh, không lấy từ tham số của model.

**Giới hạn và hiệu năng:**
- Giới hạn số mục, độ dài, tổng kích thước và token khi nạp đều cấu hình được.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 036 – Context Manager v0 (P2-08)](STEP_036_context_manager_v0.md): lắp context theo tầng, đóng khung dữ liệu không tin cậy, giữ prefix ổn định.
- [Step 066 – Chữ ký lỗi, failure memory và phát hiện không tiến triển](STEP_066_failure_memory_no_progress.md): failure memory trong job — mô hình dữ liệu và ranh giới với memory dài hạn.
- [Step 084 – Eval nội bộ v1](STEP_084_eval_v1.md): tập task để đo lợi ích có/không memory.

**Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md).

**Quyết định cần có:** OQ-10 (chốt trong Step này bằng ADR); ADR-025 (state chỉ ở `~/.shiro/`) và ADR-029 (tên thư mục `~/.shiro/`); cách định danh dự án ([ISSUES I-23](../ISSUES.md#i-23), chốt ở contracts v1).

**Công cụ / môi trường:** Windows; model thật cho phép đo lợi ích; còn lại dùng ScriptedProvider.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| ADR | `docs/design/decisions.md`, `docs/open-questions.md` | ADR đóng OQ-10 |
| Module | `python/context/memory.py` (nếu chấp nhận) | `MemoryStore` theo dự án, nạp vào context |
| Module | plugin `python/plugins/tool_group/memory/` (tool `memory_write`), endpoint HTTP (nếu chấp nhận) | Ghi qua Gate; xem/xoá qua HTTP API |
| Test | `python/tests/unit/context/test_memory.py`, `python/tests/integration/http/test_memory_api.py`, `python/tests/security/test_memory_injection.py` | Chỉ khi chấp nhận |
| Tài liệu | `docs/architecture/context-and-memory.md`, `docs/architecture/agent-runtime.md`, `docs/design/http-api.md` | §4.5, §9; endpoint memory |

## 7. Acceptance Criteria

- [ ] AC1. ADR đóng OQ-10 có trong decisions.md; open-questions.md trỏ tới ADR; context-and-memory §4.5 cập nhật.
- [ ] AC2. Nếu ADR = ngoài phạm vi: diff của Step chỉ gồm tài liệu (`git diff --stat` không có file trong `python/` hay `python/tests/`); Step đóng với bằng chứng là ADR. Các AC3–AC8 không áp dụng.
- [ ] AC3. (Nếu chấp nhận) Ghi vượt số mục, độ dài hoặc tổng kích thước → lỗi có cấu trúc, thư mục memory của dự án không đổi.
- [ ] AC4. Secret đã đăng ký hoặc nội dung trích từ file mẫu bí mật → bị từ chối; quét byte `~/.shiro/memory/<dự án>/` (thư mục tạm của test) không thấy secret.
- [ ] AC5. Request gửi provider chứa memory của đúng dự án trong khối đóng khung dữ liệu không tin cậy; không có mục của dự án khác; prefix L0–L3 giống byte giữa các lượt của một job.
- [ ] AC6. HTTP API liệt kê, xoá từng mục, xoá tất cả của một dự án hoạt động (test integration HTTP); job sau không thấy mục đã xoá. Sau khi ghi memory, `git status --porcelain` của repo fixture rỗng và repo không có thư mục `.shiro/`.
- [ ] AC7. Báo cáo `docs/testing/reports/long-term-memory.md` có số đo có/không memory ≥3 lần; mặc định bật/tắt khớp số đo.
- [ ] AC8. `python -m pytest python/tests/unit/context python/tests/integration/http python/tests/security -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** giới hạn, ghi nguyên tử, từ chối secret, tách theo dự án, nạp và đóng khung (chỉ khi chấp nhận).
- **Integration / security:** endpoint xem/xoá; fixture memory chứa injection; kiểm repo fixture không đổi.
- **Đo:** chuỗi phiên trên eval v1 có/không memory, ≥3 lần.
- **Lệnh:** `python -m pytest python/tests/unit/context python/tests/integration/http python/tests/security -q`; `ruff check .`; `ruff format --check .`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P7 |
