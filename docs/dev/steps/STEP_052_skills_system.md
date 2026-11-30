# Step 052 – Skills loader và bộ skill đầu tiên (P3-06)

> **Giai đoạn:** B — Plugin hoá và nhóm công việc · **Khối:** P3 — Tool System & Skills · **Phân loại:** Important · **Ánh xạ:** P3-06; ADR-016; ADR-027 (đóng OQ-05); OQ-15; [skills-system](../../architecture/skills-system.md); [contracts](../../design/contracts.md) §10; [context-and-memory](../../architecture/context-and-memory.md) §4.1; ADR-036
> **Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Agent nạp được tri thức và quy trình theo nhu cầu bằng skill theo chuẩn Agent Skills: lúc khởi động chỉ tên và mô tả của skill được phép vào L2; `skill_load` trả nội dung `SKILL.md` dưới dạng tool result mà không đổi tool definitions; quyền dùng skill giới hạn theo `AgentSpec.skills` và vai trò. Có 3–5 skill đầu tiên, mỗi skill nhắm vào một lỗi thật quan sát được trong báo cáo M2 (Step 045).

## 2. Description

**Theo ADR-036:** Step 045 (báo cáo M2) ở giai đoạn D; bộ skill đầu chọn theo lỗi quan sát ở smoke eval (Step 042), chọn lại theo báo cáo M2 ở Step 070.

[skills-system](../../architecture/skills-system.md) §4.2–§4.3 (ADR-016): skill là thư mục có `SKILL.md` (frontmatter `name`, `description`, `metadata.shiro-roles`) và tuỳ chọn `python/scripts/`, `references/`, `assets/`; skill không tự thực thi; tài nguyên phụ đọc bằng `operating_system.read`; script chạy bằng `shell.run` qua Permission Gate và không tự chạy khi nạp. §10: viết skill theo lỗi thực tế trong eval, không viết trước theo cảm tính.

Stack của skill theo ADR-027 (đóng OQ-05): C#/.NET, PL/SQL Oracle (stack đặc thù của team), Python; hoãn PostgreSQL, React/React Native, C++. Ở MVP danh sách skill dùng chung với danh sách eval; tách danh sách hoặc đổi stack cần ADR mới.

