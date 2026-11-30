# Step 004 – Nghiên cứu T1: vòng lặp agent và state; chốt OQ-08

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P1 — Research & Architecture · **Phân loại:** Core · **Ánh xạ:** P1-03, T1, OQ-08, ADR-015; [landscape](../../research/landscape.md) §3, §4; [agent-core](../../architecture/agent-core.md) §4.2–§4.4; [agent-runtime](../../architecture/agent-runtime.md) §4.2, §7, §8; ADR-036
> **Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả) · **Cập nhật:** 2026-11-30

## 1. Objective

Có `docs/research/t1-agent-loop-state.md` so sánh vòng lặp và cách lưu state của Codex core, OpenHands SDK, pi và mini-swe-agent, kèm số đo prototype JSONL và SQLite trên Windows. OQ-08 được đóng bằng ADR ghi rõ: backend được chọn, chiến lược fsync, cách phát hiện và xử lý đuôi log hỏng. [Step 019](STEP_019_session_store.md) và [Step 039](STEP_039_resume_recovery.md) dùng trực tiếp các kết luận này.

## 2. Description

T1 là chủ đề nghiên cứu đầu tiên của [landscape](../../research/landscape.md) §3: cấu trúc vòng lặp, điều kiện dừng, lưu trạng thái, resume. ADR-015 đặt event log append-only làm nguồn sự thật; cách lưu trữ còn mở ở OQ-08 (JSONL hay SQLite). Cả hai đều có trong stdlib, nên ADR-019 không nghiêng về bên nào; quyết định dựa trên số đo thật trên Windows (NTFS, Defender quét real-time, `os.fsync` gọi `FlushFileBuffers`).

Kết quả đọc mã còn là đầu vào cho Agent Core (điều kiện dừng, tool call song song, cancellation) và Runtime (resume). Đề xuất đổi quyết định chỉ được ghi `[ĐỀ XUẤT]`, không sửa ADR trong Step này.

**Trong phạm vi:**
- Đọc 4 hệ thống theo 5 câu hỏi; so sánh với agent-core và agent-runtime.
- Prototype tạm JSONL và SQLite ngoài package `python/`, đo trên Windows, xoá sau khi có số đo.
- ADR đóng OQ-08; cập nhật agent-core.md, agent-runtime.md nếu cần.

**Ngoài phạm vi:**
- `EventStore` thật: [Step 019](STEP_019_session_store.md).
- Ngữ nghĩa resume (job `running` → `ready`, tool call `unknown`): [Step 039](STEP_039_resume_recovery.md).
- Hiện thực vòng lặp: [Step 037](STEP_037_agent_core_v0.md). Payload của từng loại event: [Step 010](STEP_010_contracts_v1_config_format.md).

## 3. Tasks

