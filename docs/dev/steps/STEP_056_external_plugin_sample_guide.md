# Step 056 – Tool group mẫu ngoài repo lõi (C# qua MCP) và hướng dẫn viết plugin (P3-09)

> **Giai đoạn:** E — Nâng cao · **Khối:** P3 — Tool System & Skills · **Phân loại:** Core · **Ánh xạ:** P3-09; ADR-004, ADR-006; ADR-027 (đóng OQ-05); OQ-15; [roadmap](../../planning/roadmap.md) Phase 3 (đầu ra); [tool-system](../../architecture/tool-system.md) §4.1, §4.4; ADR-036
> **Cổng giai đoạn:** [Step 045 – Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2)](STEP_045_phase2_exit_m2.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Chứng minh yêu cầu đã thống nhất của ADR-004: một tool group phát triển hoàn toàn ngoài repo lõi, viết bằng C# và chạy như MCP server, được Shiro nạp và dùng chỉ bằng cấu hình, không sửa một dòng code nào của repo lõi. Tool group này qua bộ conformance của Step 050, được gọi thành công trong một kịch bản end-to-end. Kèm theo là `docs/guides/plugin-authoring.md` để người khác viết plugin mà không cần đọc code lõi.

## 2. Description

Roadmap Phase 3 đặt đầu ra: "ít nhất một tool group phát triển bên ngoài repo lõi (ví dụ viết bằng C# qua MCP) được nạp mà không sửa lõi". C#/.NET cũng là stack đầu tiên trong danh sách MVP của ADR-027, nên plugin mẫu chọn chủ đề .NET để vừa kiểm chứng kiến trúc vừa dùng được thật.

Plugin mẫu `[ĐỀ XUẤT]`: group `dotnet_inspect`, ba tool chỉ đọc, chạy với `cwd` là `workspace_root` (Step 049):

| Tool | Việc làm | Effects |
|---|---|---|
| `dotnet_inspect.list_projects` | Đọc `*.sln`, trả danh sách project (tên, đường dẫn, loại) | `read` |
| `dotnet_inspect.package_references` | Đọc một `*.csproj`, trả `PackageReference` (id, version) | `read` |
| `dotnet_inspect.target_frameworks` | Trả `TargetFramework(s)` của từng project | `read` |

Nơi đặt: một repo riêng (đề xuất tên `shiro-tools-sample`), hoặc thư mục ngoài cây của repo lõi trên máy dev. Server viết bằng C# với MCP SDK chính thức cho .NET (ghim version) hoặc một vòng lặp JSON-RPC stdio tự viết; chọn một và ghi lý do trong README của repo mẫu. Server được publish sẵn để khởi động nhanh, manifest gọi `dotnet <đường dẫn dll>` thay vì `dotnet run` (tránh build ở mỗi lần khởi động).

**Trong phạm vi:**
- Repo/thư mục mẫu: manifest `runtime: mcp`, mã nguồn C#, test C#, kịch bản e2e, README.
- Nạp bằng cấu hình người dùng (`plugins.dirs`), qua kiểm tin cậy theo ADR OQ-15.
- Chạy conformance (Step 050) và lưu báo cáo.
- `docs/guides/plugin-authoring.md`.

**Ngoài phạm vi:**
- Đưa plugin mẫu vào danh sách group builtin: không làm (phải nằm ngoài lõi).
- Tài liệu người dùng và vận hành đầy đủ: [Step 090](STEP_090_documentation.md) (dùng lại hướng dẫn này).
- Test chọn tool và điều kiện M3: [Step 057](STEP_057_phase3_exit_m3.md).

## 3. Tasks

1. Ghi lại commit hiện tại của repo lõi làm mốc (`<base>`) trong nhật ký mục 9 trước khi bắt đầu.
2. Tạo repo/thư mục mẫu với cấu trúc:
   ```
   shiro-tools-sample/
   ├── manifest.json   # kind: tool-group, runtime mcp, command dotnet
   ├── schemas/                     # input schema của 3 tool (manifest liệt kê đủ tool)
   ├── src/DotnetInspect/           # MCP server C#
   ├── tests/DotnetInspect.Tests/   # test xUnit cho phần đọc sln/csproj
   ├── e2e/                         # kịch bản e2e (Python, gọi Shiro như thư viện)
   ├── fixtures/SampleSolution/     # solution mẫu cho ví dụ và e2e
   └── README.md
   ```
3. Viết MCP server: transport stdio; stdout chỉ dành cho tin nhắn giao thức, log ghi stderr; đọc file chỉ trong thư mục làm việc (từ chối đường dẫn tuyệt đối, `..`, file khớp mẫu bí mật như `.env`, `*.pfx`); lỗi đầu vào trả `isError: true` với thông báo rõ; không gọi mạng, không tạo process. Ghim version SDK (nếu dùng) và bật `packages.lock.json`.
4. Viết manifest: `kind: tool-group`, `shiro_api` đúng version hiện hành, `name: dotnet_inspect`, `summary` ≤120 ký tự, `runtime{type: mcp, command: "dotnet", args: ["${plugin_dir}/bin/publish/DotnetInspect.dll"], transport: stdio, env_allowlist: [...]}`; ba tool với `summary`, `description`, `input_schema_ref`, `effects: [read]`, `timeout_s`, ví dụ theo định dạng `examples` của contracts v1 (chạy trên `fixtures/SampleSolution`). Ghi trong README các biến môi trường `dotnet` cần để khởi động với env đã lọc, và chỉ đưa vào `env_allowlist` những biến thật sự cần.
5. Build: `dotnet test` cho test C#, `dotnet publish -c Release -o bin/publish`. Ghi lệnh và version .NET SDK vào README.
6. Nạp bằng cấu hình: thêm thư mục mẫu vào `plugins.dirs` trong cấu hình người dùng (`~/.shiro/`, ngoài repo). Mở session, xác nhận event `plugin_loaded` (source, version, digest) và group xuất hiện trong `tool_groups`.
7. Chạy `python -m shiro.tools.conformance <thư mục mẫu> --report conformance-report.json`; lưu báo cáo trong repo mẫu. Có `fail` thì sửa plugin, không sửa lõi.
8. Viết `e2e/test_e2e.py` (chạy trong venv của repo mẫu, cài Shiro từ đường dẫn repo lõi; không thêm file vào repo lõi):
   - Kịch bản tất định: Runtime in-process với ScriptedProvider, workspace là bản sao `fixtures/SampleSolution`; script gọi `tool_groups` → `tool_list("dotnet_inspect")` → `tool_describe` → `tool_call("dotnet_inspect.list_projects", {...})`; assert kết quả khớp danh sách project của solution mẫu và không còn process `dotnet` của server sau khi session đóng.
   - Kịch bản thật (`@pytest.mark.live`): provider thật từ cấu hình, yêu cầu "liệt kê các project trong solution"; ghi event log đã redact; kỳ vọng model tìm và gọi `dotnet_inspect.list_projects`.
9. Viết `docs/guides/plugin-authoring.md` trong repo lõi với các mục: (1) loại plugin và khi nào dùng loại nào (từ ranh giới của Step 046); (2) cấu trúc thư mục và manifest, bảng trường; (3) effects và cách Permission Gate dùng chúng, hậu quả khi khai sai; (4) JSON Schema 2020-12 và cách viết `summary` (≤120, là bộ định tuyến)/`description`; (5) ví dụ và kết quả mong đợi; (6) chạy conformance, ý nghĩa mã C1–C14; (7) plugin MCP: stdio, stderr, `${plugin_dir}`, `env_allowlist` (key provider và token của HTTP API không bao giờ được truyền cho server), effects mặc định `exec`, mô tả là dữ liệu không tin cậy, server tự chịu trách nhiệm không đọc file bí mật; (8) plugin Python: `describe`/`invoke`, chỉ dùng `ctx`; (9) tin cậy theo ADR OQ-15: đặt plugin ở đâu, bản ghim, cảnh báo khi đổi; (10) version `shiro_api`; (11) bộ test chọn tool cho group mới (định dạng của Step 057); (12) xử lý sự cố theo lý do `plugin_failed`. Dùng plugin mẫu làm ví dụ xuyên suốt.
10. Thêm `docs/guides/` vào cây thư mục trong [docs/README.md](../../README.md) và ghi chú ở overview §10 theo ISSUES I-06.
11. Kiểm diff của repo lõi: `git diff --stat <base>..HEAD -- python` phải rỗng; chỉ `docs/` thay đổi. Ghi output vào bằng chứng.
12. Bỏ thư mục mẫu khỏi `plugins.dirs`, mở session mới, xác nhận group không còn và không còn process nào của server.

## 4. Technical Requirements

**Manifest mẫu** (minh hoạ; file thật là JSON theo ADR-031, ví dụ dưới viết dạng YAML để dễ đọc và được chuyển sang JSON ở Step 010):

```yaml
kind: tool-group
shiro_api: "<version hiện hành>"
name: dotnet_inspect
version: 0.1.0
summary: "Đọc solution và project .NET: danh sách project, package, target framework."
runtime:
  type: mcp
  command: "dotnet"
  args: ["${plugin_dir}/bin/publish/DotnetInspect.dll"]
  transport: stdio
  env_allowlist: []            # chỉ thêm biến mà dotnet thật sự cần
tools:
  - name: list_projects
    summary: "Liệt kê project trong một file .sln."
    input_schema_ref: schemas/list_projects.json
    effects: [read]
    timeout_s: 20
```

**Hành vi:**
- Server khởi động (spawn + `initialize` + `tools/list`) trong thời gian khởi động mặc định của Step 049 trên máy dev.
- Kết quả tất định với cùng solution mẫu (sắp theo đường dẫn project).

**Xử lý lỗi:**
- Đường dẫn sai, file không phải sln/csproj, XML hỏng → `isError: true` với thông báo; không crash server.

**Bảo mật:**
- Server chỉ đọc trong thư mục làm việc, từ chối file bí mật; quy tắc `is_secret_path` của Shiro không áp được bên trong MCP server, nên server phải tự áp (ghi trong hướng dẫn).
- Effects `[read]` phải được conformance xác nhận (không ghi, không tạo process, không mạng).
- Version SDK và dependency của plugin được ghim (ADR-019 áp cho cả plugin do tổ chức phát triển).

**Giới hạn:**
- Không sửa code lõi; mọi việc làm được chỉ bằng cấu hình và tài liệu.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 049 – Runtime MCP qua stdio (P3-03)](STEP_049_mcp_runtime.md): chạy server MCP, env allowlist, `${plugin_dir}`, dọn process.
- [Step 050 – Bộ conformance cho plugin (P3-04)](STEP_050_plugin_conformance.md): module `python -m shiro.tools.conformance`, mã kiểm C1–C14.

