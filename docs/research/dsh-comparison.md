# So sánh với DeepSeek Harness

> Cập nhật 2026-11-30. Nguồn: tài liệu trong repo [deepseek-ai/deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) nhánh `master` (`docs/architecture.md`, `docs/agent-lifecycle.md`, `docs/tool-execution-pipeline.md`, `docs/tool-catalog.md`, `docs/api-gateway.md`, `docs/testing.md`, `SAFETY.md` và các trang trong `docs/subsystems/`). Chưa đọc code của dsh; mọi nhận xét về dsh dựa trên tài liệu của dự án đó. Quyết định tiếp thu: [ADR-034](../design/decisions.md).

## 1. Tổng quan

| | DeepSeek Harness (dsh) | Shiro Harness |
|---|---|---|
| Quy mô | Khoảng 30.000 commit, 95% TypeScript, khoảng 75 subsystem | Đang ở giai đoạn kế hoạch, Python |
| Kiến trúc | Mọi thứ là plugin trên framework Cordis, kể cả vòng lặp agent, model adapter, session log | Lõi nhỏ tự viết; tool, skill, team là plugin (ADR-001, ADR-004) |
| Giao diện | Web UI, Desktop, SDK (TypeScript, Python), ACP, kênh chat, webhook, lịch chạy | HTTP API (ADR-022) |
| Nền tảng | Linux, macOS, Windows; sandbox riêng từng OS | Windows trước, các OS khác dự trù (ADR-022) |
| Mức sẵn sàng | Developer preview, tự ghi là chưa audit bảo mật, khuyên chạy trong VM | Chưa có code |

## 2. Điểm mạnh của dsh

- **Session log:** request được ghi vào log trước khi gửi, nên dựng lại được từ log; lần gọi model thất bại lưu riêng (`assistant/attempt`); crash không cắt log mà ghi thêm event đóng `interrupted`; có version định dạng, migration theo thế hệ file bất biến, event lạ có cờ `ignorable` thì bỏ qua, không thì từ chối đọc.
- **Hàng đợi tin:** `followup` (lượt sau), `steer` (ranh giới bước kế tiếp), `inject` (thêm context, không đánh thức).
- **Nén context:** bản tóm tắt thay một đoạn trong phần model nhìn thấy, bản gốc vẫn trong log; cắt output tool trước khi tóm tắt; nén khi gần đầy và khi provider báo tràn context; output lớn được lưu ra file và thay bằng đầu/cuối kèm địa chỉ.
- **Pipeline tool:** hook không sửa tham số; các bước kiểm tra phía sau chỉ được từ chối thêm; timeout của tool không gửi cho model; chạy song song khi tool khai an toàn; tuỳ chọn bắt buộc đọc trước khi sửa (tắt mặc định).
- **Lớp model:** bộ mã lỗi chuẩn (`CONTEXT_WINDOW_EXCEEDED`, `EMPTY_RESPONSE`, `TIMEOUT`…), timeout khi stream đứng im (mặc định 5 phút), usage tách input chưa cache, đọc cache, ghi cache.
- **Sandbox:** backend theo OS (bwrap/Landlock, Seatbelt, restricted token với ACL trên Windows); báo mức `full`/`partial`; thiếu backend thì báo lỗi, không chạy lọt.
- **Đa tác nhân:** agent con có thể là agent của sản phẩm khác (Claude Code, Codex, qua ACP); kết quả ép theo schema; bảng task có revision (compare-and-set).
- **Test:** ưu tiên thành phần thật, chỉ giả LLM, mạng và đồng hồ; kiểm lại thực tế sau test; replay session đã ghi không cần key.

## 3. Điểm yếu của dsh so với nhu cầu của Shiro

- Rất lớn và phức tạp; mô hình Cordis cần thời gian học, khó cho team nhỏ làm chủ.
- Chưa audit bảo mật; tài liệu hầu như không nói về chống prompt injection.
- Plan mode chỉ là hướng dẫn cho model; chính sách đọc trước khi sửa tắt mặc định.
- Route DeepSeek gửi phần cuối session log (tới 8 MiB) về DeepSeek, bật mặc định.
- Không công bố benchmark; không có bước kiểm chứng task hoàn thành, chỉ ghi file đã đổi.
- Webhook không có hàng đợi, retry hay chống trùng.

## 4. Điểm Shiro đang mạnh hơn

- Bảo mật cụ thể: bỏ qua file bí mật, Redactor cho mọi output, Gate hỏi lại khi lệnh nhắc tới file bí mật, phân loại `destructive`, không đọc cấu hình từ repo đích (ADR-023, ADR-025).
- `plan` do Gate thực thi, không chỉ là hướng dẫn (ADR-028).
- Hoàn thành phải có bằng chứng (ADR-017); eval nội bộ, baseline và ngưỡng chuyển phase (ADR-018).
- Workflow khai báo, runtime thực thi điều kiện dừng (ADR-014); gate khi merge kết quả worker.
- Chế độ gọi tool bằng văn bản cho model local gọi tool kém (Step 025).

## 5. Kết luận

Cơ chế được tiếp thu, cơ chế không tiếp thu và cơ chế hoãn: xem ADR-034.
