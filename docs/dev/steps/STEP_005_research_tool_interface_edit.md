# Step 005 – Nghiên cứu T3: giao diện tool và định dạng edit

> **Giai đoạn:** D — Evals · **Khối:** P1 — Research & Architecture · **Phân loại:** Core · **Ánh xạ:** P1-04, T3, OQ-06; [tool-system](../../architecture/tool-system.md) §4.2, §4.6; [contracts](../../design/contracts.md) §1, §3; [landscape](../../research/landscape.md) §3; ADR-034; ADR-036; ADR-038
> **Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả) · **Cập nhật:** 2026-11-30

## 1. Objective

Có `docs/research/t3-tool-interface.md` so sánh tool có cấu trúc với bash-only và các định dạng sửa code. Báo cáo đề xuất một định dạng `edit` tạm cho Phase 2, kèm đặc tả hành vi và bảng ca kiểm thử đủ để [Step 032](STEP_032_tools_operating_system.md) viết test, cùng tool cụ thể trong nhóm tool cơ bản đã chốt (ADR-005) và ứng viên `pinned_extra`. OQ-06 vẫn mở; nó được chốt bằng thử nghiệm ở [Step 061](STEP_061_edit_format_final.md).

## 2. Description

OQ-06 hỏi định dạng sửa code: search/replace, unified patch hay ghi lại toàn file; cách quyết định là nghiên cứu T3 rồi thử trên eval với ≥2 model. Phase 2 cần một định dạng tạm để hiện thực `operating_system.edit` ([tool-system](../../architecture/tool-system.md) §4.6). Định dạng thắng ở Step 061 sẽ thay định dạng tạm, nên đặc tả hành vi (khớp, nguyên tử, line ending, thông báo lỗi) phải độc lập với cú pháp càng nhiều càng tốt.

Trên Windows, phần khó thường không nằm ở cú pháp mà ở dữ liệu: CRLF, BOM, encoding khác UTF-8, `core.autocrlf`. Đặc tả phải trả lời các điểm này để tool không làm hỏng file của người dùng.

ADR-005 đã `Accepted` (2026-11-28): meta-tool cố định + nhóm tool cơ bản nạp sẵn theo chức năng: đọc/ghi/sửa file, chạy lệnh, tìm kiếm. Step này đề xuất tool cụ thể trong nhóm cơ bản; tool-system §4.6 hiện ghi `operating_system.read`, `write`, `edit`, `list_dir`, `search.grep`, `shell.run`. Step này cũng ghi ứng viên `pinned_extra` (tool nạp thêm trực tiếp cho provider có model yếu ở bước khám phá — theo dõi của ADR-005); model nào cần `pinned_extra` do [Step 008](STEP_008_research_provider_tool_calling.md) đo. Theo ADR-023, tool đọc, liệt kê và tìm kiếm mặc định bỏ qua file bí mật ([security](../../architecture/security.md) §4.5), nên đặc tả `read` và `edit` phải tính tới điều này.

**Trong phạm vi:**
- Đọc Codex (`apply_patch`), OpenHands, Aider (search/replace, udiff), SWE-agent (ACI), mini-swe-agent (bash-only).
- So sánh tool có cấu trúc với bash-only cho Shiro; bảng định dạng edit; câu hỏi Windows.
- Đề xuất định dạng `edit` tạm và tham số `read` theo dải dòng; đặc tả hành vi; bảng ca kiểm thử; tool cụ thể trong nhóm tool cơ bản; ứng viên `pinned_extra`.

**Ngoài phạm vi:**
- Chốt OQ-06: [Step 061](STEP_061_edit_format_final.md).
- Hiện thực tool: [Step 032](STEP_032_tools_operating_system.md).
- Định dạng khối JSON của chế độ gọi tool `text`: [Step 025](STEP_025_text_tool_calling.md).
- Giao thức khám phá tool: [Step 048](STEP_048_tool_discovery.md).

## 3. Tasks

