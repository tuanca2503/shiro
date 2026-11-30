# Step 006 – Nghiên cứu T4: context và repo lớn

> **Giai đoạn:** E — Nâng cao · **Khối:** P1 — Research & Architecture · **Phân loại:** Core · **Ánh xạ:** P1-05, T4, OQ-07, OQ-24; ADR-027; [context-and-memory](../../architecture/context-and-memory.md) §4.3, §4.4; [tool-system](../../architecture/tool-system.md) §4.6 (`code_intel`); ADR-036
> **Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả) · **Cập nhật:** 2026-11-30

## 1. Objective

Có `docs/research/t4-context-large-repo.md` so sánh bốn cách hiểu repo lớn (repo map, LSP, index/embedding, chỉ grep) cho ba stack đã chốt ở ADR-027 (C#/.NET, PL/SQL Oracle, Python), kèm dependency cụ thể trên Windows và chi phí token đo được; so sánh các cách nén context. Báo cáo đưa ra đề xuất cho OQ-07, đầu vào cho OQ-24, và khuyến nghị rõ cho [Step 060](STEP_060_context_compaction.md) và [Step 062](STEP_062_code_intel.md), mỗi khuyến nghị kèm cách đo sẽ dùng.

## 2. Description

MVP ở Phase 2 chỉ dùng cây thư mục có giới hạn độ sâu, `search.grep` và đọc file theo dải dòng ([context-and-memory](../../architecture/context-and-memory.md) §4.4). Sau MVP, repo map hoặc LSP được chọn theo kết quả T4 (OQ-07) và hiện thực ở tool group `code_intel` (Step 062). Nén lịch sử (§4.3) giữ nguyên L0–L3, thay các lượt cũ trong L5 bằng bản tóm tắt có cấu trúc đặt vào L4, do runtime kích hoạt một cách tất định; model tóm tắt là OQ-24; phương án thay thế là handoff sang job tiếp nối.

Lựa chọn phụ thuộc stack: grammar tree-sitter và LSP server khác nhau giữa C#, PL/SQL hay Python. Stack đã chốt ở ADR-027 ([Step 002](STEP_002_owner_decisions.md)): C#/.NET, PL/SQL Oracle (stack đặc thù của team) và Python; PostgreSQL, React/RN, C++ hoãn lại. Theo ADR-023, người dùng chọn provider nào nhận code, và tool mặc định bỏ qua file bí mật; prototype đo cũng phải theo hai quy tắc này. Trên máy dev chưa có ripgrep ([ISSUES I-07](../ISSUES.md#i-07)), nên số đo grep phải có cả trường hợp không có `rg`.

**Trong phạm vi:**
- Đọc Aider repo map (tree-sitter + xếp hạng), Claude Code, Codex, OpenHands condenser, OpenCode.
- So sánh repo map / LSP / index-embedding / chỉ grep theo stack, kèm dependency và chi phí token; đo trên repo thật được phép.
- So sánh tóm tắt có cấu trúc với handoff; model tóm tắt (OQ-24).
- Đề xuất OQ-07, đầu vào OQ-24, khuyến nghị cho Step 060 và Step 062.

**Ngoài phạm vi:**
- Chốt OQ-07 và hiện thực `code_intel`: [Step 062](STEP_062_code_intel.md).
- Chốt OQ-24 và hiện thực nén: [Step 060](STEP_060_context_compaction.md).
- Context Manager v0 (các tầng, cắt output): [Step 036](STEP_036_context_manager_v0.md).

## 3. Tasks

1. Đọc ADR-027 (stack MVP: C#/.NET, PL/SQL Oracle, Python). Cùng chủ dự án chọn 1–2 repo nội bộ cho mỗi stack làm đối tượng đo; ghi kích thước (số file, LOC theo ngôn ngữ), không chép code vào báo cáo.
2. Đọc nguồn, ghi version và ngày: Aider repo map ([landscape](../../research/landscape.md) §4, aider.chat/docs/repomap), Claude Code (tìm kiếm và nén context theo tài liệu công khai), Codex (quản lý context window, [reference-systems](../../research/reference-systems.md) §1), OpenHands condenser, OpenCode (client/server, tích hợp LSP), arXiv 2609.20804 (context management, reference-systems §3).
3. Lập bảng 4 phương án × tiêu chí, cho từng stack của ADR-027 (với PL/SQL, ghi rõ có grammar tree-sitter và LSP server dùng được trên Windows hay không; nếu không có, nêu phương án thay thế): dependency cụ thể trên Windows (ví dụ wheel tree-sitter và grammar của từng ngôn ngữ; LSP server ngoài và runtime nó cần như .NET hay Node); số gói kéo theo theo ADR-019; có wheel `win_amd64` cho version Python của dự án không ([ISSUES I-17](../ISSUES.md#i-17)); chi phí token; độ trễ dựng và truy vấn; độ chính xác cho câu hỏi định vị code; chi phí bảo trì.
4. Đo trên repo ở Task 1 bằng prototype tạm ngoài `python/` (cài gói đang đánh giá trong venv tạm; xoá prototype sau khi đo, ghi hash commit nếu đã commit):
   - Thời gian dựng repo map; số token của repo map ở ngân sách 1k, 2k và 4k token.
   - Thời gian grep một mẫu điển hình, có và không có ripgrep.
   - ≥10 câu hỏi định vị code `[ĐỀ XUẤT]` tự soạn cho mỗi repo (đáp án là file hoặc symbol): tỷ lệ đáp án nằm trong top-k kết quả của từng phương án. Phép đo này không cần gọi model.
5. Nén context: so sánh tóm tắt có cấu trúc vào L4 với handoff sang job mới ở ≥3 hệ thống tham chiếu (khi nào kích hoạt, giữ gì, mất gì, ai thực hiện). Với OQ-24: model tóm tắt nhỏ cùng provider hay chính model đang chạy; ảnh hưởng tới chi phí và cache (prefix L0–L3 giữ nguyên, [model-provider](../../architecture/model-provider.md) §4.6).
6. Viết đề xuất cho OQ-07 `[ĐỀ XUẤT]` (phương án theo từng stack, dependency, giai đoạn áp dụng) và đầu vào cho OQ-24. Ghi vào dòng OQ-07 và OQ-24 của [open-questions.md](../../open-questions.md): "Đề xuất: … — xem t4-context-large-repo.md; chốt ở Step 062" / "… chốt ở Step 060". Không đóng OQ nào.
7. Khuyến nghị cho Step 062 (hiện thực `repo_map`, `symbols`, `references`, `definition` bằng gì cho từng stack) và cho Step 060 (điều kiện kích hoạt, cấu trúc bản tóm tắt, khi nào handoff). Mỗi khuyến nghị nêu cách đo: chỉ số ([benchmark](../../testing/benchmark-and-metrics.md) §5, ví dụ Repository understanding, Task success rate, Token consumption, Cache hit rate), tập task (nhóm "câu hỏi định vị code" và "tác vụ dài" ở §4), cách so sánh trước/sau.

## 4. Technical Requirements

**Bảng so sánh:** mỗi ô có giá trị đo được hoặc dẫn nguồn; ô suy luận phải ghi "ước tính" kèm cách ước tính.

**Cách đếm token:** dùng tokenizer hoặc endpoint đếm token của provider nếu có; nếu không, dùng heuristic ghi rõ công thức, thiên về an toàn ([context-and-memory](../../architecture/context-and-memory.md) §10).

**Ràng buộc:**
- Chỉ gửi code nội bộ tới provider mà chủ dự án chọn cho việc đo (ADR-023: người dùng chọn provider); ưu tiên tokenizer chạy cục bộ.
- Prototype bỏ qua file khớp mẫu bí mật khi dựng repo map, index và grep ([security](../../architecture/security.md) §4.5).
- Prototype ngoài `python/`; chỉ cài gói trong venv tạm; không thêm vào `python/requirements*.txt`.
- Khuyến nghị giữ các nguyên tắc ở context-and-memory §4.3: L0–L3 giữ nguyên khi nén; nén do runtime kích hoạt, không phải skill (ADR-016). Muốn đổi nguyên tắc nào thì ghi `[ĐỀ XUẤT]` kèm lý do.

**Bảo mật:**
- Báo cáo chỉ chứa số liệu tổng hợp và tên repo đã được chủ dự án cho phép nêu; không có đoạn code, tên file hay symbol nội bộ.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)](STEP_002_owner_decisions.md): ADR-027 (đóng OQ-05: C#/.NET, PL/SQL Oracle, Python là các stack để so sánh và đo); ADR-023 (người dùng chọn provider nhận code khi đo; bỏ qua file bí mật).

**Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả).

**Quyết định cần có:** ADR-027, ADR-023 (đã có, Step 002).

**Công cụ / môi trường:** Windows; quyền đọc repo nội bộ được chọn; mạng để đọc nguồn và tải gói vào venv tạm; toolchain của LSP server cần thử (ví dụ .NET SDK, Node).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Tài liệu | `docs/research/t4-context-large-repo.md` | Bảng phương án theo stack, số đo, so sánh nén, đề xuất OQ-07, đầu vào OQ-24, khuyến nghị cho Step 060 và 062 |
| Tài liệu | `docs/open-questions.md` | Dòng OQ-07, OQ-24 trỏ tới đề xuất; không đóng |

## 7. Acceptance Criteria

- [ ] AC1. Báo cáo có bảng 4 phương án × ≥6 tiêu chí ở Task 3 cho cả ba stack của ADR-027 (C#/.NET, PL/SQL Oracle, Python).
- [ ] AC2. Mỗi phương án có danh sách dependency cụ thể trên Windows: tên gói hoặc công cụ, version, có wheel `win_amd64` cho version Python của dự án hay không.
- [ ] AC3. Có số đo trên ≥1 repo mỗi stack: thời gian dựng repo map, token ở 3 mức ngân sách, thời gian grep có và không có ripgrep, tỷ lệ đáp án trong top-k trên ≥10 câu hỏi định vị.
- [ ] AC4. Mục nén context so sánh tóm tắt có cấu trúc và handoff ở ≥3 hệ thống tham chiếu, có đề xuất cho OQ-24.
- [ ] AC5. Có khuyến nghị riêng cho Step 060 và Step 062; mỗi khuyến nghị nêu chỉ số, tập task và cách so sánh.
- [ ] AC6. Dòng OQ-07 và OQ-24 trong open-questions.md trỏ tới báo cáo; hai dòng này không có "**Đã chốt**".
- [ ] AC7. Ở HEAD không còn prototype đo; `python/` và `python/requirements*.txt` không đổi; báo cáo không chứa đoạn code nội bộ; báo cáo ghi provider nào đã nhận code khi đo (hoặc "không gửi") và xác nhận prototype bỏ qua file bí mật.

## 8. Testing

- **Unit / Integration:** Không áp dụng (Step nghiên cứu).
- **Lệnh:** chạy prototype đo trong venv tạm (lệnh cụ thể ghi trong báo cáo để tái hiện); `git status --porcelain` → chỉ có file dưới `docs/`.
- **Kiểm tra thủ công:** chọn 3 câu hỏi định vị, tự kiểm kết quả top-k của từng phương án khớp với số trong báo cáo; người thứ hai đọc báo cáo xác nhận không có nội dung code nội bộ.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P1 |
