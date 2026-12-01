# Tài liệu phát triển Shiro Harness (`docs/dev/`)

> Cập nhật 2026-11-30 · Áp dụng cho toàn bộ quá trình đưa Shiro từ trạng thái hiện tại (tài liệu planning 0.1 + khung code) tới bản phát hành v1.0.

Thư mục này là **bản đồ điều hướng triển khai**. Kiến trúc nằm ở các thư mục khác của `docs/`; ở đây chỉ trả lời: *làm gì, theo thứ tự nào, khi nào là xong, đã xong tới đâu*.

## 1. Thành phần

| File | Nội dung | Khi nào dùng |
|---|---|---|
| [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) | Hiện trạng dự án và danh sách toàn bộ Step theo thứ tự triển khai | Xem bức tranh tổng, chọn Step tiếp theo |
| [PHASES.md](PHASES.md) | 5 giai đoạn A–E, mục tiêu, điều kiện kết thúc giai đoạn và Step kiểm tra | Lập kế hoạch theo giai đoạn, nghiệm thu milestone |
| [DEPENDENCIES.md](DEPENDENCIES.md) | Phụ thuộc kỹ thuật, cổng giai đoạn, quyết định (OQ) ↔ Step, đường găng, sơ đồ Mermaid | Trước khi bắt đầu một Step; khi muốn làm song song |
| [PROGRESS.md](PROGRESS.md) | Trạng thái từng Step, Step sẵn sàng, nhật ký thay đổi | Hằng ngày |
| [ISSUES.md](ISSUES.md) | Vấn đề phát hiện khi lập kế hoạch và phương án đề xuất | Trước khi làm Step bị ảnh hưởng; khi chủ dự án ra quyết định |
| [steps/](steps/) | Một file cho mỗi Step (`STEP_XXX_<tên>.md`) theo [template](steps/_TEMPLATE.md) | Khi triển khai Step |

## 2. Quy trình làm một Step

1. **Chọn Step.** Lấy từ [PROGRESS.md](PROGRESS.md) §3 "Sẵn sàng bắt đầu": mọi Step phụ thuộc đã `COMPLETED` và cổng giai đoạn đã mở.
2. **Đọc.** File Step, các tài liệu kiến trúc ở dòng "Ánh xạ", ADR/OQ liên quan, và [ISSUES.md](ISSUES.md) nếu Step được nhắc tới.
3. **Bắt đầu.** Đổi Status sang `IN_PROGRESS` trong file Step và PROGRESS.md.
4. **Làm.** Theo mục 3 (Tasks), đáp ứng mục 4 (Technical Requirements). Test viết cùng lúc với code.
5. **Kiểm chứng.** Chạy mục 8 (Testing). Mỗi tiêu chí ở mục 7 phải có bằng chứng.
6. **Đóng.** Đổi Status sang `COMPLETED`, ghi bằng chứng (commit, lệnh đã chạy và kết quả, đường dẫn báo cáo), thêm dòng nhật ký ở file Step và PROGRESS.md.
7. **Cập nhật tài liệu.** Nếu hành vi khác tài liệu kiến trúc: sửa tài liệu trong cùng thay đổi. Nếu cần đổi quyết định hoặc contract: viết ADR trước (quy tắc của [docs/README.md](../README.md)).

## 3. Trạng thái

| Trạng thái | Ý nghĩa | Bắt buộc ghi |
|---|---|---|
| `NOT_STARTED` | Chưa làm. Mặc định của mọi Step mới | — |
| `IN_PROGRESS` | Đang làm, hoặc đã xong một phần có bằng chứng | Phần đã xong và bằng chứng |
| `BLOCKED` | Không thể làm vì một trở ngại **ngoài** đồ thị phụ thuộc (quyết định bị treo, phạm vi bị ADR giới hạn, thiếu môi trường) | Lý do và điều kiện gỡ |
| `COMPLETED` | Mọi tiêu chí ở mục 7 đã đạt | Bằng chứng kiểm chứng được cho từng tiêu chí |

- Step chỉ đang chờ Step khác là `NOT_STARTED`, không phải `BLOCKED`.
- Không đánh dấu `COMPLETED` khi chưa có bằng chứng. Nếu sau này phát hiện một tiêu chí không còn đúng: đưa về `IN_PROGRESS` và ghi lý do.
- Bằng chứng tối thiểu: hash commit, lệnh kiểm tra và kết quả (ví dụ `python -m pytest python/tests/unit/runtime -q` → `42 passed`), hoặc đường dẫn báo cáo.

## 4. Phân loại năng lực

| Nhãn | Ý nghĩa |
|---|---|
| **Core** | Bắt buộc để agent hoạt động, hoặc để đáp ứng ở mức tối thiểu một yêu cầu đã thống nhất (ví dụ tool là plugin — ADR-004) |
| **Important** | Nâng năng lực rõ rệt; thiếu thì agent vẫn chạy nhưng kém hơn |
| **Advanced** | Năng lực nâng cao, làm sau khi nền tảng đã vững. Một số vẫn là yêu cầu đã thống nhất (đa tác nhân — ADR-009), nên Advanced không có nghĩa là tuỳ chọn |

## 5. Giai đoạn, cổng và phụ thuộc