1. Đọc nguồn ở [landscape](../../research/landscape.md) §4 (Codex agent loop, OpenHands SDK paper và repo, pi repo và bài viết, mini-swe-agent repo), [reference-systems](../../research/reference-systems.md) §1 (Codex, OpenHands, pi, mini-swe-agent) và §3 (arXiv 2609.20804, 2604.03515), cùng nghiên cứu harness 11 hệ thống (arXiv 2609.00006). Với mỗi nguồn mã, ghi commit hoặc version và ngày đọc.
2. Với mỗi hệ thống, trả lời 5 câu hỏi: (a) cấu trúc vòng lặp (đơn vị lượt, ai quyết định dừng); (b) điều kiện dừng (số lượt, ngân sách, lỗi, người dùng); (c) lưu state và resume (định dạng, thời điểm ghi, cái gì tái dựng được); (d) tool call song song (khi nào, ràng buộc thứ tự); (e) cancellation (huỷ lời gọi model, huỷ tool, dọn state). Ghi thành bảng hệ thống × câu hỏi, mỗi ô dẫn nguồn (file và dòng, hoặc mục tài liệu).
3. So sánh với [agent-core](../../architecture/agent-core.md) §4.2–§4.4 và agent-runtime §4.2, §7, §8: điểm khớp, điểm thiếu, đề xuất `[ĐỀ XUẤT]` (ví dụ quy tắc "song song chỉ khi đều chỉ đọc").
4. Viết prototype tạm ở `python/scripts/research/t1/` `[ĐỀ XUẤT]`, chỉ dùng stdlib (`json`, `sqlite3`, `os`, `time`, `subprocess`, `asyncio`). Hai backend cùng interface ở mục 4. Envelope theo [contracts](../../design/contracts.md) §9. Payload tổng hợp, seed cố định, phân bố kích thước cố định (ví dụ 70% khoảng 200 B, 25% khoảng 2 KiB, 5% khoảng 32 KiB `[ĐỀ XUẤT]`).
5. Đo cho cả hai backend. Mỗi phép đo chạy ≥3 lần, báo trung vị và min–max:
   - Append 10k event với fsync mỗi event (`always`) và không fsync hoặc fsync theo chu kỳ (`interval`): throughput; latency p50/p95/p99 của mỗi append. Với SQLite: `journal_mode=WAL`, thử `synchronous=FULL` và `NORMAL`.
   - Replay 10k event (đọc + parse): tổng thời gian.
   - Kill process khi đang ghi: process con append liên tục, process cha gọi `kill()` (TerminateProcess) sau thời gian ngẫu nhiên có seed, lặp 20 lần. Ghi số event đã xác nhận bị mất, số lần có đuôi hỏng, cách phát hiện và sửa.
   - Truy vấn theo `job` và theo `type` trên 10k và 100k event.
   - Kích thước file trên đĩa cho 10k event.
   - Ghi đồng thời từ nhiều job (chuẩn bị Phase 6): N = 1, 4, 16 coroutine trong cùng process, ghi qua một writer có khoá (mô hình của Step 019). Ghi nhận thêm hành vi khi 2 process cùng ghi một file, chỉ để biết rủi ro.
6. Ghi cấu hình máy vào báo cáo: CPU, RAM, loại ổ (SSD/HDD), hệ thống file, bản Windows, version Python, `sqlite3.sqlite_version`, trạng thái quét real-time của Defender trên thư mục đo.
7. Commit prototype và kết quả thô (JSON hoặc CSV, không có dữ liệu thật) trong một commit, ghi hash vào báo cáo để tái hiện được; xoá `python/scripts/research/t1/` ở commit kế tiếp.
8. Viết `docs/research/t1-agent-loop-state.md`: nguồn; bảng 5 câu hỏi; bảng số đo cho cả hai backend; phân tích; khuyến nghị cho Step 019, 037, 039.
9. Trình chủ dự án kết quả. Viết ADR mới (số kế tiếp trong decisions.md) đóng OQ-08, ghi: backend được chọn và lý do; chiến lược fsync (mặc định `always` hay `interval`, chu kỳ, cam kết với event đã trả về cho caller); cách phát hiện đuôi hỏng (JSONL: dòng cuối không trọn hoặc JSON lỗi; SQLite: dựa vào transaction) và cách xử lý (cắt về bản ghi hợp lệ cuối, báo `repaired`); ngưỡng hiệu năng tham chiếu cho Step 019 (append p95, replay 10k). Trong [open-questions.md](../../open-questions.md), đổi ô "Cách quyết định / khuyến nghị" của OQ-08 thành `**Đã chốt** (ADR-xxx): <tóm tắt>`, giống các dòng OQ-01..03.
10. Cập nhật agent-runtime §4.2 (thay `[CHƯA QUYẾT · OQ-08]` bằng tham chiếu ADR mới), [lifecycle](../../design/lifecycle-and-data-flow.md) §6 (tên file event log), và agent-core.md nếu đề xuất ở Task 3 được chủ dự án chấp nhận.

## 4. Technical Requirements

**Interface prototype** (chỉ phục vụ đo, không phải API của Shiro):

```python
class Store(Protocol):
    def append(self, event: dict) -> int: ...  # trả seq sau khi ghi xong theo chính sách fsync
    def read(self, from_seq: int = 1) -> Iterator[dict]: ...
    def query(self, *, job: str | None = None, type: str | None = None) -> list[dict]: ...
    def close(self) -> None: ...
```

