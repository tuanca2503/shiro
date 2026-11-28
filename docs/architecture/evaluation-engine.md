# Evaluation Engine (kiểm chứng trong lúc chạy)

> Draft 0.1 · 2026-11-28 · Liên quan: ADR-017
> Tài liệu này nói về việc agent kiểm chứng công việc trong lúc chạy. Việc đo chất lượng của chính Shiro nằm ở `testing/benchmark-and-metrics.md`.

## 1. Purpose

- Kết luận một job đã đạt tiêu chí hay chưa, dựa trên bằng chứng thực thi.
- Phản hồi có cấu trúc để agent sửa.
- Phát hiện tình trạng không tiến triển để dừng.

## 2. Scope

- **Trong:** gate, bằng chứng, verdict, kiểm tra phạm vi, failure memory, phát hiện không tiến triển, review tư vấn.
- **Ngoài:** benchmark sản phẩm.

## 3. Responsibilities

1. Chạy các gate (build, test, lint, lệnh tuỳ chỉnh).
2. Kiểm tra diff có nằm trong phạm vi được phép không.
3. Tạo `Verdict` kèm bằng chứng.
4. Chuẩn hoá lỗi thành chữ ký.
5. Ghi failure memory và báo `no_progress` khi cần.

## 4. Architecture

### 4.1 Nguyên tắc

Không tuyên bố hoàn thành khi chưa có bằng chứng: `[THỐNG NHẤT]`. Cơ chế dưới đây: `[ĐỀ XUẤT · ADR-017]`.

- `pass` chỉ đến từ gate thực thi được.
- Review bằng model chỉ mang tính tư vấn: có thể hạ một kết quả `pass` xuống `needs_attention`, nhưng không thể tự tạo ra `pass`.
- Job không có gate thực thi được thì verdict cao nhất là `unverified`, và phải ghi rõ điều đó trong báo cáo.

### 4.2 Các loại gate

| Gate | Mô tả |
|---|---|
| `command` | Lệnh + điều kiện thành công (ví dụ `pytest -q`, `dotnet test`) |
| `scope` | Diff phải nằm trong phạm vi cho phép; bao gồm cả file test nếu job không được phép sửa test |
| `regression` | So sánh kết quả với baseline trước thay đổi |
| `tests_selected` | Chỉ chạy các test liên quan tới file đã thay đổi (Phase 5) |
| `review` | Review của agent, chỉ mang tính tư vấn |

Gate được lấy từ JobSpec, từ stage của workflow, từ thiết lập theo dự án của người dùng (trong `~/.shiro/`), hoặc từ lệnh test trong `AGENTS.md` (§10). Shiro không đọc cấu hình từ repo đích (ADR-025).

### 4.3 Verdict

| Giá trị | Ý nghĩa |
|---|---|
| `pass` | Mọi gate đạt |
| `needs_attention{notes[]}` | Mọi gate thực thi được đều đạt, nhưng review tư vấn nêu vấn đề (§4.1) |
| `fail{failures[]}` | Có gate không đạt, kèm danh sách lỗi |
| `unverified` | Không có gate thực thi được |
| `inconclusive{reason}` | Môi trường lỗi hoặc test flaky |

Mỗi verdict đi kèm bằng chứng: lệnh đã chạy, exit code, thời gian, trích đoạn output, tham chiếu artifact.

### 4.4 Phát hiện không tiến triển `[ĐỀ XUẤT]`

- **Chữ ký lỗi:** chuẩn hoá loại lỗi, vị trí và id test; loại bỏ số dòng, thời gian, đường dẫn tạm.
- **Quy tắc:** một chữ ký lặp lại ≥2 lần trong cùng job → `no_progress` (ngưỡng theo OQ-12).

### 4.5 Baseline

Trước khi một job ghi bắt đầu, chạy gate một lần. Mục đích: biết test nào vốn đã fail, để không quy lỗi sai và để đo regression.

## 5. Interfaces

- `baseline(job, workspace, gates)`
- `verify(job, workspace, gates) -> Verdict`
- `signature(failure) -> str`
- `record_attempt(job, signature, approach, outcome)`

## 6. Dependencies

Execution Engine, Planning Engine, Context Manager, event log.

## 7. Data Flow

`finish` → `verify` → bằng chứng → Verdict → `JobResult` (khi pass), hoặc phản hồi + failure memory → lượt tiếp theo hoặc dừng.

## 8. Failure Handling

| Tình huống | Xử lý |
|---|---|
| Gate không chạy được | `inconclusive`; không tính là lỗi code |
| Test flaky | Chạy lại một lần; nếu kết quả khác nhau thì đánh dấu flaky |
| Gate chạy quá lâu | Dừng theo timeout đã cấu hình |

## 9. Security Considerations

- Lệnh gate vẫn phải đi qua Permission Gate.
- Agent không được sửa định nghĩa gate.

## 10. Implementation Considerations

- Phase 2: chỉ cần `command` và `scope`.
- Phase 5: thêm `regression` và `tests_selected`.
- Lệnh test chuẩn lấy từ cấu hình hoặc `AGENTS.md` trước; chỉ tự suy đoán khi không có.

## 11. Open Questions

OQ-07 (ánh xạ test ↔ file), OQ-12.