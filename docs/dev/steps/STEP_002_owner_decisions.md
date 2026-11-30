# Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P1 — Research & Architecture · **Phân loại:** Core · **Ánh xạ:** P1-02; OQ-01..OQ-05, OQ-11, OQ-18; ADR-005, ADR-010; [open-questions](../../open-questions.md) §A, §B; [decisions](../../design/decisions.md); ADR-036
> **Cổng giai đoạn:** Không áp dụng (đã hoàn thành) · **Cập nhật:** 2026-11-30

## 1. Objective

Mỗi câu hỏi chặn Phase 2 thuộc Step này có câu trả lời của chủ dự án, được ghi thành ADR `Accepted`, và dòng OQ tương ứng trong open-questions.md được đánh dấu "**Đã chốt**". Kết quả ngày 2026-11-28: cả 7 OQ trong phạm vi đã đóng — OQ-01 (ADR-023), OQ-02 (ADR-005), OQ-03 (ADR-010), OQ-04 (ADR-026), OQ-05 (ADR-027), OQ-11 (ADR-028), OQ-18 (ADR-029); cùng ngày có thêm ADR-024 (đóng OQ-25) và ADR-025.

## 2. Description

Roadmap đặt điều kiện chuyển Phase 1: OQ-01..05 đã đóng, ADR-005 và ADR-010 có trạng thái cuối ([roadmap](../../planning/roadmap.md) Phase 1). Nhiều Step sau dùng các quyết định này: provider (Step 008, 011, 012, 022, 026), shell trên Windows (Step 007, 028, 034, 041), stack cho eval và skill (Step 006, 011, 052), chế độ tự chủ mặc định (Step 030, 038, 040), tên package và thư mục (Step 003, 010, 017, 018, 019).

Quyết định của chủ dự án ngày 2026-11-28 (đã ghi vào docs):
- OQ-01 → ADR-023: agent chạy cục bộ; cấu hình là danh sách provider (`base_url`, `model`, `api_key`), model local chỉ là một provider; người dùng chọn provider để kiểm soát việc gửi code; bỏ `data_policy`; giữ hiển thị provider đang dùng và mặc định bỏ qua file bí mật. Khối "Cập nhật 2026-11-28" của ADR-023 chấp nhận I-19 (`api_key` dạng `env:NAME`), I-20 (trường `adapter`, mặc định `openai_compatible`) và I-22 (Gate hỏi lại khi lệnh nhắc tới file bí mật; output mọi tool qua Redactor).
- OQ-02 → ADR-005 `Accepted`: meta-tool cố định + nhóm tool cơ bản nạp sẵn (đọc/ghi/sửa file, chạy lệnh, tìm kiếm); theo dõi `pinned_extra` theo từng provider.
- OQ-03 → ADR-010 `Accepted`: agent là đơn vị duy nhất, giao việc là tool `delegate`; không cứng hoá PM/team/worker, chỉ cung cấp template cấu hình.
- OQ-04 → ADR-022 (nền tảng Windows native, commit f9d5576) và ADR-026: tool `shell` có `profile`, mặc định `powershell.exe` 5.1 có sẵn trên Windows (không cài thêm gì, không cần `pwsh` 7), Git Bash tuỳ chọn; sandbox giai đoạn đầu là xin phép trước lệnh + Job Object; nâng lên restricted token hoặc tài khoản riêng khi public.
- OQ-05 → ADR-027: C#/.NET, PL/SQL Oracle (stack đặc thù của team), Python (dùng trước để kiểm chứng khung eval); hoãn PostgreSQL, React/RN, C++; danh sách eval và skill dùng chung ở MVP.
- OQ-11 → ADR-028: ba chế độ `plan` / `ask` / `auto`, mặc định `ask`; UX phê duyệt theo security §4.4; chạy không giám sát thì `ask` → `blocked`.
- OQ-18 → ADR-025 (vị trí: cấu hình và state chỉ ở `~/.shiro/`, không đọc cấu hình từ repo đích) và ADR-029 (package `shiro`, thư mục `~/.shiro/`; tiền tố env `SHIRO_`, ref `refs/shiro/…`, nhánh `shiro/<session>/<job>`).
- OQ-25 (không thuộc danh sách của Step này) → ADR-024; đặc tả HTTP API ở [Step 003](STEP_003_http_api_design.md).

Kế hoạch ban đầu có khảo sát máy của team (version PowerShell, Git) và khảo sát stack trước khi hỏi. Chủ dự án quyết định trực tiếp ngày 2026-11-28 nên hai khảo sát này không còn cần; các tiêu chí liên quan được thay bằng kết quả quyết định (mục 7, nhật ký mục 9).

