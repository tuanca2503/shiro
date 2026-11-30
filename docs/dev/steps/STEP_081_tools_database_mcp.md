# Step 081 – Tool group database qua MCP

> **Giai đoạn:** E — Nâng cao · **Khối:** P6 — Multi-Agent & Advanced Capabilities · **Phân loại:** Advanced · **Ánh xạ:** [tool-system](../../architecture/tool-system.md) §4.6 (database); OQ-05 (đã đóng bằng ADR-027); ADR-036
> **Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Tool group `database` truy vấn Oracle (PL/SQL) qua MCP, mặc định chỉ đọc. Shiro phân loại từng câu lệnh SQL trước khi gọi server (SELECT → `read`; DML → `write`; DDL, DROP, TRUNCATE → `destructive`); câu lệnh ghi phải qua Permission Gate và phê duyệt. DSN chỉ đi qua env allowlist, kết quả giới hạn số dòng, dữ liệu nhạy cảm được che trong log. Oracle trước đã được chốt (ADR-027); PostgreSQL vẫn hoãn, chỉ làm khi có ADR mới đưa vào.

## 2. Description

[tool-system](../../architecture/tool-system.md) §4.6: `database` — truy vấn Oracle/PostgreSQL, mặc định chỉ đọc — read/write — Advanced, ứng viên MCP. [security](../../architecture/security.md) §4.1: `DROP TABLE` là ví dụ lệnh phá huỷ. Runtime MCP (Step 049): một MCP server = một tool group, khởi động lười qua runner Windows, env allowlist, effects mặc định `exec` khi không khai báo.

ADR-027 (đóng OQ-05): stack MVP là C#/.NET, PL/SQL Oracle (stack đặc thù của team) và Python; hoãn PostgreSQL, React/React Native, C++; hệ quả ghi trong ADR là tool `database` làm Oracle trước. Bộ phân loại câu lệnh viết sao cho thêm phương ngữ PostgreSQL sau này chỉ là thêm bảng quy tắc, nhưng không bật PostgreSQL khi chưa có ADR mới đưa nó vào.