1. Đọc nguồn, ghi version hoặc commit và ngày truy cập: Codex (`apply_patch` và định dạng patch, [reference-systems](../../research/reference-systems.md) §1 "Đọc ở T3"); OpenHands (tool sửa file và các lệnh xem/tạo — kiểm lại tên lệnh từ mã nguồn); Aider (search/replace block, udiff, whole file, cùng số liệu so sánh định dạng do Aider công bố); SWE-agent (ACI: lệnh xem và sửa theo cửa sổ, kiểm tra cú pháp khi sửa); mini-swe-agent (bash-only); arXiv 2609.20804 (thay đổi action space, reference-systems §3).
2. So sánh tool có cấu trúc với bash-only cho Shiro: độ chính xác, token, khả năng áp Permission Gate theo effects ([security](../../architecture/security.md) §4.2), ảnh hưởng của shell trên Windows (ADR-026: tool `shell` có `profile`, mặc định `powershell` chạy `powershell.exe` 5.1, `git_bash` tuỳ chọn; 5.1 không có `&&`/`||` và output mặc định không phải UTF-8), tương thích với chế độ `text`.
3. Lập bảng định dạng edit (search/replace một khối; nhiều khối trong một lời gọi; unified diff; patch kiểu Codex; ghi lại toàn file) × tiêu chí: tỷ lệ lỗi theo model đã công bố (ghi rõ "bên thứ ba công bố", [benchmark](../../testing/benchmark-and-metrics.md) §2); token cho một thay đổi điển hình; nhiều edit một lần; chất lượng thông báo lỗi khi không khớp; độ khó hiện thực; rủi ro với file lớn.
4. Trả lời các câu hỏi Windows: CRLF, LF và file lẫn lộn; BOM UTF-8; file không phải UTF-8 (code page Windows, UTF-16); newline cuối file; ảnh hưởng của `core.autocrlf` và `.gitattributes` tới diff; đọc theo dải dòng (đánh số dòng, dòng rất dài, file nhị phân).
5. Đề xuất định dạng `edit` tạm cho Phase 2 `[ĐỀ XUẤT]`, kèm JSON Schema 2020-12 cho tham số của `operating_system.edit` và `operating_system.read` (contracts §1).
6. Viết đặc tả hành vi theo mục 4 và bảng ≥15 ca kiểm thử theo khuôn ở mục 4, để Step 032 chuyển thẳng thành test.
7. Đề xuất tool cụ thể cho nhóm tool cơ bản nạp sẵn: phủ đủ các chức năng ADR-005 đã chốt (đọc, ghi, sửa file, chạy lệnh, tìm kiếm), số tool ít nhất đủ dùng; tool ngoài các chức năng này (ví dụ `list_dir`) phải có lý do. Mỗi tool kèm tần suất dùng quan sát được ở các hệ thống tham chiếu; so với danh sách ở tool-system §4.6. Liệt kê riêng ứng viên `pinned_extra` (ví dụ `git.status`, `search.find_files`), đối chiếu với số đo khám phá tool của Step 008 nếu đã có; [Step 048](STEP_048_tool_discovery.md) dùng danh sách này.
8. Mã lỗi: dùng bộ mã chuẩn của contracts §3 (`invalid_arguments`, `execution_failed`…) với chi tiết trong `error.hint`. Nếu cần mã riêng (ví dụ cho "không khớp" và "khớp nhiều chỗ"), ghi `[ĐỀ XUẤT]` để [Step 010](STEP_010_contracts_v1_config_format.md) xem xét trong contracts v1.
9. Ghi vào dòng OQ-06 của [open-questions.md](../../open-questions.md): "Đề xuất tạm: … — xem t3-tool-interface.md; chốt ở Step 061". Không đóng OQ-06. Nếu đề xuất khác tool-system §4.6, ghi `[ĐỀ XUẤT]` trong tool-system.md, không đổi quyết định.
10. Theo ADR-034, đưa hai định dạng sửa file của DeepSeek Harness vào danh sách so sánh: `edit` (`old_string` phải khớp đúng một lần, `replace_all` tuỳ chọn) và `apply_patch` (khối `*** Begin Patch` … `*** End Patch` với các mục Add/Update/Delete File và hunk `@@`).
11. Theo ADR-038: thêm vào phạm vi so sánh phương án chọn định dạng `edit` theo provider hoặc họ model (ví dụ định dạng patch cho model quen patch, `old_string` cho model khác), như OpenCode làm ở `core/src/tool/model-policy.ts`.

## 4. Technical Requirements

**Đặc tả hành vi bắt buộc của `edit`:**
- Khớp duy nhất: đoạn cần thay phải khớp đúng một lần. 0 lần hoặc >1 lần → lỗi, không ghi gì.
- Nhiều edit trong một lời gọi là nguyên tử: kiểm tra mọi edit trên bộ nhớ trước; một edit lỗi thì không ghi gì. Quy định rõ edit sau áp trên nội dung đã sửa bởi edit trước hay trên nội dung gốc, và xử lý khi hai edit chồng lấn.
- Giữ line ending: phát hiện kiểu xuống dòng của file và chuẩn hoá đoạn thay thế theo kiểu đó. File lẫn lộn CRLF/LF: quy định rõ hành vi.
- Giữ BOM và encoding. File không đọc được bằng encoding hỗ trợ → lỗi, không ghi.
- Thông báo lỗi có vị trí ứng viên: 0 khớp → trả các vị trí gần giống nhất (số dòng + trích đoạn ngắn); >1 khớp → trả số dòng của mọi vị trí khớp.
- Ghi nguyên tử (file tạm + `os.replace`), không đổi thuộc tính file. Newline cuối file giữ nguyên trạng thái ban đầu.

**`read` theo dải dòng:** dòng đánh số từ 1; tham số `start_line`, `end_line`; giới hạn số ký tự trả về; cờ `truncated`; phát hiện file nhị phân và trả lỗi thay vì nội dung.

**File bí mật (ADR-023, security §4.5):** `read` không trả nội dung của file khớp danh sách mẫu bí mật; trả lỗi có cấu trúc kèm `hint` về cách mở ngoại lệ. `edit` trên file như vậy không được đưa trích đoạn nội dung vào thông báo lỗi (vị trí ứng viên chỉ gồm số dòng) `[ĐỀ XUẤT]`.

