# Benchmark & chỉ số chất lượng

> Draft 0.1 · 2026-11-28 · Liên quan: ADR-018

## 1. Purpose

Đo năng lực của Shiro, so sánh với các agent khác và với chính các phiên bản trước, làm căn cứ cho quyết định thiết kế và điều kiện chuyển phase.

## 2. Nguyên tắc

- Tách bạch số liệu do bên thứ ba công bố với số liệu tự đo. Không suy diễn số liệu.
- Mỗi phép so sánh phải dùng cùng model, cùng ngân sách, cùng tập task, và chạy nhiều lần.
- Eval nội bộ là thước đo chính. Benchmark công khai chỉ dùng để tham khảo.

## 3. Benchmark công khai (tình trạng 11/2026)

| Benchmark | Dùng cho | Lưu ý |
|---|---|---|
| SWE-bench Verified | Tham khảo lịch sử | OpenAI đã ngừng báo cáo vì dữ liệu bị nhiễm vào tập huấn luyện |
| SWE-bench Pro | Tham khảo | Epoch AI đánh giá "Flawed"; audit ước tính khoảng 30% task bị hỏng |
| SWE-bench Bash Only | So sánh model trong scaffold tối giản (mini-swe-agent) | Hữu ích để chọn model |
| Terminal-Bench 2.0 | Tác vụ terminal thực tế, 89 task | Chạy qua Harbor, có hỗ trợ sẵn nhiều agent. Dùng ở Phase 7 |

Nguồn: `research/reference-systems.md` §2.

## 4. Eval nội bộ

| Hạng mục | Nội dung |
|---|---|
| Quy mô | v0: 20–30 task (Phase 1). v1: từ 50 task trở lên (Phase 7) |
| Nguồn task | Bug, feature, refactor thật từ repo nội bộ, theo stack MVP: C#/.NET, PL/SQL Oracle, Python (ADR-027) |
| Mỗi task gồm | Snapshot repo, mô tả công việc, test kiểm chứng (ẩn với agent), tiêu chí, nhãn (stack, loại, độ khó, song song hoá được hay không) |
| Phân loại | Sửa bug, feature nhỏ, refactor, viết test, thay đổi nhiều file, tác vụ dài, database (PL/SQL, PostgreSQL), câu hỏi định vị code |
| Định dạng | Format task của Harbor `[ĐỀ XUẤT]`, để chạy được cả các agent khác |
| Chống nhiễm dữ liệu | Lấy task từ repo không công khai; giữ riêng một tập held-out |
| Baseline | mini-swe-agent với cùng model. Có thể thêm một agent thương mại nếu người dùng cho phép gửi code tới provider đó (ADR-023) |

## 5. Chỉ số

| Chỉ số | Định nghĩa |
|---|---|
| Task success rate | Tỷ lệ task có test ẩn pass. **Đây là chỉ số chính** |
| Test pass rate | Tỷ lệ test ẩn pass trung bình (tính điểm từng phần) |
| Regression rate | Tỷ lệ task làm hỏng test vốn đang pass |
| False completion rate | Tỷ lệ task agent báo xong nhưng test ẩn fail. **Mục tiêu bằng 0** |
| Scope violation rate | Tỷ lệ task sửa file ngoài phạm vi hoặc không liên quan |
| Repository understanding | Tỷ lệ trả lời đúng trên bộ câu hỏi định vị file/symbol |
| Time to completion | Thời gian thực, trung vị và p90 |
| Token consumption | Token input/output/cache cho mỗi task |
| Cache hit rate | `cache_read / input`, với `input` đã gồm phần đọc từ cache (`architecture/model-provider.md` §4.2) |
| Cost per successful task | Tổng chi phí chia cho số task thành công |
| Human intervention rate | Số lần hỏi, phê duyệt hoặc escalate trên mỗi task |
| Tool selection accuracy | Tỷ lệ chọn đúng tool trong bộ test chọn tool |
| Tool call error rate | Tỷ lệ tool call sai schema hoặc gọi tool không tồn tại |
| Repeated-fix rate | Tỷ lệ lần thử lặp lại một cách sửa đã thất bại |
| No-progress stop accuracy | Tỷ lệ các lần dừng vì "không tiến triển" là đúng |
| Code quality | Điểm checklist: lint, quy ước, độ phức tạp. Chỉ là chỉ số phụ |

## 6. Giao thức chạy

- Mỗi cấu hình chạy ít nhất 3 lần; báo cáo trung bình kèm khoảng dao động.
- Ghi đầy đủ cấu hình: commit Shiro, model, version registry, ngân sách, chế độ tự chủ, OS.
- Lịch chạy:
  - Thay đổi harness: chạy smoke.
  - Đạt milestone: chạy toàn bộ eval.
- Báo cáo phải tách hai cột "tự đo" và "bên thứ ba công bố".

## 7. So sánh các cấp điều phối

Chạy cấp 0, 1 và 2 trên cùng tập task song song hoá được, so sánh tỷ lệ thành công, chi phí và thời gian. Kết quả này là căn cứ để quyết định có bật đa tác nhân làm mặc định hay không (Phase 6).

## 8. Open Questions

- OQ-12. (OQ-05 đã đóng bằng ADR-027.)
- Ngưỡng mục tiêu cho từng phase sẽ được đặt sau baseline (P1-11).