# Chiến lược kiểm thử codebase Shiro Harness

> Draft 0.1 · 2026-11-28
> Tài liệu này nói về kiểm thử chính phần mềm Shiro.
> - Đo năng lực của agent: `benchmark-and-metrics.md`.
> - Kiểm chứng trong lúc agent chạy: `architecture/evaluation-engine.md`.

## 1. Purpose

- Kiểm thử được phần lõi tất định mà không cần gọi model thật.
- Kiểm tra plugin phát triển độc lập có tuân thủ hợp đồng trước khi được nạp.
- Phát hiện lỗi hồi quy của harness trước khi chạy eval tốn tiền.

## 2. Scope

- **Trong phạm vi:** unit, contract, adapter, scripted-agent, replay, integration, HTTP API, security, smoke eval.
- **Ngoài phạm vi:** benchmark năng lực (xem tài liệu riêng).

## 3. Các tầng kiểm thử `[ĐỀ XUẤT]`

| Tầng | Đối tượng | Kỹ thuật | Chạy khi |
|---|---|---|---|
| Unit | Permission Gate, scheduler, budget, chữ ký lỗi, validate artifact, phân giải đường dẫn, redaction | Bảng tình huống; property-based cho đường dẫn và DAG | Mỗi commit |
| Contract | Manifest (tool/team/skill/workflow), ToolResult, event schema | Validate bằng JSON Schema | Mỗi commit |
| Adapter | Provider adapter | Record/replay fixture; chuyển đổi canonical ↔ provider; chuẩn hoá lỗi | Mỗi commit (replay); gọi API thật định kỳ, số lượng ít |
| Mô phỏng | Adapter và transport thật, tới e2e qua HTTP API | Server OpenAI giả trên loopback trả theo kịch bản: stream, tool call, 429, 500, đứt kết nối (ADR-038) | Mỗi commit |
| Scripted-agent | Agent Core + Runtime + tool | Provider giả trả chuỗi phản hồi định sẵn | Mỗi commit |
| Replay | Event log | Phát lại log thật, trạng thái tái dựng phải khớp | Mỗi commit |
| Integration | Execution Engine với git, worktree, process trên Windows | Dùng repo mẫu tạm | Mỗi PR |
| HTTP API | Endpoint, stream event, luồng phê duyệt, resume | Gọi API thật trên Runtime chạy với provider giả | Mỗi PR |
| Security | Path traversal, symlink, lệnh phá huỷ, redaction, prompt injection mẫu, gọi HTTP API thiếu hoặc sai token, `Origin`/`Host` sai, process do agent chạy tìm cách lấy token, đọc file bí mật bằng tool hoặc bằng lệnh shell | Bộ tình huống tấn công | Mỗi PR |
| Smoke eval | 5–10 task nhỏ chạy với model thật | Xem `benchmark-and-metrics.md` | Hằng ngày hoặc trước release |

## 4. Provider giả (scripted model)

- Một script mô tả lần lượt các phản hồi: tool call hoặc `finish`, kèm assertion trên từng request nhận được.
- Các assertion bắt buộc:
  - Danh sách tool gửi tới provider không đổi giữa các lượt (ADR-005).
  - L0–L3 không bị mất sau khi nén context.
  - Job brief luôn có mặt trong request.
- Dùng để kiểm thử: điều kiện dừng, xử lý tool call sai, luồng phê duyệt, resume.

## 5. Conformance cho plugin

Mọi tool group phải qua bộ kiểm tra sau trước khi được nạp:

1. Manifest hợp lệ; `summary` không quá 120 ký tự; JSON Schema hợp lệ.
2. Mỗi tool có ít nhất một ví dụ gọi kèm kết quả mong đợi.
3. Kiểm tra effects: chạy tool trong workspace tạm. Nếu tool khai báo `read` mà lại ghi file hoặc chạy process thì fail.
4. Lỗi được trả về dưới dạng `ToolResult` có cấu trúc, không ném exception ra ngoài.
5. Test chọn tool: 20–30 yêu cầu bằng ngôn ngữ tự nhiên, mỗi yêu cầu có đáp án là tool đúng. Chạy với model thật, định kỳ.

## 6. Bất biến phải luôn được kiểm thử

- Danh sách tool không đổi trong suốt phiên.
- Quyền của job con không vượt quá job cha.
- Không có thao tác ghi nào ra ngoài `workspace_root`.
- Mọi job đều kết thúc ở một trạng thái cuối, trong giới hạn đã đặt.
- Không bao giờ có `pass` khi thiếu bằng chứng thực thi.
- Secrets không xuất hiện trong event log hay context.
- Kiểm lại thực tế sau mỗi test e2e: chạy lại lệnh kiểm chứng, đọc lại file đích, file không liên quan giữ nguyên từng byte `[THỐNG NHẤT · ADR-034]`.
- Có bộ replay từ session đã ghi, chạy không cần key, cho kết quả giống lần ghi `[THỐNG NHẤT · ADR-034]`.

## 7. Môi trường

- OS mục tiêu hiện tại là Windows (ADR-022), nên CI phải có runner Windows. Chưa cần runner Linux/macOS cho tới khi mở lại phạm vi đa nền tảng.
- Unit test và contract test không gọi API thật. Key thật chỉ dùng trong job eval riêng.

## 8. Open Questions

- Công cụ đã chọn ở P2-01, theo ADR-019: `pytest` (test runner) và `ruff` (lint + format). Version, hash và lý do nằm trong `python/requirements-dev.txt`. Thêm công cụ khác (coverage, property-based testing…) cần ghi lý do tương tự.
- OQ-04 đã đóng bằng ADR-026: test tích hợp chạy với `powershell.exe` 5.1 có sẵn trên runner Windows.