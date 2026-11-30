# Step 062 – Tool group code_intel (OQ-07)

> **Giai đoạn:** E — Nâng cao · **Khối:** P4 — Coding Workflow · **Phân loại:** Important · **Ánh xạ:** OQ-07; T4; [tool-system](../../architecture/tool-system.md) §4.6; [context-and-memory](../../architecture/context-and-memory.md) §4.4; [benchmark](../../testing/benchmark-and-metrics.md) §5; ADR-034; ADR-036
> **Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md) · **Cập nhật:** 2026-11-30

## 1. Objective

OQ-07 được chốt bằng ADR dựa trên số đo, và tool group `code_intel` có `repo_map`, `symbols`, `references`, `definition` theo phương án đã chọn (repo map và/hoặc LSP). Trên bộ câu hỏi định vị code, chỉ số repository understanding được đo so với cách chỉ dùng grep. Index được cache trong `~/.shiro/cache/<project>/code_intel/` (ADR-025, không ghi gì vào repo đích) và tự cập nhật khi file đổi. Nếu phương án hỗ trợ, group cung cấp ánh xạ test ↔ file cho [Step 067](STEP_067_test_selection.md).

## 2. Description

MVP hiểu codebase bằng cây thư mục có giới hạn, `search.grep` và đọc file theo dải dòng ([context-and-memory.md](../../architecture/context-and-memory.md) §4.4). Sau MVP là repo map hoặc LSP, tuỳ kết quả T4 ([Step 006](STEP_006_research_context_large_repo.md)). Step này làm một thử nghiệm nhỏ để xác nhận đề xuất của T4 trên chính eval của dự án, trên Windows, rồi mới thêm dependency.

Stack ưu tiên theo ADR-027 (đóng OQ-05): C#/.NET, PL/SQL Oracle và Python. PostgreSQL, React/React Native và C++ hoãn, không thuộc phạm vi Step này. PL/SQL có thể thiếu grammar tree-sitter hoặc LSP dùng được trên Windows native; khi đó tool trả kết quả rõ ràng "không hỗ trợ cho ngôn ngữ này" và agent quay về `search.grep` (fallback grep cho PL/SQL luôn được giữ), không trả kết quả sai.