- Thứ tự triển khai theo 5 giai đoạn A–E của [roadmap](../planning/roadmap.md) (ADR-036). Mỗi giai đoạn kết thúc bằng một Step kiểm điều kiện kèm demo: A — 042, B — 094, C — 043, D — 045, E — 091.
- Phase P1–P7 cũ giữ làm "khối" chức năng (dòng "Khối" ở đầu file Step). Trong giai đoạn E, Step của mỗi khối chờ mốc của khối trước: 057 (P3), 064 (P4), 071 (P5), 083 (P6).
- Step có dòng "Cổng giai đoạn" trỏ tới Step kết thúc giai đoạn trước (hoặc mốc khối trước trong E). Step của giai đoạn A và Step nghiên cứu không cần cổng.
- Chủ dự án có thể cho làm sớm một Step khi mọi phụ thuộc kỹ thuật đã xong. Khi đó ghi rõ quyết định này vào nhật ký của Step (đã có tiền lệ: Step 014).
- Step phụ thuộc Step 002 (hoặc 013) chỉ vì một số OQ có thể bắt đầu khi chính các OQ đó đã đóng, không cần chờ cả Step 002 xong ([DEPENDENCIES.md](DEPENDENCIES.md) §1, §5). Ghi vào nhật ký của Step.
- Mọi phụ thuộc của một Step nằm ở giai đoạn trước, hoặc cùng giai đoạn và đứng trước trong thứ tự triển khai (DEVELOPMENT_PLAN.md §4). Số Step không còn là thứ tự triển khai.
- Trong một giai đoạn, khi nhiều Step cùng sẵn sàng, Step trong danh sách ưu tiên làm trước, còn lại theo số. Giai đoạn A ưu tiên nhánh provider: 095, 020, 021, 022, 023, 026 (ADR-039).

## 6. Thêm, tách hoặc bỏ Step

- **Không đánh số lại** Step đã có: các file khác tham chiếu theo số.
- Step mới lấy số kế tiếp chưa dùng (sau 094 là 095); vị trí trong thứ tự triển khai do giai đoạn và phụ thuộc quyết định. Ghi lý do trong nhật ký của Step và trong ADR hoặc ISSUES.md nếu đổi phạm vi.
- Step bị bỏ: giữ file, đổi tiêu đề thành `[ĐÃ BỎ]`, ghi lý do và Step thay thế (nếu có).
- Mọi thay đổi phụ thuộc phải sửa đồng thời file Step, DEVELOPMENT_PLAN.md, DEPENDENCIES.md và PROGRESS.md (Step 015 sẽ kiểm tự động).

## 7. Quy tắc chung khi triển khai

- **Kiến trúc:** không đổi kiến trúc hoặc quyết định đã thống nhất trong Step. Chỗ ghi `[ĐỀ XUẤT]` phải được chấp nhận (hoặc có ADR) trước khi coi là chốt.
- **ADR mới:** lấy số kế tiếp còn trống trong [decisions.md](../design/decisions.md) tại thời điểm viết. Step không đặt trước số ADR.
- **Dependency:** mỗi gói mới phải ghim version và hash, kèm một dòng lý do (ADR-019).
- **Phạm vi:** chỉ Windows và HTTP API (ADR-022). Không thêm code vào `python/interfaces/cli/` và `python/platforms/posix/`; hai thư mục này chỉ có `README.md`.
- **Đường dẫn và lệnh (ADR-030):** đường dẫn trong tài liệu tính từ gốc repo (`python/core/…`, `python/tests/…`, `docs/…`). Lệnh chạy ở gốc repo bằng Python của `python/.venv`, ví dụ `python -m pytest python/tests/unit -q`, `ruff check .`. Tên module viết theo tên import (`shiro.core`). Package con mới phải thêm vào `packages` trong `python/pyproject.toml`.
- **Kiểm thử:** unit và contract test không gọi API thật. Test cần model thật đánh dấu `@pytest.mark.live` và bị bỏ qua mặc định.
- **Bảo mật:** không đưa secret vào code, fixture, log, event hay tài liệu.
- **Ngôn ngữ:** tài liệu bằng tiếng Việt, thuật ngữ kỹ thuật giữ tiếng Anh như phần còn lại của `docs/`.
- **Báo cáo:** báo cáo cho người đọc (baseline, milestone M1–M7, so sánh thử nghiệm) đặt ở `docs/testing/reports/<tên>.md`; kết quả máy sinh ra của eval runner đặt ở `python/bench/results/`. Báo cáo không chứa code nội bộ của task eval ([ISSUES I-12](ISSUES.md#i-12)).

## 8. Quy chuẩn một file Step

Mỗi file Step có phần đầu (Giai đoạn, Khối, Phân loại, Ánh xạ, Cổng giai đoạn) và đúng 9 mục theo thứ tự:

1. **Objective**: kết quả cần đạt.
2. **Description**: bối cảnh, phạm vi trong/ngoài, cách tiếp cận.
3. **Tasks**: danh sách việc đánh số, đủ rõ để một AI coding agent làm mà không phải đoán.
4. **Technical Requirements**: interface, contract, hành vi, xử lý lỗi, bảo mật, giới hạn.
5. **Dependencies**: Step phụ thuộc, cổng giai đoạn, quyết định cần có.
6. **Expected Deliverables**: module, file, test, tài liệu.
7. **Acceptance Criteria**: điều kiện kiểm chứng được (lệnh, con số, file, hành vi quan sát được). Không dùng tiêu chí kiểu "hoạt động tốt".
8. **Testing**: cách kiểm thử và lệnh chạy.
9. **Status**: trạng thái, bằng chứng, nhật ký.

Mẫu: [steps/_TEMPLATE.md](steps/_TEMPLATE.md). Step mẫu đã viết đầy đủ: [Step 019](steps/STEP_019_session_store.md).