**Trong phạm vi:**
- OQ-01, OQ-02 (ADR-005), OQ-03 (ADR-010), OQ-04 (phần còn lại sau ADR-022), OQ-05, OQ-11, OQ-18: ghi ADR, đánh dấu OQ, cập nhật tài liệu thành phần.

**Ngoài phạm vi:**
- OQ-25: đã đóng bằng ADR-024; đặc tả ở [Step 003](STEP_003_http_api_design.md). OQ-08: [Step 004](STEP_004_research_agent_loop_state.md). OQ-09: đóng sau đó bằng ADR-031 (2026-11-28). OQ-12: [Step 012](STEP_012_baseline_and_thresholds.md).
- Phần "cần bổ sung" của ADR-010 (giới hạn độ sâu và số agent con, truyền context, quyền kế thừa — [multi-agent](../../architecture/multi-agent.md) §4.8): [Step 072](STEP_072_delegate_subjobs.md).
- Cơ chế `pinned_extra`: đo ở [Step 008](STEP_008_research_provider_tool_calling.md), hiện thực ở [Step 048](STEP_048_tool_discovery.md). Bảng trường của `api_key`, `adapter` và cấu hình shell: ghi vào contracts v1 ở [Step 010](STEP_010_contracts_v1_config_format.md).
- Nghiên cứu sandbox: [Step 007](STEP_007_research_security_windows.md); nâng cấp sandbox: [Step 087](STEP_087_sandbox_windows.md).

## 3. Tasks

1. [Đã xong 2026-11-28] OQ-01 → ADR-023 `Accepted`, kèm khối cập nhật cho I-19, I-20, I-22; đã sửa security §4.1, §4.2, §4.5, §4.7; model-provider §4.4, §9; contracts §7; overview §3; agent-runtime §5; context-and-memory §9; benchmark §4.
2. [Đã xong 2026-11-28] OQ-02 → ADR-005 `Accepted`; đã sửa [tool-system](../../architecture/tool-system.md) §4.2, §4.6, §10.
3. [Đã xong 2026-11-28] OQ-03 → ADR-010 `Accepted`; đã sửa [agent-core](../../architecture/agent-core.md) §4.1, multi-agent §4.2, thêm §4.8.
4. [Đã xong — commit f9d5576] Phần nền tảng của OQ-04: Windows native, ADR-022.
5. [Đã xong 2026-11-28] Phần còn lại của OQ-04 → ADR-026; đã sửa [execution-engine](../../architecture/execution-engine.md) §4.4, §9, §11; [security](../../architecture/security.md) §4.8; tool-system §4.6, §11; [overview](../../architecture/overview.md) §10, §11. Khảo sát máy của team không còn cần: chủ dự án chọn trực tiếp `powershell.exe` 5.1.
6. [Đã xong 2026-11-28] OQ-05 → ADR-027; đã sửa [skills-system](../../architecture/skills-system.md) §4.4, §11; [benchmark](../../testing/benchmark-and-metrics.md) §4, §8. Khảo sát stack không còn cần: chủ dự án chốt trực tiếp ba stack.
7. [Đã xong 2026-11-28] OQ-11 → ADR-028; security §4.3 chuyển sang `[THỐNG NHẤT · ADR-028]`, §11 ghi OQ-11 đã đóng.
8. [Đã xong 2026-11-28] OQ-18 → ADR-025 (vị trí) và ADR-029 (tên); đã sửa [agent-runtime](../../architecture/agent-runtime.md) §4.1, §4.3, §9, §11; [lifecycle](../../design/lifecycle-and-data-flow.md) §6; overview §10.
9. [Đã xong 2026-11-28] open-questions.md: ô khuyến nghị của OQ-01, 02, 03, 04, 05, 11, 18 ghi `**Đã chốt** (ADR-xxx): …`.
10. [Đã xong 2026-11-28] Ghi nhật ký mục 9 cho các quyết định và cho việc thay khảo sát bằng quyết định trực tiếp. Các thay đổi ngày 2026-11-28 nằm ở commit ce3a41c.

## 4. Technical Requirements

**Trạng thái các OQ của Step (kiểm ngày 2026-11-28):**