**Cổng giai đoạn:** [Step 045 – Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2)](STEP_045_phase2_exit_m2.md).

**Quyết định cần có:** ADR OQ-15 (nguồn plugin, bản ghim); ADR-027 (C#/.NET là stack MVP); định dạng manifest JSON (ADR-031).

**Công cụ / môi trường:** Windows; .NET SDK (version team dùng); git; model thật cho kịch bản `live`; mạng chỉ để restore NuGet lần đầu cho repo mẫu.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Repo mẫu | `shiro-tools-sample` (ngoài repo lõi) | Manifest, server C#, test C#, e2e, fixture, README, `conformance-report.json` |
| Tài liệu | `docs/guides/plugin-authoring.md` | Hướng dẫn viết plugin (12 mục ở Task 9) |
| Tài liệu | `docs/README.md`, `docs/architecture/overview.md` §10 | Thêm `docs/guides/` |
| Bằng chứng | Nhật ký mục 9 | Commit `<base>`, output kiểm diff, kết quả conformance và e2e |

## 7. Acceptance Criteria

- [ ] AC1. Repo mẫu có đủ cấu trúc ở Task 2; `dotnet test` pass; `dotnet publish` tạo `bin/publish/DotnetInspect.dll`; version SDK MCP (nếu dùng) ghim chính xác và có `packages.lock.json`.
- [ ] AC2. Sau khi thêm thư mục vào `plugins.dirs` của cấu hình người dùng, session mới có event `plugin_loaded` cho `dotnet_inspect` (source, version, digest) và `tool_groups` trả group này.
- [ ] AC3. `python -m shiro.tools.conformance <thư mục mẫu>` trả exit code 0; `conformance-report.json` không có kết quả `fail`; C7, C8 pass cho cả 3 tool.
- [ ] AC4. Kịch bản e2e tất định pass: `tool_call` trả đúng danh sách project của `fixtures/SampleSolution`; sau khi session đóng, không còn PID nào của server.
- [ ] AC5. Kịch bản `live` chạy ≥1 lần: event log (đã redact) cho thấy model gọi `dotnet_inspect.list_projects` (trực tiếp sau khám phá hoặc qua `tool_search`) và nhận `ToolResult` `ok: true`.
- [ ] AC6. `git diff --stat <base>..HEAD -- python` trong repo lõi không in dòng nào; output được ghi trong bằng chứng.
- [ ] AC7. `docs/guides/plugin-authoring.md` có đủ 12 mục ở Task 9; mọi link trong file hợp lệ (script kiểm tài liệu của Step 015).
- [ ] AC8. Bỏ thư mục khỏi `plugins.dirs` → session mới không có `dotnet_inspect` trong `tool_groups` và không spawn process nào của server.

## 8. Testing

- **Unit (repo mẫu):** xUnit cho đọc sln/csproj, đường dẫn bị từ chối, file bí mật bị từ chối, XML hỏng.
- **Conformance:** `python -m shiro.tools.conformance <thư mục mẫu> --report conformance-report.json`.
- **E2E:** `python -m pytest e2e -q` (tất định) và `python -m pytest e2e -m live -q` (model thật) trong venv của repo mẫu.
- **Kiểm tra repo lõi:** lệnh kiểm diff ở AC6; script kiểm tài liệu của Step 015 cho `docs/guides/`.
- **Kiểm tra thủ công:** một người chưa đọc code lõi làm theo hướng dẫn để thêm một tool thứ tư vào plugin mẫu và chạy conformance; ghi lại chỗ hướng dẫn chưa rõ và sửa.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P3 |