**Hành vi đo:**
- Đồng hồ `time.perf_counter_ns`; loại bỏ lượt warm-up khỏi số đo.
- JSONL mở với `encoding="utf-8", newline="\n"`; fsync = `flush()` rồi `os.fsync`. SQLite: mỗi append một transaction.
- Thư mục đo nằm trên ổ cục bộ, không nằm trong thư mục đồng bộ (OneDrive).

**Xử lý lỗi:**
- Để đếm mất mát đúng, process con ghi `seq` đã xác nhận ra pipe ngay sau mỗi `append` trả về; process cha so sánh với dữ liệu đọc lại sau khi kill.

**Bảo mật:**
- Payload chỉ là dữ liệu tổng hợp; không dùng nội dung repo thật hay secret.

**Giới hạn:**
- Prototype không import `shiro`, không thêm dependency, không đặt trong `python/` hay `python/tests/`.

## 5. Dependencies

**Step phụ thuộc:** Không có.

**Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả).

**Quyết định cần có:** Không có. Step này chốt OQ-08.

**Công cụ / môi trường:** Windows (máy dev thật, không phải VM nếu có thể; ghi rõ nếu là VM); Python stdlib; mạng để đọc nguồn; git.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Tài liệu | `docs/research/t1-agent-loop-state.md` | Bảng 4 hệ thống × 5 câu hỏi, số đo JSONL/SQLite, cấu hình máy, khuyến nghị |
| ADR | `docs/design/decisions.md` | ADR mới đóng OQ-08: backend, fsync, xử lý đuôi hỏng, ngưỡng hiệu năng |
| Tài liệu | `docs/open-questions.md`, `docs/architecture/agent-runtime.md`, `docs/design/lifecycle-and-data-flow.md`, `docs/architecture/agent-core.md` (nếu cần) | Đóng OQ-08, cập nhật tham chiếu |
| Script tạm | `python/scripts/research/t1/` | Prototype + kết quả thô; xoá sau khi có số đo, hash commit ghi trong báo cáo |

## 7. Acceptance Criteria

- [ ] AC1. Báo cáo có bảng 4 hệ thống × 5 câu hỏi, không ô trống; ô không tìm được thông tin ghi rõ đã tìm ở nguồn nào.
- [ ] AC2. Bảng số đo có đủ 6 phép đo ở Task 5 cho cả JSONL và SQLite, mỗi số có trung vị và min–max của ≥3 lần chạy, kèm cấu hình máy ở Task 6.
- [ ] AC3. Báo cáo ghi rõ append p95 với chính sách `always` và thời gian replay 10k event cho từng backend (giá trị Step 019 dùng làm ngưỡng).
- [ ] AC4. Test kill 20 lần: báo cáo số event đã xác nhận bị mất theo từng chính sách fsync và số lần có đuôi hỏng. ADR ghi rõ cam kết của chính sách mặc định với event đã trả về cho caller, trong hai trường hợp: process bị kill và máy mất điện.
- [ ] AC5. ADR đóng OQ-08 ở trạng thái `Accepted`, có đủ: lựa chọn và lý do, chiến lược fsync, cách phát hiện và xử lý đuôi hỏng, ngưỡng hiệu năng tham chiếu.
- [ ] AC6. Dòng OQ-08 trong open-questions.md có "**Đã chốt**" và ID ADR; `git grep -n "OQ-08\]" -- docs/architecture docs/design` → rỗng.
- [ ] AC7. Hash commit chứa prototype có trong báo cáo; ở HEAD không còn `python/scripts/research/t1/`; `python/` và `python/requirements*.txt` không đổi.

## 8. Testing

- **Unit:** Không áp dụng (prototype tạm, không vào codebase).
- **Integration:** chạy từng phép đo của prototype, ví dụ `python -I python/scripts/research/t1/bench_store.py --backend jsonl --events 10000 --fsync always` (tên script `[ĐỀ XUẤT]`), tương tự cho `sqlite`, `interval` và chế độ kill.
- **Lệnh:** `ruff check python/scripts/research/t1` sạch trước khi commit prototype; `git grep` ở AC6.
- **Kiểm tra thủ công:** checkout hash đã ghi vào một thư mục tạm, chạy lại một phép đo append; kết quả cùng bậc độ lớn với báo cáo.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P1 |