| OQ | ADR | Nội dung chốt | Tài liệu đã sửa | Step dùng quyết định |
|---|---|---|---|---|
| OQ-01 | ADR-023 (+ khối cập nhật) | Danh sách provider do người dùng chọn; `api_key` dạng `env:NAME`; `adapter`; bỏ qua file bí mật | security, model-provider, contracts §7, overview, agent-runtime, context-and-memory, benchmark | 008, 011, 012, 018, 022, 026, 079 |
| OQ-02 | ADR-005 | Meta-tool cố định + nhóm tool cơ bản nạp sẵn; theo dõi `pinned_extra` | tool-system | 048 |
| OQ-03 | ADR-010 | Agent là đơn vị duy nhất; `delegate` là tool | agent-core, multi-agent | 072, 076, 077 |
| OQ-04 | ADR-022, ADR-026 | Windows native; `powershell.exe` 5.1 mặc định, Git Bash tuỳ chọn; sandbox giai đoạn đầu | execution-engine, security §4.8, tool-system, overview | 007, 028, 034, 041, 087 |
| OQ-05 | ADR-027 | C#/.NET, PL/SQL Oracle, Python; eval và skill dùng chung danh sách | skills-system, benchmark | 006, 011, 052, 053, 062, 070, 081 |
| OQ-11 | ADR-028 | Chế độ mặc định `ask`; UX phê duyệt theo security §4.4 | security §4.3, §4.4 | 030, 038, 040 |
| OQ-18 | ADR-025, ADR-029 | `~/.shiro/` ở phía agent; package `shiro`; tiền tố `SHIRO_` | agent-runtime, lifecycle, overview | 003, 010, 017, 018, 019 |

Cột "Step dùng quyết định" lấy theo [DEPENDENCIES](../DEPENDENCIES.md) §5.

**Quy tắc đã áp dụng khi ghi ADR:**
- Mỗi OQ có ADR riêng, theo khuôn Bối cảnh / Quyết định (ghi ngày và "đóng OQ-xx") / Hệ quả, và dòng ở bảng đầu decisions.md với trạng thái `Accepted (đóng OQ-xx, 2026-11-28)`.
- Quyết định ghi đúng ý chủ dự án; Hệ quả liệt kê tài liệu và phần việc bị ảnh hưởng.

**Bảo mật:**
- ADR và open-questions.md không chứa key, token hay URL có thông tin xác thực.

## 5. Dependencies

**Step phụ thuộc:** Không có.

**Cổng giai đoạn:** Không áp dụng (đã hoàn thành).

**Quyết định cần có:** Đây là Step chốt quyết định; chủ dự án đã trả lời đủ 7 OQ trong phạm vi ngày 2026-11-28.

**Công cụ / môi trường:** Không có yêu cầu riêng (chỉ sửa tài liệu).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| ADR | `docs/design/decisions.md` | ADR-005, ADR-010 `Accepted`; ADR-023, ADR-026, ADR-027, ADR-028, ADR-029 đóng các OQ trong phạm vi; ADR-025 cho vị trí cấu hình và state |
| Tài liệu | `docs/open-questions.md` | "**Đã chốt**" ở 7 dòng OQ-01, 02, 03, 04, 05, 11, 18 |
| Tài liệu | Các file ở cột "Tài liệu đã sửa" | Nhãn `[THỐNG NHẤT · ADR-xxx]`, nội dung và mục Open Questions khớp quyết định |

## 7. Acceptance Criteria

