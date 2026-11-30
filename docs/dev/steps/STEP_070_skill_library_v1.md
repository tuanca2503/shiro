# Step 070 – Thư viện skill v1 theo lỗi eval

> **Giai đoạn:** E — Nâng cao · **Khối:** P5 — Testing & Self-Correction · **Phân loại:** Important · **Ánh xạ:** [skills-system](../../architecture/skills-system.md) §4.4, §10; OQ-05 (ADR-027); ADR-016; ADR-036
> **Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Thư viện skill được mở rộng bằng các skill theo stack MVP đã chốt ở ADR-027 (C#/.NET, PL/SQL Oracle, Python), `safe-refactoring`, `impact-analysis` và skill checklist review. Mỗi skill gắn với lỗi quan sát được trong báo cáo eval và có số đo trước/sau trên ít nhất 3 task liên quan. Skill không cải thiện trên các task đó bị gỡ.

## 2. Description

[skills-system.md](../../architecture/skills-system.md) §10: viết skill theo stack dựa trên lỗi thực tế quan sát được trong eval, không viết trước theo cảm tính. §4.4 xếp các skill dự kiến: theo stack (Important; MVP là `dotnet-webapi`, `plsql-oracle`, `python-service` theo ADR-027), `safe-refactoring`, `impact-analysis`, checklist cho vai trò reviewer. Ranh giới (§4.4, ADR-016): bước bắt buộc phải xảy ra là gate của runtime, không phải lời dặn trong skill; skill theo stack chứa quy ước và cạm bẫy, tool chứa hành động.

Stack theo ADR-027 (đóng OQ-05): C#/.NET, PL/SQL Oracle và Python; ở MVP danh sách stack của eval và của skill là một. PostgreSQL, React/React Native và C++ hoãn: Step này không viết skill cho các stack đó. Step 052 đã có loader và 3–5 skill đầu tiên rút từ báo cáo M2; Step này dùng thêm báo cáo M4 và các lần chạy eval của Phase 5.

**Trong phạm vi:** bảng lỗi → skill ứng viên; viết skill theo chuẩn Agent Skills; đo có/không skill; giữ hoặc gỡ; báo cáo.

**Ngoài phạm vi:**
- Thay đổi loader hay định dạng skill: Step 052.
- Gate bắt buộc (chạy test, kiểm phạm vi): Evaluation Engine (Step 035, 065, 067).
- Skill cho stack hoãn theo ADR-027: PostgreSQL, React/React Native, C++.

## 3. Tasks

1. Lập bảng lỗi từ báo cáo M2, M4 và các lần chạy eval gần nhất (Step 044): mỗi dòng có mã lỗi, mô tả, stack, số lần xuất hiện, id task và id lần chạy làm ví dụ. Chỉ lỗi có ≥2 lần xuất hiện mới được xét cho skill. Lưu ở `docs/research/skill-library-v1.md`.
2. Với mỗi lỗi, phân loại cách xử lý theo ADR-016: (a) cần gate (bước bắt buộc) → ghi đề xuất cho Evaluation, không làm skill; (b) thiếu hành động → đề xuất tool; (c) thiếu tri thức hoặc quy trình → ứng viên skill. Chỉ nhóm (c) đi tiếp.
3. Danh sách ứng viên (mỗi ứng viên phải trỏ tới ít nhất một mã lỗi nhóm (c)):
   - Theo stack MVP của ADR-027: ví dụ `dotnet-webapi` (C#/.NET), `plsql-oracle` (PL/SQL Oracle), `python-service` (Python); tên và phạm vi cuối cùng theo nhóm lỗi quan sát được.
   - `safe-refactoring`, `impact-analysis` (dùng `references` của `code_intel` nếu ADR OQ-07 có, `git log`, `search.grep`).
   - Checklist review cho vai trò reviewer (Step 069), nếu báo cáo của Step 069 cho thấy notes bỏ sót loại lỗi lặp lại.
   - Ứng viên không có lỗi tương ứng thì không viết.
4. Viết mỗi skill trong `python/skills/builtin/<skill>/SKILL.md` theo chuẩn Agent Skills (frontmatter `name`, `description`, `metadata.shiro-roles`; contracts §10), kèm `references/` khi cần. `description` đủ để model chọn đúng (skill được chọn qua mô tả ngắn ở L2). Script trong `python/scripts/` chỉ chạy qua `shell.run` và chịu Permission Gate; không chạy khi skill được nạp.
5. Rà nội dung từng skill: không chứa bước bắt buộc kiểu "phải chạy test trước khi finish" hay "không được sửa file ngoài phạm vi" — những điều đó là gate hoặc quy tắc trong prompt vai trò. Ghi kết quả rà cho từng skill vào báo cáo.
6. Giới hạn vai trò: cập nhật `skills` trong AgentSpec mặc định (Step 041) và AgentSpec reviewer (Step 069) để chỉ vai trò cần mới thấy skill.
7. Đo trước/sau cho từng skill: chọn ≥3 task liên quan (có nhãn stack hoặc loại lỗi tương ứng) trong eval; chạy mỗi task với skill bật và tắt, ≥3 lần mỗi cấu hình, cùng commit, model, ngân sách (benchmark §6). Đo: task success rate trên các task liên quan, số lần xuất hiện của lỗi mục tiêu, số lần `skill_load` (agent có nạp skill không), token và chi phí.
8. Luật giữ/gỡ (ghi vào báo cáo trước khi đo): giữ skill khi success rate trên các task liên quan cao hơn bản tắt vượt khoảng dao động, hoặc lỗi mục tiêu giảm vượt khoảng dao động mà success rate không giảm. Ngược lại thì gỡ: xoá thư mục skill và mọi tham chiếu tới nó (AgentSpec, tài liệu); ghi lại số đo và lý do gỡ trong báo cáo.
9. Kiểm danh sách tool gửi tới provider không đổi khi nạp skill (ADR-005): nội dung skill vào L5 dưới dạng tool result.
10. Cập nhật bảng §4.4 của skills-system.md với các skill được giữ.
11. Viết test theo mục 8 cho các skill được giữ.

## 4. Technical Requirements

**Định dạng và giới hạn:**
- `SKILL.md` qua loader của Step 052 không có cảnh báo; `name` khớp tên thư mục; `description` trong giới hạn độ dài của Step 052; nội dung trong giới hạn kích thước (skills-system §8: quá dài thì loader cắt, nên giữ dưới giới hạn).
- `metadata.shiro-roles` chỉ chứa id AgentSpec có thật.

**Hành vi:**
- Skill là văn bản tri thức; không thay thế tool hay gate (ADR-016).
- Nạp skill không đổi L0–L3 và không chạy process.

**Xử lý lỗi:** skill lỗi frontmatter bị loader bỏ qua kèm cảnh báo (Step 052); test của Step này fail nếu có cảnh báo như vậy với skill dựng sẵn.

**Bảo mật:**
- Skill dựng sẵn nằm trong repo lõi, là nguồn tin cậy (OQ-15); không chứa secret, URL nội bộ nhạy cảm hay code nội bộ không công khai ([ISSUES I-12](../ISSUES.md#i-12)).
- Script trong skill chịu Permission Gate như mọi lệnh.

**Giới hạn và hiệu năng:** chi phí đo được ước tính trước (số skill × ≥3 task × 2 cấu hình × ≥3 lần) và ghi trong báo cáo.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 044 – Chỉ số từ event log và eval runner](STEP_044_metrics_eval_runner.md): eval runner, chỉ số theo task và nhãn, đếm `skill_load`.
- [Step 052 – Skills loader và bộ skill đầu tiên (P3-06)](STEP_052_skills_system.md): loader, `skill_list` / `skill_load`, giới hạn theo vai trò, cách đo của bộ skill đầu tiên.

**Cổng giai đoạn:** [Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](STEP_064_phase4_exit_m4.md).

**Quyết định cần có:** ADR-027 (stack MVP: C#/.NET, PL/SQL Oracle, Python; danh sách eval và skill trùng nhau ở MVP); OQ-15 (nguồn skill tin cậy, Step 046).

**Công cụ / môi trường:** Windows; model thật; .NET SDK, Python và Oracle Database (cho task PL/SQL) để chạy task eval của ba stack MVP.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Skill | `python/skills/builtin/<skill>/` | Các skill được giữ sau khi đo |
| Cấu hình | AgentSpec mặc định và reviewer (cập nhật `skills`) | Giới hạn skill theo vai trò |
| Test | `python/tests/unit/skills/test_builtin_skills.py` | Frontmatter, giới hạn, vai trò, nạp không chạy process |
| Báo cáo | `docs/research/skill-library-v1.md` | Bảng lỗi, phân loại, số đo trước/sau, quyết định giữ/gỡ |
| Tài liệu | `docs/architecture/skills-system.md` §4.4 | Danh mục skill hiện có |

## 7. Acceptance Criteria

- [ ] AC1. Báo cáo có bảng lỗi (mã, stack, số lần, ví dụ) và mỗi skill ứng viên trỏ tới ít nhất một mã lỗi nhóm (c) có ≥2 lần xuất hiện.
- [ ] AC2. Mọi skill theo stack đều thuộc C#/.NET, PL/SQL Oracle hoặc Python (ADR-027); không có skill nào cho PostgreSQL, React/React Native hay C++.
- [ ] AC3. Với mỗi skill: bảng có/không skill trên ≥3 task liên quan × ≥3 lần, gồm success rate, số lần lỗi mục tiêu, số lần `skill_load`, token và chi phí; quyết định giữ/gỡ khớp luật ở Task 8.
- [ ] AC4. Skill bị gỡ: thư mục không còn; tìm tên skill trong `python/` cho 0 kết quả.
- [ ] AC5. Mỗi skill được giữ có kết quả rà Task 5 trong báo cáo: không chứa bước bắt buộc thuộc gate.
- [ ] AC6. `python/tests/unit/skills/test_builtin_skills.py`: mọi skill dựng sẵn nạp không có cảnh báo; `metadata.shiro-roles` chỉ chứa id AgentSpec có thật; nạp skill không tạo process con và không đổi danh sách tool gửi tới provider.
- [ ] AC7. `python -m pytest python/tests/unit/skills -q` pass; `ruff check .` và `ruff format --check .` sạch.

## 8. Testing

- **Unit:** frontmatter và giới hạn của mọi skill dựng sẵn; vai trò; nạp skill không chạy process và không đổi L0 (ScriptedProvider kiểm danh sách tool giữa các lượt).
- **Eval:** đo trước/sau theo Task 7 bằng eval runner, không chạy trong CI.
- **Lệnh:** `python -m pytest python/tests/unit/skills -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** một người thành thạo stack tương ứng (C#/.NET, PL/SQL Oracle, Python) đọc từng skill được giữ, xác nhận quy ước và cạm bẫy đúng với dự án của team.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P5 |
