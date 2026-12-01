# Step 010 – Contracts v1 và schema cấu hình (P1-10)

> **Giai đoạn:** D — Evals · **Khối:** P1 — Research & Architecture · **Phân loại:** Core · **Ánh xạ:** P1-10, ADR-031 (đóng OQ-09), ADR-032, [design/contracts.md](../../design/contracts.md) §1–§12; ADR-023, ADR-025, ADR-026, ADR-028, ADR-029; [agent-runtime](../../architecture/agent-runtime.md) §4.3, §4.4; [ISSUES I-15](../ISSUES.md#i-15), [I-23](../ISSUES.md#i-23); ADR-036; ADR-039
> **Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md) · **Cập nhật:** 2026-11-30

## 1. Objective

[contracts.md](../../design/contracts.md) được nâng lên v1: mỗi schema §1–§11 có bảng trường đầy đủ (tên, kiểu, bắt buộc, mặc định, ràng buộc); §7 ghi đúng các trường của danh sách provider theo ADR-023 và ADR-032; có schema cấu hình chỉ gồm các lớp ở phía agent (ADR-025), với nhóm `http` theo đặc tả HTTP API, danh sách mẫu file bí mật, shell profile và thiết lập theo dự án; có schema `secrets.json` (ADR-032); event có payload đầy đủ cho từng loại; có quy tắc version `shiro_api`; các bổ sung contract ở [ISSUES I-23](../ISSUES.md#i-23) được chấp nhận hoặc từ chối có lý do. Mọi ví dụ config, manifest và artifact trong docs viết bằng JSON theo ADR-031.

## 2. Description

contracts.md đang là Draft 0.1: mọi schema là `[ĐỀ XUẤT]`, ví dụ viết bằng YAML/JSON chỉ để minh hoạ. Định dạng file chính thức đã chốt là JSON (ADR-031, đóng OQ-09 ngày 2026-11-28). [Step 016](STEP_016_contracts_as_code.md) sẽ chuyển contracts v1 thành dataclass và JSON Schema; [Step 018](STEP_018_layered_config.md), [Step 041](STEP_041_default_agent_prompt.md), [Step 047](STEP_047_plugin_loader.md) dùng định dạng config và manifest. Vì vậy bảng trường phải đủ chặt để sinh được schema mà không phải suy diễn.

Đầu vào: trạng thái cuối ADR-005 và ADR-010 (cả hai `Accepted` ngày 2026-11-28, [Step 002](STEP_002_owner_decisions.md)); đặc tả HTTP API theo ADR-024 ([Step 003](STEP_003_http_api_design.md)); event store và ADR đóng OQ-08 ([Step 004](STEP_004_research_agent_loop_state.md)); đề xuất tool interface, định dạng `edit`, tool cụ thể của nhóm tool cơ bản và ứng viên `pinned_extra` ([Step 005](STEP_005_research_tool_interface_edit.md)).

§7 đã đổi thành danh sách provider (ADR-023, 2026-11-28). Đã chốt: mỗi provider đúng một `api_key` dạng tham chiếu `env:NAME` hoặc `secret:NAME` (ADR-023, ADR-032), giá trị literal bị từ chối ở mọi lớp cấu hình; mỗi provider có trường `adapter` là tên plugin `provider` (mặc định `openai_compatible`; ADR-039 bỏ danh sách cố định). Contracts v1 ghi các quyết định này thành bảng trường, cùng `id`, `base_url`, `model` và `pinned_extra` (theo dõi của ADR-005), và §7 không còn `data_policy`. Với `pinned_extra`: lúc nạp config chỉ kiểm cú pháp tên (`group.tool`); việc tên có khớp tool đã đăng ký hay không được kiểm khi bắt đầu session — tên không khớp bị bỏ, có event cảnh báo, session vẫn chạy ([Step 031](STEP_031_tool_registry.md), [Step 048](STEP_048_tool_discovery.md)). Schema cấu hình cũng phải có danh sách mẫu file bí mật (ADR-023, [security](../../architecture/security.md) §4.5) và shell profile theo ADR-026: profile `powershell` (mặc định, chạy `powershell.exe` 5.1) hoặc `git_bash` (tuỳ chọn), đường dẫn executable ghi đè được trong cấu hình người dùng.

Các giá trị đã chốt khác phải vào schema: chế độ tự chủ `plan` | `ask` | `auto`, mặc định `ask` (ADR-028); tên theo ADR-029 — package `shiro`, thư mục `~/.shiro/`, tiền tố biến môi trường `SHIRO_`.

ADR-025: cấu hình và state chỉ ở phía agent, trong `~/.shiro/`. Shiro không đọc cấu hình từ repo đích, nên schema không có lớp dự án trong repo. Thứ tự lớp ([agent-runtime](../../architecture/agent-runtime.md) §4.3): mặc định → `~/.shiro/config.json` (gồm thiết lập theo từng dự án đặt ở phía agent, trong `~/.shiro/projects/<dự án>/`) → biến môi trường → options của request. Cách định danh dự án còn là `[ĐỀ XUẤT]` trong I-23 (ví dụ đường dẫn gốc repo đã chuẩn hoá hoặc URL remote git). Thông tin dự án như lệnh test và quy ước lấy từ `AGENTS.md`, là dữ liệu chứ không thuộc schema cấu hình; lệnh lấy từ đó vẫn qua Permission Gate.

ADR-031: JSON (UTF-8, `.json`) cho config, manifest và artifact có cấu trúc, đọc ghi bằng module `json` của thư viện chuẩn; Shiro ghi được file cấu hình (giao diện thêm provider, đặt key) bằng cách ghi file tạm rồi đổi tên. ADR-032: bố cục `~/.shiro/` (`config.json`, `secrets.json`, `projects/`, `sessions/`, `cache/`, `memory/`, `worktrees/`, `logs/`); `secrets.json` là object `{tên: key}`, chỉ user hiện tại đọc ghi được, không thuộc lớp cấu hình nào.

**Trong phạm vi:**
- Bảng trường cho §1–§11 (gồm §7 danh sách provider); mục cấu hình mới; schema `secrets.json`; payload event; `stages[].agent | team`; quy tắc version; định dạng id; thống nhất tên hook/event (I-15); rà danh sách I-23; chuyển ví dụ trong docs sang JSON.

**Ngoài phạm vi:**
- Code contracts và thư viện validate JSON Schema: [Step 016](STEP_016_contracts_as_code.md) ([ISSUES I-18](../ISSUES.md#i-18)).
- Bộ nạp cấu hình: [Step 018](STEP_018_layered_config.md). Đọc tham chiếu secret: [Step 017](STEP_017_secrets_redaction_logging.md). Model Registry: [Step 026](STEP_026_model_registry.md). Schema artifact kế hoạch (Requirements, Plan, TaskGraph): [Step 058](STEP_058_planning_artifacts.md).
- Giá trị mặc định của ngân sách và ngưỡng (OQ-12): [Step 012](STEP_012_baseline_and_thresholds.md). Tool nào vào `pinned_extra` của provider nào: [Step 008](STEP_008_research_provider_tool_calling.md), [Step 048](STEP_048_tool_discovery.md).

## 3. Tasks

1. Đọc đầu vào ở mục 2, cùng ADR-023 (kể cả khối cập nhật), ADR-024, ADR-025, ADR-026 (shell profile), ADR-028 (chế độ tự chủ mặc định), ADR-029 (tên package, thư mục, tiền tố env), ADR-031 (JSON) và ADR-032 (`~/.shiro/`, `secrets.json`).
2. Ghi vào contracts.md quy tắc chung của ADR-031: UTF-8, phần mở rộng `.json`, không có comment, mô tả từng khoá nằm trong trường `description` của JSON Schema; khoá không biết bị từ chối hay bỏ qua kèm cảnh báo (mục 4). Nêu cách xử lý frontmatter `SKILL.md` theo chuẩn Agent Skills (contracts §10, ADR-016), ví dụ parser tập con tối thiểu ở [Step 052](STEP_052_skills_system.md).
3. Schema `secrets.json` (ADR-032): object `{tên: key}`; tên khớp `^[A-Za-z_][A-Za-z0-9_]*$` `[ĐỀ XUẤT]`; giá trị là chuỗi khác rỗng; không thuộc lớp cấu hình nào, không bao giờ xuất hiện trong event, `status()`, log hay output của tool.
4. Với mỗi schema §1–§11 (tool group manifest, meta-tool, ToolResult, AgentSpec, team manifest, JobSpec/JobResult, provider và hồ sơ registry, workflow, event, skill, permission request/decision): thêm bảng theo khuôn ở mục 4; viết lại ví dụ bằng JSON. Xem xét mã lỗi `[ĐỀ XUẤT]` của Step 005 cho ToolResult §3.
5. §7 danh sách provider, theo mục 4: `id` (duy nhất trong danh sách); `base_url`; `model`; `api_key` đúng một tham chiếu `env:NAME` hoặc `secret:NAME`, literal bị từ chối ở mọi lớp (ADR-023, ADR-032); `adapter` là tên plugin `provider` (theo mẫu tên plugin, không có `enum`), mặc định `openai_compatible` (ADR-023, ADR-039); `pinned_extra` là danh sách tên tool dạng `group.tool`, cố định trong phiên (ADR-005) — schema chỉ kiểm cú pháp tên, không từ chối tên chưa có tool tương ứng; các trường hồ sơ còn lại (`tier`, `roles`, `context_window`, `max_output`, `pricing`, `capabilities`, `eval`). Chốt luôn các trường `[ĐỀ XUẤT]` mà Step sau ghi cho §7: `adapter_options` (thiết lập riêng của adapter, không chứa secret — Step 016, 018, 022–025) và `pricing.cache_write_per_mtok` (Step 016, 026). Ghi cách chọn provider đang dùng (khoá cấu hình hoặc tuỳ chọn request) để Runtime hiển thị được (ADR-023).
6. Thêm mục "Cấu hình" với schema cho 8 nhóm: provider (danh sách theo §7 và khoá chọn provider đang dùng); permission (chế độ `plan` | `ask` | `auto`, mặc định `ask` — ADR-028; luật allow/deny, denylist); budget (chỉ trường và kiểu; giá trị mặc định theo ADR đóng OQ-12 ở Step 012); paths (gốc `~/.shiro/` theo ADR-025 và ADR-029; bố cục theo ADR-032: `config.json`, `secrets.json`, `projects/`, `sessions/`, `cache/`, `memory/`, `worktrees/`, `logs/`; thư mục plugin); http (lấy từ đặc tả của Step 003 theo ADR-024: bind, port, cách phân phối token như kênh hoặc đường dẫn file token — không bao giờ chứa giá trị token; giới hạn body); plugins; file bí mật (danh sách mẫu mặc định theo security §4.5, ví dụ `.env`, `.env.*` trừ `.env.example`, `*.pem`, `*.key`, `*.pfx`, `id_rsa*`, cộng `~/.shiro/secrets.json` và đường dẫn file token của Step 003; cách khai báo ngoại lệ); shell (profile `powershell` | `git_bash`, mặc định `powershell` chạy `powershell.exe` 5.1; khoá ghi đè đường dẫn executable của từng profile trong cấu hình người dùng — ADR-026). Mỗi khoá ghi theo khuôn ở mục 4: lớp nào được đặt (mặc định, `~/.shiro/config.json`, thiết lập theo dự án, env, request — agent-runtime §4.3), request có được ghi đè không, giao diện có được ghi qua HTTP API không, có phải secret không. Lớp env chỉ đọc biến có tiền tố `SHIRO_` (ADR-029); quy tắc ánh xạ tên biến sang khoá (ví dụ `SHIRO_PERMISSION__MODE` → `permission.mode`) là `[ĐỀ XUẤT]` và được chốt trong Step này. Thêm vào danh sách cần chốt cùng chủ dự án (ghi kết quả vào I-23): khoá nào được đặt theo từng dự án ở phía agent và quy tắc định danh dự án.
7. Event §9: bảng payload đầy đủ cho từng loại event (22 loại hiện có trong 8 nhóm); `session_started` và `model_called` mang `id` provider và `model` đang dùng (ADR-023); quy tắc `schema` (số nguyên, tăng khi đổi không tương thích; reader gặp `schema` lớn hơn bản hỗ trợ thì từ chối — Step 019); định dạng và regex của id (session, job, artifact, approval, tool call); loại event dùng để cảnh báo khi bỏ tên `pinned_extra` không khớp lúc bắt đầu session. Thống nhất tên hook `session_end` với event `session_ended` (I-15) và ghi rõ hook và event là hai khái niệm khác nhau.
8. Rà toàn bộ danh sách bổ sung contract ở ISSUES I-23 (hiện gồm: event mới; `stages[].gates` và `NextAction` cho `on_limit: fail`; trạng thái handoff; tool điều khiển `submit_artifact`; `effects_classifier`; Protocol `ReviewRunner`; lưu trữ trong `~/.shiro/cache/` theo dự án; git hook của `git.commit`; trường provider; tên trường usage; khoá chọn provider; định danh dự án; mã lỗi và event cho resume; trường của PermissionRequest; `RuntimeHandle`; hardlink; …). Với mỗi mục: chấp nhận (thêm vào contracts v1, ghi Step đề xuất) hoặc từ chối hay hoãn (ghi lý do và Step xử lý). Ghi kết quả vào I-23 trong [ISSUES.md](../ISSUES.md).
9. Workflow §8: quy định mỗi stage có đúng một trong hai trường `agent` / `team`, ghi trong bảng trường và dưới dạng ràng buộc `oneOf`.
10. Quy tắc version `shiro_api`: giá trị của contracts v1; phân loại thay đổi tương thích và không tương thích (trước 1.0, thay đổi không tương thích tăng minor — header hiện tại); loader xử lý manifest có `shiro_api` khác (Step 047); quan hệ giữa `shiro_api` và `schema` của event.
11. Chuyển mọi khối ví dụ config, manifest và artifact trong `docs/` sang JSON: contracts.md, [overview](../../architecture/overview.md) §5, [planning-engine](../../architecture/planning-engine.md) §4.3, ví dụ trong file Step (ví dụ Step 056, 078). Frontmatter `SKILL.md` giữ nguyên theo chuẩn Agent Skills.
12. Ghi mục "Thay đổi so với 0.1" ở cuối contracts.md (gồm thay đổi §7 theo ADR-023 và ADR-032, các mục I-23 được chấp nhận). Đổi header thành "v1 · <ngày>". **Chủ dự án duyệt contracts v1**; ghi ngày duyệt và commit vào nhật ký mục 9.

## 4. Technical Requirements

**Khuôn bảng trường** (cột "Kiểu" dùng từ vựng JSON Schema; ràng buộc viết được thành JSON Schema 2020-12):

| Trường | Kiểu | Bắt buộc | Mặc định | Ràng buộc |
|---|---|---|---|---|
| `ok` | `boolean` | có | — | — |
| `error.code` | `string` | khi `ok` = false | — | `enum` các mã chuẩn ở §3 |
| `api_key` (§7) | `string` | tuỳ `adapter` | — | `pattern` `^(env\|secret):[A-Za-z_][A-Za-z0-9_]*$` (ADR-023, ADR-032; tập ký tự của NAME `[ĐỀ XUẤT]`) |
| `pinned_extra` (§7) | `array<string>` | không | `[]` | mỗi phần tử khớp cú pháp `group.tool`; không kiểm tool có tồn tại |

**Khuôn bảng khoá cấu hình:**

| Khoá | Kiểu | Mặc định | Lớp được đặt | Request ghi đè | Secret |
|---|---|---|---|---|---|

**Quy tắc:**
- Trường không biết trong manifest hoặc config: chọn báo lỗi hay bỏ qua kèm cảnh báo, và ghi rõ cho từng loại tài liệu.
- Ghi rõ giá trị mặc định được áp ở schema hay ở loader.
- Kiểu id và thời gian thống nhất trên mọi schema (ví dụ `ts` là ISO-8601 có múi giờ như ví dụ ở §9).
- Danh sách provider: `id` không trùng. `pinned_extra`: kiểm cú pháp lúc nạp config; kiểm khớp tool khi bắt đầu session, tên không khớp bị bỏ kèm event cảnh báo, session vẫn chạy (Step 031, 048); danh sách không đổi trong phiên.
- Không có lớp cấu hình, khoá hay đường dẫn nào đọc từ repo đích (ADR-025). Ngoại lệ duy nhất trong repo là dữ liệu git quản lý trong `.git` (ref checkpoint, metadata worktree), không thuộc schema cấu hình.

**Bảo mật:**
- Schema cấu hình không có trường chứa giá trị secret: `api_key` chỉ là tham chiếu `env:NAME` hoặc `secret:NAME`; giá trị key chỉ nằm trong biến môi trường hoặc `~/.shiro/secrets.json` (ADR-032); nhóm `http` chỉ mô tả cách phân phối token, không chứa token (security §4.5).
- Payload event không chứa secret, giá trị của `api_key` hay token HTTP; output lớn chỉ là tham chiếu artifact (giới hạn payload của Step 019).
- Danh sách mẫu file bí mật mặc định có trong schema, gồm `~/.shiro/secrets.json` và đường dẫn file token; ngoại lệ phải khai báo tường minh.

**Tương thích:**
- Không đổi ngữ nghĩa đã thống nhất (ADR `Accepted`, gồm ADR-005, ADR-010, ADR-023 đến ADR-032). Mọi thay đổi so với Draft 0.1 được liệt kê trong mục "Thay đổi so với 0.1".

## 5. Dependencies

**Step phụ thuộc:**
- [Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)](STEP_002_owner_decisions.md): ADR-005 và ADR-010 `Accepted` (meta-tool §2, `pinned_extra`, `delegate_targets` của AgentSpec §4); ADR-023 (danh sách provider §7, `api_key` dạng tham chiếu, `adapter`, file bí mật, hiển thị provider); ADR-025 (cấu hình và state chỉ ở `~/.shiro/`, không có lớp trong repo); ADR-026 (nhóm `shell`: profile `powershell` mặc định chạy `powershell.exe` 5.1, `git_bash` tuỳ chọn, ghi đè đường dẫn executable); ADR-028 (chế độ `plan` / `ask` / `auto`, mặc định `ask`); ADR-029 (package `shiro`, thư mục `~/.shiro/`, tiền tố env `SHIRO_`).
- [Step 003 – Thiết kế HTTP API v0 và chọn stack HTTP](STEP_003_http_api_design.md): đặc tả HTTP API theo ADR-024 — nhóm cấu hình `http` (bind, port, cách phân phối token — không bao giờ là giá trị token), đường dẫn file token cho danh sách mẫu file bí mật, endpoint quản lý provider và key (ADR-032), payload event phục vụ SSE.
- [Step 004 – Nghiên cứu T1: vòng lặp agent và state; chốt OQ-08](STEP_004_research_agent_loop_state.md): backend event log, chính sách fsync, cách xử lý đuôi hỏng — ảnh hưởng envelope và loại event §9.
- [Step 005 – Nghiên cứu T3: giao diện tool và định dạng edit](STEP_005_research_tool_interface_edit.md): đề xuất tham số `edit`/`read`, mã lỗi ToolResult, tool cụ thể của nhóm tool cơ bản, ứng viên `pinned_extra`.

**Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md).

**Quyết định cần có:** ADR-005, ADR-010, ADR-023, ADR-024, ADR-025, ADR-026, ADR-028, ADR-029 (đã có, Step 002); ADR-031 (JSON, đóng OQ-09) và ADR-032 (`~/.shiro/`, `secrets.json`), đã chốt ngày 2026-11-28; đặc tả HTTP API (Step 003); OQ-08 (Step 004). Cách định danh dự án chốt cùng I-23 trong Step này.

**Công cụ / môi trường:** Python stdlib (`json`) để parse thử ví dụ; không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Tài liệu | `docs/design/contracts.md` | v1: bảng trường §1–§11, §7 danh sách provider, mục cấu hình 8 nhóm chỉ ở phía agent (gồm thiết lập theo dự án), schema `secrets.json`, payload event, quy tắc version, định dạng id, ví dụ JSON, "Thay đổi so với 0.1" |
| Tài liệu | `docs/dev/ISSUES.md` | Kết luận cho I-15 và từng mục của I-23 |
| Tài liệu | `docs/architecture/overview.md`, `planning-engine.md` và các file có ví dụ config/manifest | Ví dụ viết bằng JSON (ADR-031) |

## 7. Acceptance Criteria

- [ ] AC1. Mọi khối ví dụ config, manifest và artifact trong contracts.md là JSON hợp lệ (`python -m json.tool` parse được); contracts.md ghi quy tắc chung của ADR-031 và cách xử lý frontmatter `SKILL.md`; có schema `secrets.json` theo ADR-032.
- [ ] AC2. contracts.md có header v1; mỗi mục §1–§11 có bảng 5 cột theo khuôn ở mục 4; không ô "Kiểu" hay "Bắt buộc" nào trống.
- [ ] AC3. §7 có bảng trường cho `id`, `base_url`, `model`, `api_key`, `adapter`, `pinned_extra` và các trường hồ sơ; `api_key` chỉ nhận `env:NAME` hoặc `secret:NAME`; `adapter` là chuỗi theo mẫu tên plugin, không có `enum`, mặc định `openai_compatible` (ADR-039); `pinned_extra` chỉ ràng buộc cú pháp tên và có ghi quy tắc kiểm khi bắt đầu session; `adapter_options` và `pricing.cache_write_per_mtok` có bảng trường hoặc lý do từ chối; ví dụ §7 chỉ dùng các trường trong bảng.
- [ ] AC4. Có mục cấu hình với đủ 8 nhóm (provider, permission, budget, paths, http, plugins, file bí mật, shell); mỗi khoá có đủ 6 cột theo khuôn; chế độ tự chủ có `enum` `plan` | `ask` | `auto` và mặc định `ask` (ADR-028); `shell` có profile `powershell` (mặc định, `powershell.exe` 5.1) | `git_bash` và khoá ghi đè đường dẫn executable (ADR-026); lớp env ghi tiền tố `SHIRO_` và quy tắc ánh xạ tên biến (ADR-029); nhóm paths theo bố cục ADR-032; không khoá nào chứa giá trị secret hay token; danh sách mẫu file bí mật mặc định có `~/.shiro/secrets.json` và đường dẫn file token. Thứ tự lớp chỉ gồm mặc định → `~/.shiro/config.json` (kể cả thiết lập theo dự án) → env → request; không có lớp hay khoá nào đọc từ repo đích; khoá theo dự án và quy tắc định danh dự án có kết luận (chốt hoặc hoãn kèm lý do) ghi trong I-23.
- [ ] AC5. Mục event có bảng payload cho cả 22 loại event hiện có ở §9 và cho mọi loại bổ sung (mỗi loại bổ sung có lý do); payload `session_started` và `model_called` có `id` provider và `model`; có loại event cảnh báo cho tên `pinned_extra` bị bỏ; có quy tắc `schema` và regex id.
- [ ] AC6. Mỗi mục trong danh sách I-23 có kết luận (chấp nhận / từ chối / hoãn, kèm lý do và Step) ghi trong ISSUES.md; mục được chấp nhận có trong contracts v1.
- [ ] AC7. Workflow §8 ghi ràng buộc đúng một trong `agent` / `team`; I-15 có kết luận ghi trong contracts.md.
- [ ] AC8. Có quy tắc version `shiro_api` và quan hệ với `schema` của event.
- [ ] AC9. `git grep -n -F '```yaml' -- docs/architecture docs/design docs/planning docs/testing docs/research docs/dev/steps` → rỗng (frontmatter `SKILL.md` nằm trong khối `markdown`); `git grep -n "OQ-09" -- docs/architecture docs/design docs/planning` chỉ còn tham chiếu tới ADR-031.
- [ ] AC10. Nhật ký mục 9 ghi ngày chủ dự án duyệt contracts v1 và commit tương ứng.

## 8. Testing

- **Unit / Integration:** Không áp dụng (Step tài liệu). Bảng trường là đầu vào để Step 016 sinh JSON Schema và test contract.
- **Lệnh:** tách từng khối ví dụ trong contracts.md ra file tạm và chạy `python -m json.tool <file>` → mọi khối parse được; các lệnh `git grep` ở AC9.
- **Kiểm tra thủ công:** với 4 ví dụ (AgentSpec, JobSpec, một provider §7, một event `model_called`), đối chiếu từng trường với bảng: mọi trường trong ví dụ có trong bảng, mọi trường bắt buộc trong bảng có trong ví dụ; ví dụ provider dùng `"api_key": "secret:…"` hoặc `"env:…"`; một ví dụ `pinned_extra` có tên chưa đăng ký vẫn hợp lệ theo schema.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-28 | NOT_STARTED | OQ-09 đóng bằng ADR-031 (JSON) và có ADR-032 (`~/.shiro/`, `secrets.json`): bỏ việc chọn định dạng, thêm schema `secrets.json` và việc chuyển ví dụ sang JSON; đổi tên Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn D, khối P1 |
| 2026-11-30 | NOT_STARTED | Theo ADR-039: `adapter` là tên plugin provider, bỏ `enum` |