- [x] AC1. OQ-01, OQ-02, OQ-03 đã chốt: bảng đầu decisions.md có ADR-023 `Accepted (đóng OQ-01, 2026-11-28)`, ADR-005 `Accepted (đóng OQ-02, 2026-11-28)`, ADR-010 `Accepted (đóng OQ-03, 2026-11-28)`. Bằng chứng: bảng đầu docs/design/decisions.md và ba dòng "**Đã chốt**" tương ứng trong docs/open-questions.md, kiểm ngày 2026-11-28.
- [x] AC2. decisions.md có ADR `Accepted` đóng từng OQ-04, OQ-05, OQ-11, OQ-18, mỗi ADR có dòng ở bảng đầu và mục chi tiết đủ Bối cảnh / Quyết định / Hệ quả, ghi ngày chủ dự án xác nhận. Bằng chứng: ADR-026, ADR-027, ADR-028, ADR-029 ở bảng đầu decisions.md với trạng thái `Accepted (đóng OQ-xx, 2026-11-28)` và mục chi tiết tương ứng; ADR-026 ghi `powershell.exe` 5.1, ADR-029 ghi tên package và thư mục, tham chiếu ADR-025 cho vị trí.
- [x] AC3. Shell mặc định và stack MVP được chốt bằng quyết định trực tiếp của chủ dự án, thay cho khảo sát máy team và khảo sát stack. Bằng chứng: mục chi tiết ADR-026 (`powershell.exe` 5.1 mặc định, Git Bash tuỳ chọn, sandbox giai đoạn đầu) và ADR-027 (C#/.NET, PL/SQL Oracle, Python); dòng nhật ký mục 9 ghi việc thay thế.
- [x] AC4. open-questions.md có "**Đã chốt**" ở đủ 7 dòng OQ trong phạm vi. Bằng chứng: `git grep -n -E "^\| OQ-(0[1-5]|11|18|25) .*\*\*Đã chốt" -- docs/open-questions.md` trả 8 dòng: OQ-01, 02, 03, 04, 05, 11, 18 và OQ-25 (kiểm ngày 2026-11-28).
- [x] AC5. Không còn nhãn chờ các OQ này trong tài liệu thành phần. Bằng chứng: `git grep -n -E "OQ-(0[1-5]|11|18|25)( \(c\))?\]" -- docs/architecture docs/design docs/planning docs/testing` không có kết quả (exit code 1, kiểm ngày 2026-11-28).
- [x] AC6. Mục Open Questions của các tài liệu thành phần ghi OQ đã đóng bằng ADR nào. Bằng chứng: execution-engine §11 "(OQ-04 đã đóng bằng ADR-026.)", security §11, tool-system §11, skills-system §11 "(OQ-05 đã đóng bằng ADR-027.)", agent-runtime §11, overview §11, benchmark §8, kiểm ngày 2026-11-28.
- [x] AC7. Nhật ký mục 9 có một dòng cho mỗi đợt quyết định, kèm ID ADR. Bằng chứng: bảng nhật ký bên dưới (ADR-022 ở commit f9d5576; ADR-005, 010, 023 đến 029 ở commit ce3a41c).

## 8. Testing

- **Unit / Integration:** Không áp dụng (Step quyết định, chỉ sửa tài liệu).
- **Lệnh:** lệnh `git grep` ở AC4 và AC5; `git grep -n -E "^\| ADR-0(05|10|2[3-9]) " -- docs/design/decisions.md` → 9 dòng, mỗi dòng có `Accepted`.
- **Kiểm tra thủ công:** mỗi ID ADR nhắc trong open-questions.md và tài liệu thành phần có trong bảng đầu decisions.md với trạng thái `Accepted`.

## 9. Status

**Trạng thái:** COMPLETED

**Bằng chứng:** 2026-11-28: mọi OQ trong phạm vi đã đóng — OQ-01 (ADR-023), OQ-02 (ADR-005), OQ-03 (ADR-010), OQ-04 (ADR-026), OQ-05 (ADR-027), OQ-11 (ADR-028), OQ-18 (ADR-029); thêm OQ-25 (ADR-024) và ADR-025. Bằng chứng: bảng ADR trong design/decisions.md và các dòng "Đã chốt" trong open-questions.md (commit ce3a41c).

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-28 | IN_PROGRESS | Phần nền tảng của OQ-04 chốt bằng ADR-022 (Windows native): commit f9d5576 |
| 2026-11-28 | IN_PROGRESS | Chủ dự án trả lời: OQ-01 → ADR-023 `Accepted`; OQ-02 → ADR-005 `Accepted`; OQ-03 → ADR-010 `Accepted`; tài liệu thành phần đã sửa (commit ce3a41c) |
| 2026-11-28 | IN_PROGRESS | Chủ dự án chấp nhận I-19, I-20, I-22 (khối "Cập nhật 2026-11-28" của ADR-023) và chọn token bắt buộc cho mọi endpoint để xử lý I-21 (commit ce3a41c) |
| 2026-11-28 | IN_PROGRESS | Chủ dự án chốt OQ-25 bằng ADR-024 (đặc tả HTTP API ở Step 003) và vị trí cấu hình/state ở `~/.shiro/` bằng ADR-025 (I-26 không còn cần); commit ce3a41c |
| 2026-11-28 | IN_PROGRESS | Khảo sát máy team (PowerShell, Git) và khảo sát stack được bỏ: chủ dự án quyết định trực tiếp ngày 2026-11-28, không cần khảo sát. Các tiêu chí về khảo sát được thay bằng AC3 (kết quả quyết định) |
| 2026-11-28 | COMPLETED | OQ-04 → ADR-026, OQ-05 → ADR-027, OQ-11 → ADR-028, OQ-18 → ADR-029. Mọi OQ trong phạm vi đã đóng; bằng chứng: bảng ADR trong decisions.md, các dòng "Đã chốt" trong open-questions.md, lệnh `git grep` ở AC4, AC5 (commit ce3a41c) |
| 2026-11-30 | COMPLETED | Theo ADR-036: giai đoạn A, khối P1 |