Mọi dependency mới theo ADR-019: ghim version và hash, một dòng lý do. Wheel tree-sitter phải có bản dựng sẵn cho Windows và version Python của dự án ([ISSUES I-17](../ISSUES.md#i-17)); LSP server là công cụ ngoài, phát hiện lúc khởi động như git (không tự cài).

**Trong phạm vi:** thử nghiệm và ADR đóng OQ-07; plugin `code_intel` có manifest (Step 047); cache index; cập nhật khi file đổi; ánh xạ test ↔ file nếu phương án hỗ trợ; đo repository understanding.

**Ngoài phạm vi:**
- Chọn test theo ánh xạ: [Step 067](STEP_067_test_selection.md).
- Index ngữ nghĩa bằng embedding: chỉ làm nếu T4 khuyến nghị và có ADR riêng.
- Stack hoãn theo ADR-027: PostgreSQL, React/React Native, C++.

## 3. Tasks

**Thử nghiệm và quyết định:**

1. Đọc báo cáo T4 (`docs/research/t4-context-large-repo.md`, Step 006). Phương án so sánh: (G) chỉ grep và đọc theo dải dòng — đối chứng; (M) repo map bằng tree-sitter; (L) LSP; (M+L) kết hợp. Giữ các phương án T4 khuyến nghị, ghi lý do loại phần còn lại.
2. Khảo sát khả thi trên Windows native cho từng stack MVP của ADR-027 (C#/.NET, PL/SQL Oracle, Python; PL/SQL gồm package, procedure, trigger trong file `.sql`/`.pks`/`.pkb`): wheel tree-sitter và grammar (version, có bản dựng sẵn cho Windows không, số gói kéo theo, giấy phép); LSP server (cách cài, version tối thiểu, thời gian khởi động, RAM). Phương án không chạy được trên Windows native thì loại, ghi lý do vào báo cáo.
3. Bộ câu hỏi định vị (benchmark §5, chỉ số "Repository understanding") trên các repo của eval v0: "symbol X định nghĩa ở đâu", "những file nào gọi Y", "test nào kiểm Z"; mỗi câu có đáp án file/symbol chấm tự động được. Số câu tối thiểu theo Step 012; thiếu thì bổ sung ở repo eval ([ISSUES I-12](../ISSUES.md#i-12)).
4. Mỗi phương án còn lại có một prototype nhỏ sau cờ cấu hình. Chạy bộ câu hỏi với ≥2 model × ≥3 lần cho mỗi phương án. Đo: tỷ lệ trả lời đúng, token mỗi câu, số lượt, thời gian trả lời; thời gian dựng index lần đầu và lần cập nhật trên repo lớn nhất của eval; dung lượng cache.
5. Luật quyết định (ghi vào báo cáo trước khi chạy): một phương án chỉ được chọn nếu tỷ lệ đúng cao hơn G vượt khoảng dao động quan sát được. Trong các phương án đạt, nếu tỷ lệ đúng chênh không vượt khoảng dao động thì chọn phương án ít dependency và ít process ngoài hơn. Không phương án nào đạt → ADR ghi "giữ grep", không thêm dependency, và group chỉ gồm các tool có lợi đo được.
6. Ghi báo cáo `docs/research/oq07-code-intel.md` và ADR mới (số kế tiếp trong decisions.md) đóng OQ-07, nêu rõ stack nào được hỗ trợ và ánh xạ test ↔ file có hay không; cập nhật open-questions.md, context-and-memory.md §4.4, tool-system.md §4.6. Gỡ prototype của phương án thua.

**Hiện thực theo phương án đã chọn:**

7. Plugin `python/plugins/tool_group/code_intel/` có manifest (Step 047): `repo_map`, `symbols`, `references`, `definition`, effects `[read]`, `summary` ≤ 120 ký tự, mỗi tool có ví dụ cho conformance (Step 050). Group không nằm trong nhóm tool cơ bản nạp sẵn (tool-system §4.6); model khám phá qua meta-tool. Provider có thể nạp thêm qua `pinned_extra` (contracts §7) nếu số đo cho thấy cần.
8. Tham số và kết quả:
   - `repo_map(path=".", max_tokens?, focus?)`: bản đồ file và symbol chính, xếp hạng theo mức liên quan; không bao giờ vượt `max_tokens` (ước lượng bằng `tokens.py` của Step 036, mặc định từ cấu hình); vượt thì `truncated: true` kèm gợi ý thu hẹp `path`.
   - `symbols(path | query, kind?)`, `references(symbol, path?, limit)`, `definition(symbol, path?)`: danh sách `{path, line, kind, excerpt}`; `path` tương đối với `workspace_root`, phân cách `/`.
   - Ngôn ngữ không được hỗ trợ → `ToolResult` lỗi `tool_unavailable` với `hint` dùng `search.grep`.
9. Cache index trong `~/.shiro/cache/<project>/code_intel/` (ADR-025; mục lưu trữ của [ISSUES I-23](../ISSUES.md#i-23)), có version schema. `<project>` là định danh dự án phía agent theo cách Step 010/018 chốt cho ADR-025 (cách định danh còn `[ĐỀ XUẤT]`). Không ghi file nào vào repo đích, nên không cần cảnh báo `.gitignore`. Cập nhật bảng "Dữ liệu nằm ở đâu" ở lifecycle-and-data-flow.md §6 nếu chưa có dòng cho cache. Cache hỏng hoặc khác version → dựng lại, không lỗi.
10. Cập nhật index khi file đổi: trước mỗi truy vấn, so `(mtime_ns, size)` rồi hash nội dung với file đã đổi, chỉ index lại file thay đổi; đánh dấu hết hạn khi có `tool_result` của tool ghi trong session. Bỏ qua file trong `.gitignore`, file nhị phân, file vượt giới hạn kích thước, và file khớp mẫu bí mật (ADR-023, security §4.5): nội dung file bí mật không bao giờ vào index.
11. Nếu dùng LSP: khởi động lười qua runner và process nền của Execution Engine (plugin không tự gọi subprocess, tool-system §5); env theo allowlist; timeout mỗi request; crash thì khởi động lại tối đa N lần rồi đánh dấu group `tool_unavailable` trong phiên; dừng khi session kết thúc.
12. Dependency: ghim version và hash trong `python/requirements.txt` kèm dòng lý do; kiểm `pip install --require-hashes -r python/requirements.txt` trên Windows. Công cụ ngoài (LSP server) được phát hiện lúc khởi động với version tối thiểu; thiếu thì group `tool_unavailable` kèm hướng dẫn cài, các group khác không bị ảnh hưởng.
13. Ánh xạ test ↔ file (nếu phương án hỗ trợ, ví dụ qua import graph hoặc `references`): hiện thực Protocol `TestMapper.related_tests(changed_files) -> Mapping[str, set[str]]` đặt trong `python/contracts` `[ĐỀ XUẤT]`, để Evaluation (Step 067) dùng mà không import plugin. Không hỗ trợ thì ghi trong ADR.
14. Đo lần cuối: chạy lại bộ câu hỏi với bản hiện thực chính thức so với G (≥2 model × ≥3 lần) và bổ sung vào báo cáo.
15. Theo ADR-034, phương án LSP dùng tập thao tác tối thiểu: định nghĩa, tham chiếu, hiện thực, hover; khi transport lỗi thì gọi lại đúng một lần trên process mới.

## 4. Technical Requirements

**Interface:**

```python
class CodeIndex(Protocol):
    def refresh(self, changed: Iterable[str] | None = None) -> IndexStats: ...
    def repo_map(self, path: str, max_tokens: int, focus: Sequence[str] = ()) -> RepoMap: ...
    def symbols(self, path: str | None = None, query: str | None = None,
                kind: str | None = None) -> list[SymbolLoc]: ...
    def references(self, symbol: str, path: str | None = None, limit: int = 50) -> list[SymbolLoc]: ...
    def definition(self, symbol: str, path: str | None = None) -> list[SymbolLoc]: ...

class TestMapper(Protocol):  # [ĐỀ XUẤT], trong python/contracts
    def related_tests(self, changed_files: Sequence[str]) -> Mapping[str, set[str]] | None: ...
```

**Hành vi:**
- Kết quả tất định: cùng nội dung repo cho cùng output (thứ tự sắp theo path rồi dòng).
- Mọi đường dẫn trả về đã chuẩn hoá: tương đối, `/`, đúng hoa thường như trên đĩa.
- Tool chỉ đọc: chỉ ghi vào thư mục cache của chính nó dưới `~/.shiro/cache/<project>/code_intel/`, không ghi gì vào repo đích (conformance kiểm effects).

**Xử lý lỗi:**
- Parser lỗi trên một file → bỏ qua file đó, ghi cảnh báo trong `IndexStats`, không làm hỏng cả index.
- LSP không trả lời trong timeout → `ToolResult` lỗi `timeout`, kèm kết quả một phần nếu có.

**Bảo mật:**
- Nội dung file và kết quả tool là dữ liệu không tin cậy, được đóng khung như output tool khác.
- Không index, không trả nội dung của file bí mật; không truyền API key của Shiro cho LSP server.

**Giới hạn và hiệu năng:**
- Ngưỡng thời gian dựng index và kích thước cache lấy từ số đo ở Task 4; test hiệu năng fail khi chậm hơn số đo đó quá 2 lần trên máy chạy test.
- `repo_map` mặc định nằm trong giới hạn token cấu hình; output mọi tool theo `output_limit_chars` của manifest.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 006 – Nghiên cứu T4: context và repo lớn](STEP_006_research_context_large_repo.md): phương án repo map / LSP / index và đề xuất cho OQ-07.
- [Step 031 – Tool Registry v0 và tool điều khiển cơ bản](STEP_031_tool_registry.md): `ToolSpec`, validate tham số, dispatch qua Permission Gate, `ToolResult`, `ToolContext`.
- [Step 047 – Plugin loader và validate manifest (P3-01)](STEP_047_plugin_loader.md): manifest tool group, kích hoạt lười, cấu trúc `python/plugins/tool_group/`.

**Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md).

**Quyết định cần có:** OQ-07 (chốt trong Step này); ADR-027 (stack MVP: C#/.NET, PL/SQL Oracle, Python); ADR-019 cho dependency mới; version Python của dự án ([ISSUES I-17](../ISSUES.md#i-17)); vị trí cache `~/.shiro/cache/<project>/` và cách định danh dự án (ADR-025, [ISSUES I-23](../ISSUES.md#i-23)).

**Công cụ / môi trường:** Windows native; LSP server của các stack MVP (nếu chọn L); ≥2 model thật cho thí nghiệm.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Plugin | `python/plugins/tool_group/code_intel/` | Manifest, schema, hiện thực 4 tool, `CodeIndex` |
| Contract | `python/contracts/` (cập nhật) | Protocol `TestMapper` (nếu phương án hỗ trợ) |
| Test | `python/tests/unit/tools/code_intel/` | Unit test trên repo fixture theo stack MVP |
| Fixture | `python/tests/fixtures/projects/<stack>/` (bổ sung) | Repo nhỏ có symbol và đáp án biết trước |
| Báo cáo | `docs/research/oq07-code-intel.md` | Khảo sát Windows, số đo, kết luận |
| Tài liệu | ADR mới; `docs/open-questions.md`; `context-and-memory.md` §4.4; `tool-system.md` §4.6; `lifecycle-and-data-flow.md` §6 | Đóng OQ-07, vị trí cache theo ADR-025 |
| Dependency | `python/requirements.txt` (nếu có gói mới) | Ghim version + hash, dòng lý do |

## 7. Acceptance Criteria

- [ ] AC1. Báo cáo OQ-07 có khảo sát Windows cho từng stack MVP và bảng (phương án × ≥2 model × ≥3 lần) với tỷ lệ đúng, token, số lượt, thời gian index; kết luận khớp luật ở Task 5. ADR đóng OQ-07 tồn tại, nêu stack được hỗ trợ và ghi rõ PL/SQL dùng phương án nào hay chỉ dùng grep.
- [ ] AC2. Trên bộ câu hỏi định vị, tỷ lệ đúng của bản hiện thực chính thức được báo cáo cạnh G với cùng model và số lần chạy; nếu ADR chọn phương án khác G thì tỷ lệ đúng cao hơn G vượt khoảng dao động.
- [ ] AC3. Group `code_intel` qua bộ conformance của Step 050 (manifest, schema, ví dụ, kiểm effects `read`).
- [ ] AC4. Trên repo fixture của mỗi stack được hỗ trợ: `definition` của các symbol trong bảng kỳ vọng trả đúng file và dòng; `references` trả đúng tập vị trí.
- [ ] AC5. `repo_map` trên repo fixture lớn nhất với `max_tokens = 2000`: ước lượng token của output ≤ 2000 và `truncated = true`.
- [ ] AC6. Lần gọi thứ hai dùng cache nhanh hơn lần đầu; sửa một file để dời định nghĩa symbol → lần gọi kế tiếp trả vị trí mới; xoá thư mục cache → tự dựng lại. Cache nằm dưới `~/.shiro/cache/<project>/code_intel/` của thư mục home giả trong test; sau toàn bộ test, `git status --porcelain --ignored` của repo fixture không có mục mới.
- [ ] AC7. File `.env` và `*.pem` trong repo fixture không xuất hiện trong output của bất kỳ tool nào và không có trong file cache (đọc byte của cache).
- [ ] AC8. Thiếu LSP server hoặc grammar → các tool liên quan trả `tool_unavailable` kèm `hint`; các group khác vẫn dùng được; ngôn ngữ không hỗ trợ (ví dụ PL/SQL khi ADR OQ-07 ghi chỉ dùng grep) trả lỗi rõ ràng kèm `hint` dùng `search.grep`, không trả kết quả rỗng giả.
- [ ] AC9. Nếu ADR nói có ánh xạ test ↔ file: `related_tests` trên repo fixture trả đúng tập test kỳ vọng; nếu không, ADR ghi rõ và Step 067 dùng quy ước tên và import graph.
- [ ] AC10. Dependency mới (nếu có) có version, hash và dòng lý do; `pip install --require-hashes -r python/requirements.txt` thành công trên Windows.
- [ ] AC11. `python -m pytest python/tests/unit/tools/code_intel -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC12. Báo cáo OQ-07 có kết quả cho phương án LSP với 4 thao tác tối thiểu, gồm hành vi khi language server lỗi (ADR-034).

## 8. Testing

- **Unit:** từng tool trên repo fixture theo stack MVP; giới hạn token của `repo_map`; cache (lạnh, ấm, hỏng, khác version); cập nhật khi file đổi; bỏ qua file bí mật và file trong `.gitignore`; lỗi parser một file.
- **Integration:** LSP server thật (nếu chọn L) chạy qua runner Windows: khởi động, crash và khởi động lại, dừng khi kết thúc session; đánh dấu `@pytest.mark.slow`.
- **Eval:** bộ câu hỏi định vị qua eval runner (Step 044), không chạy trong CI.
- **Lệnh:** `python -m pytest python/tests/unit/tools/code_intel -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** chạy `repo_map` trên repo lớn nhất của eval, xác nhận output đọc được, đúng giới hạn, cache nằm trong `~/.shiro/cache/` và repo không có file mới (`git status --porcelain --ignored`).

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 15 và AC12 (tập thao tác LSP tối thiểu) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P4 |