Hai điểm cần giải quyết so với kiến trúc hiện tại `[ĐỀ XUẤT]`:
- **Đọc tài nguyên ngoài workspace:** thư mục skill nằm ngoài `workspace_root`, nên chính sách đường dẫn của Step 029 sẽ chặn `operating_system.read`. Đề xuất: workspace API có thêm danh sách root chỉ đọc (thư mục skill đã qua kiểm tin cậy), chỉ áp cho thao tác đọc, liệt kê, tìm kiếm; ghi vẫn chỉ trong `workspace_root`. Đề xuất này đã ghi ở [ISSUES I-23](../ISSUES.md#i-23) để Step 010 chốt.
- **Phân lớp:** `skill_list`/`skill_load` là tool điều khiển của plugin đi kèm `tool-group:skills` (`python/plugins/tool_group/skills/`, ADR-037), có `controls: ["skills"]`; plugin đọc catalog skill qua dịch vụ trong `ToolContext`, không import `python/skills` hay `python/tools` ([ISSUES I-05](../ISSUES.md#i-05)).

**Trong phạm vi:**
- Đọc và validate `SKILL.md`; handler `kind: skill` cho loader của Step 047 (tin cậy nguồn theo ADR OQ-15).
- `SkillRegistry`: lọc theo vai trò, danh mục cho L2, `load`.
- Tool điều khiển `skill_list`, `skill_load`; root chỉ đọc cho tài nguyên skill.
- 3–5 skill đầu tiên trong `python/plugins/skill/`.

**Ngoài phạm vi:**
- Thư viện skill v1 có số đo trước/sau: [Step 070](STEP_070_skill_library_v1.md).
- Skill đi kèm team (`skills_dir` của team manifest): [Step 076](STEP_076_team_registry_plugins.md).
- Biến bước bắt buộc (chạy test trước khi kết thúc) thành skill: không làm; đó là gate của runtime (skills-system §4.4).

## 3. Tasks

1. Đọc skills-system, contracts v1 §10, ADR OQ-15 (Step 046), quyết định ngôn ngữ prompt của Step 041 (ISSUES I-16), và phần phân tích lỗi của báo cáo M2 (Step 045). Kiểm lại spec Agent Skills tại thời điểm làm (ràng buộc `name`, `description`, kiểu của `metadata`) và ghi version/ngày tra cứu vào docstring đầu `python/skills/loader.py`.
2. Trong `python/skills/loader.py`, hiện thực `parse_skill_dir(path) -> SkillMeta`:
   - Tách frontmatter giữa hai dòng `---` ở đầu file. Cấu hình dùng JSON (ADR-031) nên dự án không có thư viện YAML; viết parser cho tập con dùng trong frontmatter (cặp `key: value` một cấp, chuỗi có/không ngoặc, map `metadata:` một cấp, list dạng `[a, b]`) và từ chối mọi cú pháp khác `[ĐỀ XUẤT]` (không thêm dependency chỉ để đọc frontmatter — ADR-019).
   - Validate theo spec: `name` 1–64 ký tự, chữ thường/số/gạch nối, không bắt đầu/kết thúc bằng gạch nối, trùng tên thư mục; `description` 1–1024 ký tự.
   - `metadata.shiro-roles`: nhận list hoặc chuỗi các id cách nhau bởi khoảng trắng; vì spec có thể quy định giá trị `metadata` là chuỗi, skill mẫu viết dạng chuỗi để tương thích công cụ kiểm của hệ sinh thái `[ĐỀ XUẤT · ISSUES I-23]`.
   - Liệt kê tài nguyên trong `python/scripts/`, `references/`, `assets/` (độ sâu ≤3, ≤200 file), bỏ file khớp `is_secret_path` (Step 017).
3. Đăng ký `KindHandler` cho `skill` vào loader của Step 047: thư mục có `SKILL.md` trong nguồn được phép; digest và bản ghim như plugin khác; skill lỗi bị bỏ kèm `plugin_failed` và lý do.
4. Trong `python/skills/registry.py`, hiện thực `SkillRegistry` (interface ở mục 4). Skill hiển thị với agent khi: tên có trong `AgentSpec.skills`, và `shiro-roles` rỗng hoặc chứa `agent.id`. `catalog(agent)` trả tên + mô tả, sắp theo tên, tổng không vượt trần token cho L2 (mặc định 2.000 token ước lượng `[ĐỀ XUẤT]`); vượt thì cắt mô tả và thêm "…".
5. Nối danh mục skill vào L2 qua dữ liệu Core truyền cho Context Manager (Step 036), cùng chỗ với danh mục tool group; nội dung `SKILL.md` không bao giờ vào L0–L4.
6. Trong plugin `python/plugins/tool_group/skills/`, tạo hai tool điều khiển `skills.list`, `skills.load` (alias `skill_list`, `skill_load`; effects `[read]`), đi qua `ToolRegistry.dispatch` và Gate như mọi tool:
   - `skill_list(filter?)` → `[{name, description}]` của skill hiển thị, `filter` là chuỗi con không phân biệt hoa thường.
   - `skill_load(name)` → `{content, resources[{path, kind, bytes}], truncated}`. Tên lạ → `invalid_arguments` (`field: /name`) + gợi ý tên gần nhất trong số skill được phép; skill tồn tại nhưng không được phép → `permission_denied`.
   - Hai tool có trong L0 khi agent có ≥1 skill hiển thị, quyết định khi session bắt đầu (danh sách tool cố định trong phiên).
7. Skill quá dài: phần thân `SKILL.md` vượt `skills.max_chars` (mặc định 20.000 ký tự `[ĐỀ XUẤT]`) → cắt ở ranh giới heading hoặc đoạn gần nhất dưới giới hạn, `truncated: true`, `hint` nêu đường dẫn và `start_line` để đọc tiếp bằng `operating_system.read`.
8. Mở rộng workspace API của Step 029 (`python/execution/workspace.py`): `extra_read_roots` chỉ đọc, chỉ gồm thư mục skill đã qua kiểm tin cậy của session; `operating_system.read`, `list_dir`, `glob`, `search.grep` chấp nhận đường dẫn trong các root này; mọi thao tác ghi vẫn chỉ trong `workspace_root`; quy tắc bỏ qua file bí mật vẫn áp. Cập nhật execution-engine §4.1.
9. Script của skill: `skill_load` không chạy gì; model chạy script bằng `shell.run` với đường dẫn tuyệt đối trả trong `resources`, qua Gate như mọi lệnh (effects `exec`).
10. Chọn 3–5 skill từ phân tích lỗi M2 trong danh sách ứng viên: `systematic-debugging`, `explore-repository`, và một skill cho mỗi stack của ADR-027: `dotnet-testing` (C#/.NET: `dotnet test`, filter, đọc TRX), `plsql-oracle` (quy ước và cạm bẫy PL/SQL Oracle, cách kiểm thử package), `python-testing` (pytest). Ưu tiên theo tần suất lỗi trong báo cáo M2; ứng viên chưa có lỗi quan sát được thì chuyển sang Step 070 và ghi lý do. Mỗi skill: `SKILL.md` viết theo ngôn ngữ đã chốt cho prompt (Step 041), có `metadata.shiro-target-failure` trỏ tới mục lỗi cụ thể trong báo cáo M2 `[ĐỀ XUẤT]`, không chứa bước bắt buộc mà runtime đã kiểm.
11. Thêm các skill đã chọn vào `skills` của AgentSpec mặc định (`python/runtime/defaults/agents/`, Step 041). Vì L2 đổi, chạy smoke eval theo quy tắc của Step 041.
12. Cập nhật skills-system §4.3, §5 (định dạng trả về, root chỉ đọc, `shiro-roles` dạng chuỗi) và contracts §10 nếu khác; viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True, slots=True)
class SkillMeta:
    name: str
    description: str
    path: Path                     # thư mục skill
    roles: tuple[str, ...]         # từ metadata.shiro-roles
    resources: tuple[SkillResource, ...]
    digest: str
    source: str

class SkillRegistry:
    def register(self, meta: SkillMeta) -> None: ...
    def visible_for(self, agent: AgentSpec) -> tuple[SkillMeta, ...]: ...
    def catalog(self, agent: AgentSpec) -> tuple[SkillSummary, ...]: ...   # cho L2
    def load(self, name: str, agent: AgentSpec) -> SkillContent: ...       # {content, resources, truncated}

def parse_skill_dir(path: Path) -> SkillMeta: ...
```

**Hành vi:**
- `skill_load` trả nội dung trong `ToolResult` (vào L5); tool definitions và L0–L3 giữ nguyên bytes (ADR-005).
- Kết quả tất định: cùng thư mục skill cho cùng `catalog` và cùng `content`.
- Hai session dùng chung một `SkillRegistry` dựng từ cùng đầu vào không chia sẻ trạng thái thay đổi được.

**Xử lý lỗi:**
- Skill lỗi khi quét: bỏ qua, `plugin_failed`, lõi vẫn chạy. Lỗi khi `load` (file bị xoá sau khi quét, đọc lỗi): `ToolResult` `execution_failed`, không exception.

**Bảo mật:**
- Nội dung skill được đưa thẳng vào context, nên chỉ nạp từ nguồn tin cậy theo ADR OQ-15 (skills-system §9).
- Root chỉ đọc không mở quyền ghi; file bí mật trong thư mục skill không được liệt kê hay đọc.
- Script của skill không bao giờ tự chạy; mọi lần chạy đi qua Gate.

**Giới hạn và hiệu năng** (cấu hình được) `[ĐỀ XUẤT]`:
- `SKILL.md` ≤1 MiB khi quét; thân trả về ≤20.000 ký tự; danh mục L2 ≤2.000 token ước lượng; quét 100 skill < 500 ms.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 036 – Context Manager v0 (P2-08)](STEP_036_context_manager_v0.md): tầng L2 cho danh mục skill, tool result vào L5, đóng khung dữ liệu, ước lượng token.
- [Step 047 – Plugin loader và validate manifest (P3-01)](STEP_047_plugin_loader.md): quét nguồn được phép, kiểm tin cậy, digest, `KindHandler`.

**Phụ thuộc đã cắt (ADR-036):** Step 045: Step 045 (báo cáo M2) ở giai đoạn D; bộ skill đầu chọn theo lỗi quan sát ở smoke eval (Step 042), chọn lại theo báo cáo M2 ở Step 070.

**Cổng giai đoạn:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](STEP_042_mvp_e2e_integration.md).

**Quyết định cần có:** ADR OQ-15 (Step 046); ADR-027 (stack MVP: C#/.NET, PL/SQL Oracle, Python; danh sách skill dùng chung với eval); ngôn ngữ prompt (Step 041, I-16).

**Công cụ / môi trường:** ScriptedProvider cho test; model thật cho smoke eval (Step 044).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/skills/loader.py`, `python/skills/registry.py` | Đọc `SKILL.md`, `SkillRegistry`, handler `kind: skill` |
| Plugin | `python/plugins/tool_group/skills/` | Tool điều khiển `skill_list`, `skill_load` |
| Module | `python/execution/workspace.py` | `extra_read_roots` chỉ đọc |
| Skill | `python/plugins/skill/<skill>/SKILL.md` (+ `references/`, `python/scripts/` nếu cần) | 3–5 skill đầu tiên |
| Cấu hình | `python/runtime/defaults/agents/default.json` | Thêm skill vào AgentSpec mặc định |
| Test | `python/tests/unit/skills/`, `python/tests/unit/plugins/test_skills.py` | Unit và scripted-agent test |
| Fixture | `python/tests/fixtures/skills/` | Skill hợp lệ và skill lỗi |
| Tài liệu | `docs/architecture/skills-system.md`, `execution-engine.md` §4.1 | Định dạng trả về, root chỉ đọc |

## 7. Acceptance Criteria

- [ ] AC1. 5 skill fixture hợp lệ được đăng ký; mỗi skill lỗi (tên khác tên thư mục, có chữ hoa, dài 65 ký tự, `description` 1.025 ký tự, thiếu frontmatter, cú pháp frontmatter không hỗ trợ) bị bỏ với lý do riêng; skill hợp lệ khác vẫn được đăng ký.
- [ ] AC2. Trong kịch bản ScriptedProvider, request đầu tiên có tên + mô tả của đúng các skill hiển thị trong L2, và không request nào trước lời gọi `skill_load` chứa một dòng bất kỳ của thân `SKILL.md` (so chuỗi trên request đã ghi lại).
- [ ] AC3. Kịch bản 10 lượt có `skill_list` và 2 lần `skill_load`: sha256 của tool definitions giống nhau ở cả 10 request; nội dung skill nằm trong tool result.
- [ ] AC4. Agent không có skill trong `AgentSpec.skills`: `skill_list` không trả skill đó, `skill_load` → `permission_denied`. Skill có `shiro-roles: "test.worker"` với agent `code.worker` → cùng kết quả. Tên lạ → `invalid_arguments` có gợi ý.
- [ ] AC5. `operating_system.read` đọc được một file trong `references/` của skill theo đường dẫn trong `resources`; `operating_system.write` vào thư mục skill → bị chặn bởi chính sách đường dẫn; file `.env` đặt trong thư mục skill không có trong `resources` và không đọc được.
- [ ] AC6. `skill_load` một skill có `python/scripts/`: bộ đếm spawn của runner = 0. Chạy script đó bằng `shell.run` ở chế độ `ask` → có event `approval_requested`.
- [ ] AC7. Thân `SKILL.md` 50.000 ký tự → `content` ≤20.000 ký tự, `truncated: true`, `hint` có đường dẫn và `start_line`.
- [ ] AC8. `python/plugins/skill/` có 3–5 skill qua được loader; mỗi skill có `metadata.shiro-target-failure` trỏ tới một mục lỗi trong báo cáo M2; bảng "skill → lỗi M2" ghi trong bằng chứng ở mục 9; AgentSpec mặc định liệt kê các skill này.
- [ ] AC9. Smoke eval (Step 044) chạy ≥3 lần với skill bật; tỷ lệ thành công không thấp hơn kết quả smoke của M2 quá biên dao động đặt ở Step 012; số liệu ghi trong bằng chứng.
- [ ] AC10. `python -m pytest python/tests/unit/skills python/tests/unit/plugins/test_skills.py python/tests/unit/execution -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/skills` không import `python/tools`, `python/context`).

## 8. Testing

- **Unit:** parser frontmatter (tập con hợp lệ, cú pháp bị từ chối); ràng buộc `name`/`description`; `shiro-roles` dạng list và chuỗi; lọc theo vai trò; `catalog` (thứ tự, trần token); cắt skill dài; liệt kê tài nguyên bỏ file bí mật; `extra_read_roots` (đọc được, ghi bị chặn, đường dẫn thoát ra ngoài root bị chặn).
- **Scripted-agent:** AC2, AC3, AC6 với ScriptedProvider ghi lại request.
- **Lệnh:** `python -m pytest python/tests/unit/skills python/tests/unit/plugins/test_skills.py -q`; `ruff check .`; `ruff format --check .`; smoke eval theo hướng dẫn của Step 044.
- **Kiểm tra thủ công:** đọc từng `SKILL.md` đầu tiên, xác nhận nhắm đúng lỗi M2 đã ghi và không lặp lại quy tắc đã có trong prompt vai trò.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn B, khối P3; Bỏ phụ thuộc Step 045 |