**Khuôn bảng ca kiểm thử** (byte viết dạng escape; mỗi dòng có đúng một kết quả mong đợi):

| # | Nội dung file | Tham số `edit` | Kết quả mong đợi |
|---|---|---|---|
| E01 | `a\r\nb\r\n` | thay `b` bằng `c\nd` | `a\r\nc\r\nd\r\n` (giữ CRLF) |
| E02 | `x\nx\n` | thay `x` bằng `y` | lỗi; `hint` liệt kê dòng 1 và 2; file không đổi |

**Bảo mật:**
- Mọi đường dẫn đi qua workspace API ([Step 029](STEP_029_workspace_path_checkpoint.md)); `edit` có effects `write`.
- Đặc tả không cho phép edit tạo file ngoài `workspace_root` hoặc đi theo symlink ra ngoài.

**Giới hạn:**
- Ghi giới hạn đề xuất cho kích thước file được sửa và độ dài đoạn thay; vượt giới hạn → lỗi có `hint` hướng dẫn dùng `write`.

## 5. Dependencies

**Step phụ thuộc:** Không có.

**Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả).

**Quyết định cần có:** Không có. Đầu vào đã có: ADR-005 `Accepted` (chức năng của nhóm tool cơ bản), ADR-023 (bỏ qua file bí mật), ADR-026 (`powershell.exe` 5.1 mặc định, Git Bash tuỳ chọn), nên Task 2 so sánh cho cả hai profile.

**Công cụ / môi trường:** mạng để đọc nguồn; Windows để tạo file mẫu CRLF/BOM thật khi kiểm bảng ca.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Tài liệu | `docs/research/t3-tool-interface.md` | So sánh 5 hệ thống, bảng định dạng edit, câu hỏi Windows, đề xuất định dạng tạm, đặc tả hành vi, bảng ca kiểm thử, tool pinned ban đầu |
| Tài liệu | `docs/open-questions.md` | Dòng OQ-06 trỏ tới đề xuất; OQ-06 vẫn mở |
| Tài liệu | `docs/architecture/tool-system.md` | Ghi chú `[ĐỀ XUẤT]` nếu đề xuất khác §4.6 |

## 7. Acceptance Criteria

- [ ] AC1. Báo cáo có mục cho đủ 5 hệ thống (Codex, OpenHands, Aider, SWE-agent, mini-swe-agent), mỗi mục có nguồn và ngày truy cập.
- [ ] AC2. Bảng định dạng edit có ≥5 định dạng × ≥6 tiêu chí; mọi số liệu bên thứ ba có nguồn.
- [ ] AC3. Đề xuất định dạng tạm có JSON Schema tham số cho `edit` và `read`.
- [ ] AC4. Đặc tả hành vi phủ đủ: khớp duy nhất, 0 khớp, nhiều khớp, nhiều edit nguyên tử, edit chồng lấn, CRLF, LF, file lẫn lộn, BOM, file không phải UTF-8, newline cuối file.
- [ ] AC5. Bảng ca kiểm thử có ≥15 dòng, mỗi dòng có đúng một kết quả mong đợi xác định (nội dung mới hoặc lỗi + điều kiện file không đổi).
- [ ] AC6. Có danh sách tool cụ thể cho nhóm tool cơ bản, phủ đủ 5 chức năng của ADR-005 (đọc, ghi, sửa file, chạy lệnh, tìm kiếm), mỗi tool có lý do; có danh sách ứng viên `pinned_extra` riêng.
- [ ] AC7. Dòng OQ-06 trong open-questions.md trỏ tới đề xuất và ghi "chốt ở Step 061"; dòng này không có "**Đã chốt**".
- [ ] AC8. Đặc tả có hành vi của `read` và `edit` với file khớp mẫu bí mật, và bảng ca kiểm thử có ít nhất một ca cho mỗi tool này.
- [ ] AC9. Báo cáo T3 có số đo (tỷ lệ áp dụng thành công, token, số lần thử lại) cho `edit` kiểu khớp đúng một lần và `apply_patch`, bên cạnh các phương án khác (ADR-034).
- [ ] AC10. Báo cáo T3 có mục đánh giá việc chọn định dạng theo provider và nêu ứng viên đưa vào thử nghiệm của Step 061 (ADR-038).

## 8. Testing

- **Unit / Integration:** Không áp dụng (Step nghiên cứu). Bảng ca kiểm thử là đầu vào cho test của Step 032.
- **Lệnh:** `git grep -n "OQ-06" -- docs/open-questions.md` → dòng OQ-06 có tham chiếu tới `t3-tool-interface.md`.
- **Kiểm tra thủ công:** với các ca CRLF, BOM và file lẫn lộn, tạo file mẫu thật trên Windows (ví dụ `[IO.File]::WriteAllBytes`) và kiểm byte bằng `Format-Hex`, xác nhận nội dung ghi trong bảng đúng với file thật.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 10 và AC9 (thêm `edit` khớp đúng một lần và `apply_patch` vào so sánh) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn D, khối P1 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 11 và AC10 (định dạng edit theo provider) |
