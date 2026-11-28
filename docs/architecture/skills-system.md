# Skills System

> Draft 0.1 · 2026-11-28 · Liên quan: ADR-016

## 1. Purpose

Cung cấp tri thức chuyên biệt và quy trình tái dùng được (ví dụ quy trình debug, quy ước PL/SQL của tổ chức) khi agent cần, mà không làm phình phần context thường trực.

## 2. Scope

- **Trong:** định nghĩa skill, định dạng, cách nạp, phân quyền theo vai trò, danh mục skill, ranh giới với Tool và Runtime.
- **Ngoài:** thực thi hành động (skill phải dùng tool để hành động).

## 3. Responsibilities

1. Nạp metadata của skill (tên, mô tả).
2. Cung cấp `skill_list` và `skill_load`.
3. Giới hạn skill theo AgentSpec hoặc team.
4. Cho phép skill đi kèm tài nguyên (tài liệu tham chiếu, template, script).

## 4. Architecture

### 4.1 Phân tầng năng lực `[ĐỀ XUẤT · ADR-016]`

| Tầng | Định nghĩa | Ví dụ | Ai kích hoạt |
|---|---|---|---|
| Runtime | Chức năng tất định, luôn chạy | Nén context, retry, phục hồi lỗi, ngân sách | Lõi |
| Tool | Hành động có hiệu ứng, có schema | Ghi file, chạy lệnh | Model gọi |
| Skill | Tri thức hoặc quy trình dạng văn bản | Quy trình debug, quy ước migration | Model nạp khi cần |
| Team role | Prompt vai trò + quyền + model | Analyst, Tester, Reviewer | Workflow hoặc PM |

Không mặc định biến mọi chức năng thành skill.

### 4.2 Định dạng `[ĐỀ XUẤT]`

Theo chuẩn mở Agent Skills: thư mục chứa `SKILL.md` (frontmatter `name`, `description`), kèm tuỳ chọn các thư mục `python/scripts/`, `references/`, `assets/`. Nhờ đó tái dùng được skill từ hệ sinh thái.

### 4.3 Nạp theo nhu cầu

- Lúc khởi động, chỉ tên và mô tả của skill được đưa vào tầng L2.
- `skill_load(name)` trả nội dung `SKILL.md` dưới dạng tool result, không làm đổi tool definitions.
- Tài nguyên phụ được đọc bằng `operating_system.read`.
- Script trong skill chạy qua `shell.run` và chịu Permission Gate như mọi lệnh khác. Script không tự chạy khi skill được nạp.

### 4.4 Danh mục và cách hiện thực từng năng lực

| Năng lực | Hiện thực | Ưu tiên |
|---|---|---|
| A. Repository exploration | Skill `explore-repository` + tool fs/search | Core |
| A. Codebase mapping, symbol search | Tool `code_intel` | Important |
| A. Dependency analysis | Skill theo hệ sinh thái (`deps-python`, `deps-dotnet`…) | Important |
| A. Architecture understanding | Vai trò trong team phân tích + skill `architecture-survey` | Important |
| A. Impact analysis | Skill `impact-analysis` (dùng `references`, git log) | Important |
| B. Requirement analysis, task decomposition, technical design, implementation planning | Vai trò PM/phân tích + skill chứa khuôn artifact | Core |
| B. Dependency planning, progress tracking | Planning Engine | Core |
| C. Code generation, editing | Năng lực nền của model + tool fs; không cần skill | Core |
| C. Refactoring | Skill `safe-refactoring` | Important |
| C. API, database, frontend, backend, integration | Skill theo stack: `dotnet-webapi`, `plsql-oracle`, `postgresql`, `react`, `react-native`, `python-service`… | Important. MVP: `dotnet-webapi`, `plsql-oracle`, `python-service` (ADR-027); các stack khác hoãn |
| D. Error analysis, log analysis, debugging | Skill `systematic-debugging` | Core |
| D. Unit, integration, regression testing | Skill theo framework + tool `build_test` | Core |
| D. End-to-end testing, performance testing | Skill + tool chuyên dụng | Advanced |
| E. Code review, architecture review | Vai trò reviewer + skill checklist | Important |
| E. Static analysis | `build_test.run_lint` | Important |
| E. Security analysis, performance optimization, documentation | Skill | Advanced |
| F. Terminal, filesystem, git, package, build, browser, MCP | Tool (xem `tool-system.md`) | Theo từng tool |
| G. Context compression, long-running task, memory, retry, failure recovery, self-evaluation | Runtime và Evaluation Engine | Core |
| G. Multi-agent orchestration | Runtime + team plugin | Phase 6 |

**Ranh giới:**
- Bước nào bắt buộc phải xảy ra (ví dụ chạy test trước khi kết thúc) là gate của runtime, không phải một lời dặn trong skill.
- Skill theo stack chứa quy ước và cạm bẫy của stack đó; tool chứa hành động.
- Team role quyết định *ai làm*; skill hướng dẫn *làm thế nào*.

## 5. Interfaces

- `skill_list(filter?) -> [{name, description}]`
- `skill_load(name) -> {content, resources[]}`
- Định dạng frontmatter: `contracts.md` §10.

## 6. Dependencies

Plugin loader, Context Manager, Tool System.

## 7. Data Flow

Thư mục skill → metadata → L2 → `skill_load` → nội dung vào L5 → agent hành động bằng tool.

## 8. Failure Handling

- Skill không tồn tại hoặc bị cấm với vai trò hiện tại → trả lỗi có cấu trúc.
- Skill quá dài → cắt bớt và gợi ý đọc từng phần.

## 9. Security Considerations

Skill là văn bản được đưa thẳng vào context, vì vậy chỉ nạp skill từ nguồn tin cậy (OQ-15).

## 10. Implementation Considerations

- Skill thuộc Phase 3. MVP ở Phase 2 chạy được mà không cần skill.
- Viết skill theo stack dựa trên các lỗi thực tế quan sát được trong eval, không viết trước theo cảm tính.

## 11. Open Questions

OQ-15. (OQ-05 đã đóng bằng ADR-027.)