Effects phụ thuộc nội dung câu lệnh, trong khi effects của tool trong manifest là tĩnh. Cách tiếp cận `[ĐỀ XUẤT]`: manifest khai effects tối đa của tool và một bộ phân loại phía Shiro (`effects_classifier: sql`); Tool Registry gọi bộ phân loại sau validate, trước Gate, và đưa effects đã phân loại cho Gate. Đây là bổ sung vào contract của tool group manifest, đã nằm trong danh sách của [ISSUES I-23](../ISSUES.md#i-23) để chốt ở contracts v1 (Step 010); nếu tới Step này vẫn chưa có trong contracts, cập nhật contracts.md (tăng `shiro_api` minor theo quy tắc trước 1.0) và tool-system §4 trước khi code.

**Trong phạm vi:**
- Chọn MCP server cho Oracle; manifest; bộ phân loại SQL; chế độ chỉ đọc mặc định; giới hạn dòng; che dữ liệu nhạy cảm; test với server giả.

**Ngoài phạm vi:**
- PostgreSQL (hoãn theo ADR-027); migration framework; quản lý schema; kết nối DB không qua MCP.
- Quyền phía DB (khuyến nghị dùng user DB chỉ đọc): ghi trong tài liệu ở Step 090.

## 3. Tasks

1. Chọn MCP server cho Oracle: tự viết tối thiểu (ví dụ cùng repo mẫu của Step 056) hoặc server bên thứ ba. Tiêu chí: chạy được trên Windows qua runner Step 028; hỗ trợ transaction chỉ đọc; giới hạn số dòng; timeout truy vấn; không ghi DSN ra log. Ghi lựa chọn, version ghim và lý do vào manifest và tài liệu (ADR-019 áp cho mọi thành phần ngoài).
2. Manifest `database` (runtime `mcp`, transport stdio theo OQ-13): tool `query` (effects tối đa `[read]`) và `execute` (effects tối đa `[write, destructive]`) `[ĐỀ XUẤT tên tool]`; `env_allowlist` chỉ gồm biến DSN được cấu hình (ví dụ `SHIRO_DB_<NAME>_DSN`, tiền tố `SHIRO_` theo ADR-029). Cấu hình trỏ tới DSN bằng tham chiếu `env:NAME` hoặc `secret:NAME`, cùng quy ước với `api_key` của provider đã chốt trong ADR-023 ([ISSUES I-19](../ISSUES.md#i-19)); giá trị literal bị từ chối.
3. Bộ phân loại `python/plugins/tool_group/database/classifier.py` `[ĐỀ XUẤT vị trí]`:
   - Bỏ comment (`--`, `/* */`) và chuỗi literal (`'...'`, `q'[...]'` của Oracle), rồi tách câu lệnh theo `;` và `/` (kết thúc khối PL/SQL) nằm ngoài literal.
   - Lớp theo từ khoá đầu: `SELECT`, `WITH … SELECT`, `DESCRIBE` → `read`; `INSERT`, `UPDATE`, `DELETE`, `MERGE`, `SELECT … FOR UPDATE`, `LOCK TABLE`, `EXPLAIN PLAN` (ghi vào `PLAN_TABLE`) → `write`; `CREATE`, `ALTER`, `DROP`, `TRUNCATE`, `RENAME`, `GRANT`, `REVOKE`, `COMMENT`, `PURGE`, `FLASHBACK` → `destructive`.
   - Khối PL/SQL (`BEGIN`, `DECLARE`), `CALL`, `EXEC`, `EXECUTE IMMEDIATE` và mọi câu không nhận ra → `destructive` (fail-closed).
   - Nhiều câu trong một lời gọi → lớp cao nhất.
   - Hàm có tác dụng phụ gọi trong SELECT không phát hiện được bằng phân tích từ khoá, nên `read` còn được bảo vệ bằng transaction chỉ đọc phía server (task 5).
4. Chế độ mặc định `access: read_only`: lớp khác `read` → `permission_denied` trước khi gọi server; `execute` không có trong danh mục tool của phiên (danh sách tool cố định trong phiên, ADR-005). `access: read_write` chỉ bật được bằng thiết lập theo dự án của người dùng trong `~/.shiro/` (ADR-025), không bằng file trong repo hay options của request.
5. Câu lệnh `read` chạy trong `SET TRANSACTION READ ONLY` nếu server hỗ trợ; tài liệu khuyến nghị user DB chỉ đọc cho cấu hình mặc định.
6. Gate: effects đã phân loại → bảng chế độ (security §4.3): `write` → `ask` ở chế độ `ask`; `destructive` → luôn `ask` (`plan`: `deny`); phê duyệt cho cả phiên không áp cho `destructive`. Nếu chủ dự án muốn DML luôn cần phê duyệt cả ở `auto`, dùng cấu hình `tools.database.dml_effect: destructive` `[ĐỀ XUẤT]`. Request phê duyệt hiển thị câu lệnh đã chuẩn hoá và lớp phân loại.
7. Giới hạn: số dòng tối đa (cấu hình) — server nhận giới hạn, Shiro cắt lại nếu nhiều hơn và đặt `truncated: true`; timeout truy vấn; kích thước kết quả theo `output_limit_chars`.
8. Che dữ liệu nhạy cảm: giá trị của cột có tên khớp mẫu cấu hình (ví dụ `password`, `token`, `secret`, `ssn`) thay bằng `***` trước khi tạo ToolResult; Redactor (Step 017) chạy trên toàn bộ kết quả; event chỉ ghi câu lệnh (literal đã che `[ĐỀ XUẤT]`), số dòng, thời gian.
9. DSN chỉ ở env: không bao giờ trong manifest, cấu hình repo, event, artifact hay thông báo lỗi.
10. Chạy bộ conformance của Step 050 (bắt buộc với mọi tool group — [testing/strategy](../../testing/strategy.md) §5) với server giả; cập nhật contracts.md và tool-system §4 cho `effects_classifier` nếu Step 010 chưa thêm (ISSUES I-23).
11. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
class SqlClass(Enum):
    READ = "read"
    WRITE = "write"
    DESTRUCTIVE = "destructive"

def classify(sql: str, dialect: Literal["oracle"] = "oracle") -> SqlClass: ...   # thêm "postgresql" khi có ADR mới thay ADR-027

# Tool Registry (Step 031/047) — bổ sung [ĐỀ XUẤT]
EffectsClassifier = Callable[[str, Mapping[str, Any]], frozenset[str]]   # (tool, args) -> effects ⊆ effects tối đa
```

**Hành vi:**
- Effects đã phân loại luôn ⊆ effects tối đa của manifest; bộ phân loại lỗi hoặc ngoại lệ → coi là `destructive`.
- Không có đường gọi MCP server nào bỏ qua bộ phân loại và Gate.

**Xử lý lỗi:**
- Câu lệnh bị chặn: `permission_denied` kèm lớp phân loại. Thiếu biến DSN: `tool_unavailable` có hướng dẫn cấu hình. Lỗi DB: `execution_failed` với mã lỗi Oracle (ví dụ `ORA-00942`), không kèm DSN.

**Bảo mật:**
- Mặc định chỉ đọc ở hai lớp: Shiro chặn trước khi gọi; transaction chỉ đọc phía server.
- DSN và dữ liệu cột nhạy cảm không xuất hiện trong event, artifact, log.

**Giới hạn và hiệu năng:**
- Giới hạn dòng, timeout và `output_limit_chars` cấu hình được; mặc định theo manifest.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 030 – Permission Gate v0 (P2-11)](STEP_030_permission_gate.md): effects `write`/`destructive` theo bảng chế độ, `destructive` luôn hỏi, phê duyệt theo phiên không áp cho `destructive`.
- [Step 049 – Runtime MCP qua stdio (P3-03)](STEP_049_mcp_runtime.md): một MCP server = một tool group, khởi động lười, env allowlist, xử lý crash và timeout.
- [Step 050 – Bộ conformance cho plugin (P3-04)](STEP_050_plugin_conformance.md): bộ kiểm tra bắt buộc cho manifest `database` (schema, ví dụ, kiểm chứng effects thực tế, lỗi có cấu trúc) với server giả.

**Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md).

**Quyết định cần có:** ADR-027 (Accepted: Oracle trước, PostgreSQL hoãn); OQ-13 (transport MCP, Step 049); trường manifest `effects_classifier` ([ISSUES I-23](../ISSUES.md#i-23), chốt ở contracts v1).

**Công cụ / môi trường:** Windows; MCP server giả trong test (không cần DB thật); test với Oracle thật (nếu có) đánh dấu `@pytest.mark.live`, DSN lấy từ env.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Plugin | `python/plugins/tool_group/database/` | Manifest MCP, `classifier.py`, che cột nhạy cảm |
| Module | `python/tools/registry.py` | Gọi `effects_classifier` trước Gate |
| Test | `python/tests/unit/tools/database/test_classifier.py` | Bảng phân loại câu lệnh Oracle |
| Test | `python/tests/integration/tools/test_database.py` | Server MCP giả: chặn, phê duyệt, giới hạn dòng, che dữ liệu, DSN |
| Tài liệu | `docs/design/contracts.md`, `docs/architecture/tool-system.md` | Trường `effects_classifier` |

## 7. Acceptance Criteria

- [ ] AC1. Bảng phân loại ≥40 câu lệnh Oracle (comment chứa `DROP`, literal `q'[...]'` chứa `DELETE`, nhiều câu, khối PL/SQL, `EXECUTE IMMEDIATE`, `CALL`, `SELECT … FOR UPDATE`, `MERGE`, `PURGE`) → đúng lớp mong đợi; câu không nhận ra → `destructive`.
- [ ] AC2. `access: read_only`: mọi câu không phải `read` → `permission_denied`; server giả ghi nhận 0 lời gọi; danh mục tool của phiên không có `execute`.
- [ ] AC3. `access: read_write` đặt trong thiết lập theo dự án ở `~/.shiro/`: DML → `approval_requested` ở chế độ `ask`; DDL → `approval_requested` ở cả `ask` và `auto`, `deny` ở `plan`; bị từ chối → server giả nhận 0 lời gọi. `access: read_write` đặt qua options của request hoặc trong file của repo fixture → bị bỏ qua, group vẫn `read_only`.
- [ ] AC4. DSN đặt trong env của test không xuất hiện trong event log, artifact, log (quét byte thô); thiếu biến env → `tool_unavailable` có hướng dẫn.
- [ ] AC5. Kết quả 10 000 dòng với giới hạn N → ToolResult có đúng N dòng và `truncated: true`.
- [ ] AC6. Cột `password` trong kết quả fixture bị che ở ToolResult và event.
- [ ] AC7. Bộ phân loại ném ngoại lệ (test chèn lỗi) → effects `destructive`, không có lời gọi server khi chưa duyệt.
- [ ] AC8. Conformance pass cho manifest `database` với server giả; contracts.md có mô tả `effects_classifier`.
- [ ] AC9. `python -m pytest python/tests/unit/tools/database python/tests/integration/tools/test_database.py -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** bảng phân loại; tách câu lệnh; che cột; ánh xạ lớp → effects; `dml_effect`.
- **Integration:** `python/tests/fixtures/mcp_server_fake.py` (Step 049) mở rộng thành server DB giả ghi lại câu lệnh nhận được và trả bảng kết quả định sẵn.
- **Live (tuỳ chọn):** `@pytest.mark.live` với Oracle thật của team: một SELECT trong transaction chỉ đọc; xác nhận DML bị chặn ở `read_only`.
- **Lệnh:** `python -m pytest python/tests/unit/tools/database python/tests/integration/tools/test_database.py -q`; `ruff check .`; `ruff format --check .`.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P6 |
