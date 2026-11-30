# Step 033 – Tool group search và git chỉ đọc (P2-10 phần)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-10; OQ-07 (MVP); ADR-023; [tool-system](../../architecture/tool-system.md) §4.6, §9; [context-and-memory](../../architecture/context-and-memory.md) §4.4; [ISSUES I-07](../ISSUES.md#i-07); ADR-036
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Có tool group `search` (`grep`, `find_files`) và `git` chỉ đọc (`status`, `diff`, `log`, `show`, `blame`), đăng ký vào Tool Registry (Step 031). Lệnh ngoài chạy qua process runner (Step 028), output có giới hạn, output lớn thành artifact. File bí mật bị bỏ qua và không bao giờ được in ra (ADR-023). `search.grep` thuộc nhóm tool cơ bản nạp sẵn (ADR-005).

## 2. Description

Theo [context-and-memory](../../architecture/context-and-memory.md) §4.4, cách hiểu codebase ở MVP là cây thư mục, `search.grep` và đọc file theo dải dòng (OQ-07; repo map/LSP ở Step 062). Máy dev hiện chưa có `rg` ([ISSUES I-07](../ISSUES.md#i-07)), nên `grep` có hai backend: ripgrep nếu tìm thấy, và Python thuần làm dự phòng. Hai backend phải cho cùng kết quả trên cùng fixture.

Tool `git` chỉ đọc chạy `git` trực tiếp qua runner (không qua `shell.run`), nên effects là `read` và dùng được ở chế độ `plan`. Lệnh ghi (`git.commit`) thuộc [Step 063](STEP_063_undo_and_commit_policy.md).

File bí mật (ADR-023, [security](../../architecture/security.md) §4.5): so khớp bằng `is_secret_path` của Step 017 (có sẵn qua Step 028) với cùng danh sách mẫu mà Step 032 dùng.

**Trong phạm vi:**
- `search.grep` (backend ripgrep + Python), `search.find_files`.
- `git.status`, `git.diff`, `git.log`, `git.show`, `git.blame` với cờ an toàn cố định.
- Lọc file bí mật trong mọi kết quả.

**Ngoài phạm vi:**
- Đọc file: [Step 032](STEP_032_tools_operating_system.md). Lệnh git ghi và chính sách commit: Step 063.
- Kiểm version git tối thiểu lúc khởi động: [Step 029](STEP_029_workspace_path_checkpoint.md) (tool dùng kết quả đó).

## 3. Tasks

1. Tạo `python/plugins/tool_group/search/` (`manifest.json`, `__init__.py` với `SearchGroup`, `grep.py`, `backend_rg.py`, `backend_py.py`, `ignore.py`, `find_files.py`, `schemas/`) và `python/plugins/tool_group/git/` (`manifest.json`, `__init__.py` với `GitGroup`, `commands.py`, `parse.py`, `secret_filter.py`, `schemas/`).
2. Phát hiện ripgrep một lần khi dựng group: đường dẫn trong cấu hình `tools.search.rg_path`, nếu không có thì tìm trên `PATH` qua lớp platform (Step 028). Không thấy → backend Python, ghi `data.backend = "python"` trong mọi kết quả.
3. `grep{pattern, regex=true, glob?, path=".", context=0, max_results=200, case="smart"}`: `context` 0..10, `max_results` ≤ 1000, `case` ∈ `smart|sensitive|insensitive`. Kết quả mỗi dòng `path:line:text` (dòng ngữ cảnh `path-line-text`), đường dẫn tương đối dạng `/`, sắp theo đường dẫn rồi số dòng. `data = {backend, total_matches, returned, files_with_matches, skipped_secret}`. Vượt `max_results` → trả phần đầu, toàn bộ kết quả lưu artifact, `truncated=True`.
4. Backend ripgrep (`backend_rg.py`): chạy qua `ctx.runner` với argv cố định: `rg --json --no-config --hidden --no-require-git --no-ignore-global --no-ignore-parent --no-ignore-dot --no-ignore-exclude`, thêm `--glob !<thư mục bỏ qua>` cho `.git`, `.venv`, `node_modules`, `.shiro`, và `--glob !<mẫu>` sinh từ danh sách mẫu bí mật; `-F` khi `regex=false`; `-i`/`-s`/`-S` theo `case`; `-C n`. Phân tích output JSON (không phân tích văn bản, để đường dẫn có `:` không làm sai). Mã thoát 1 (không khớp) không phải lỗi; mã 2 → `execution_failed` kèm stderr.
5. Backend Python (`backend_py.py`): duyệt thư mục qua API workspace (Step 029), cùng quy tắc bỏ qua của task 4; `ignore.py` hiểu `.gitignore` ở mọi cấp ở mức cơ bản (comment, mẫu glob, hậu tố `/` cho thư mục, mẫu bắt đầu bằng `/`; không hỗ trợ `!` phủ định — ghi trong docstring); bỏ file nhị phân (NUL trong 8 KiB đầu); giải mã bằng `textfile.decode` của Step 032. `regex=false` → `re.escape`.
6. Khác biệt cú pháp regex: mẫu chỉ hợp lệ với một trong hai engine (lookaround, backreference) → `invalid_arguments` với thông báo nêu engine đang dùng. Mô tả tool khuyên dùng tập con chung.
7. `skipped_secret`: đếm file khớp mẫu bí mật trong phạm vi tìm bằng một hàm Python dùng chung cho cả hai backend, để hai backend báo cùng con số. Không đọc nội dung các file đó.
8. `find_files{pattern, path=".", max_results=500}`: `pattern` không có `/` → khớp theo tên file ở mọi cấp (`**/<pattern>`); có `/` → glob tương đối. Cùng quy tắc bỏ qua và lọc file bí mật; sắp xếp; vượt giới hạn → artifact.
9. `git` (`commands.py`): mọi lệnh chạy bằng argv (không qua shell) với tiền tố cố định `git --no-pager -c core.quotepath=off -c color.ui=never -c core.fsmonitor=false --no-optional-locks` (`--no-optional-locks` để `status` không ghi `.git/index`). `diff`, `show` thêm `--no-ext-diff --no-textconv`. Env: `GIT_TERMINAL_PROMPT=0`, cộng allowlist của Step 017.
10. Kiểm repo một lần mỗi session bằng `git rev-parse --is-inside-work-tree`. Không phải repo git, hoặc git không có/thấp hơn version tối thiểu của Step 029 → mọi tool `git.*` trả `tool_unavailable` với thông báo rõ (ví dụ "workspace không phải git repo").
11. Tham số và output:
    - `status{}` → `git status --porcelain=v1 -z --branch --untracked-files=all`; `data = {branch, entries: [{path, index, worktree, orig_path?}]}`.
    - `diff{staged=false, ref?, paths?, context=3, stat_only=false}` → `git diff [--cached] -U<context> [--stat] [<ref>] -- <paths>`.
    - `log{max_count=20, ref?, paths?}` (`max_count` ≤ 200) → `git log -n N --format=%H%x1f%an%x1f%aI%x1f%s`; `data.commits` có cấu trúc.
    - `show{ref, path?}` → `git show <ref>` hoặc `git show <ref>:<path>`.
    - `blame{path, start_line?, end_line?}` → `git blame --porcelain -L a,b -- <path>`; `data.lines` có commit, tác giả, ngày.
    `ref` và `paths` bắt đầu bằng `-` → `invalid_arguments` (chặn chèn tuỳ chọn). Mã thoát khác 0 → `execution_failed` kèm trích stderr.
12. Lọc file bí mật trong git (`secret_filter.py`): `show <ref>:<path>` và `blame` với `path` bí mật → `permission_denied`. Output của `diff` và `show <commit>` được tách theo header `diff --git a/<x> b/<y>`; phần của file bí mật bị thay bằng một dòng `diff of <path> hidden (secret file)`. `--stat` giữ tên file (không có nội dung).
13. Output lớn (vượt `output_limit_chars`, ví dụ diff 2 MB) → artifact + `truncated` theo Registry; `data` vẫn có danh sách file thay đổi.
14. Khai báo `ToolSpec`: mọi tool effects `[read]`; `pinned_candidate=True` chỉ cho `search.grep`; `PermissionHints.path_args` cho `path`/`paths`. Khai trong `manifest.json` của từng plugin; Runtime đăng ký qua loader (Step 095), plugin chỉ import `shiro.contracts`.
15. Viết test theo mục 8; fixture repo git tạo trong test bằng `git init` (không commit repo con vào repo Shiro).

## 4. Technical Requirements

**Interface** (schema rút gọn):

```python
# search.grep
{"pattern": str, "regex": bool = True, "glob": str | None, "path": str = ".",
 "context": int 0..10 = 0, "max_results": int 1..1000 = 200,
 "case": "smart" | "sensitive" | "insensitive" = "smart"}
# search.find_files
{"pattern": str, "path": str = ".", "max_results": int 1..2000 = 500}
# git.status {} · git.diff {"staged", "ref", "paths", "context", "stat_only"}
# git.log {"max_count", "ref", "paths"} · git.show {"ref", "path"} · git.blame {"path", "start_line", "end_line"}

class GrepBackend(Protocol):
    async def search(self, query: GrepQuery, ctx: ToolContext) -> list[GrepHit]: ...
def filter_secret_sections(diff_text: str, is_secret: Callable[[str], bool]) -> tuple[str, list[str]]: ...
```

**Hành vi:**
- Kết quả tất định: sắp theo đường dẫn và số dòng, không phụ thuộc thứ tự duyệt của backend.
- Tool không ghi gì vào workspace hay `.git` (kiểm bằng hash/mtime trong test).
- Runner (Step 028) áp timeout, giới hạn output và kill cây process; tool chỉ chọn argv.

**Xử lý lỗi:**
- Regex sai → `invalid_arguments`. Git lỗi (ref không tồn tại) → `execution_failed`. Repo không phải git → `tool_unavailable`.

**Bảo mật:**
- Không chạy qua shell, không ghép chuỗi lệnh; `ref`/`paths` không được bắt đầu bằng `-`.
- `--no-ext-diff`, `--no-textconv`, `core.fsmonitor=false` để cấu hình repo không chạy được lệnh tuỳ ý qua tool chỉ đọc.
- File bí mật: không trả nội dung qua `grep`, `find_files`, `show`, `diff`, `blame`.

**Giới hạn và hiệu năng:**
- `grep` trên repo 10 000 file: backend ripgrep < 2 giây, backend Python < 15 giây trên máy dev (ghi số đo vào nhật ký Step).
- Timeout mặc định: `grep` 30 giây, git 30 giây (cấu hình được).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 028 – Process runner trên Windows (P2-09 phần 1)](STEP_028_process_runner_windows.md): chạy `rg` và `git` bằng argv, timeout, giới hạn output, encoding, tìm chương trình trên `PATH`.
- [Step 029 – Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2)](STEP_029_workspace_path_checkpoint.md): duyệt thư mục cho backend Python và `find_files`, resolve đường dẫn, version git tối thiểu.
- [Step 031 – Tool Registry v0 và tool điều khiển cơ bản](STEP_031_tool_registry.md): `ToolSpec`, `ToolGroup`, `ToolContext`, giới hạn output và artifact.
- [Step 095 – Plugin loader v0: nạp plugin đi kèm từ manifest](STEP_095_plugin_loader_v0.md): định dạng manifest, nạp plugin `tool-group`.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** OQ-07 ở mức MVP (grep + đọc theo dải dòng); ADR-023 và danh sách mẫu file bí mật (Step 017); version git tối thiểu (Step 029, [ISSUES I-07](../ISSUES.md#i-07)).

**Công cụ / môi trường:** git trên Windows; ripgrep tuỳ chọn (test so sánh tự bỏ qua khi không có `rg`).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/plugins/tool_group/search/` | `grep` (2 backend), `find_files`, đọc `.gitignore` cơ bản |
| Module | `python/plugins/tool_group/git/` | 5 tool chỉ đọc, phân tích output, lọc file bí mật |
| Test | `python/tests/unit/tools/search/`, `python/tests/unit/tools/git/` | Unit test, test so sánh backend, test lọc bí mật |
| Fixture | `python/tests/fixtures/search/` | Cây thư mục mẫu có `.gitignore`, file ẩn, nhị phân, BOM, `.env` canary |

## 7. Acceptance Criteria

- [ ] AC1. Trên fixture `python/tests/fixtures/search/`, 10 truy vấn (literal, regex, 3 chế độ `case`, `glob`, `context=1`) cho output đã sắp xếp giống hệt giữa backend ripgrep và Python; test bị skip với lý do rõ khi máy không có `rg`, các test của backend Python vẫn chạy.
- [ ] AC2. Định dạng `path:line:text` với đường dẫn tương đối dạng `/`; 12 kết quả với `max_results=5` → trả 5, `data.total_matches == 12`, artifact chứa đủ 12 dòng.
- [ ] AC3. `.env` (chứa canary) và `certs/server.pem` không xuất hiện trong kết quả `grep` và `find_files` của cả hai backend; `data.skipped_secret == 2`; argv của `rg` (bắt bằng runner giả) chứa `--glob` loại trừ cho từng mẫu bí mật.
- [ ] AC4. `git.status` trên repo tạm trả đúng entry cho file sửa, file mới, file đổi tên; tên file tiếng Việt không bị escape; không output nào của `git.*` chứa mã ANSI (`\x1b[`).
- [ ] AC5. `git.status` không thay đổi `.git/index` (hash và mtime trước/sau bằng nhau).
- [ ] AC6. Commit sửa cả `app.py` và `.env` (canary): `git.diff` và `git.show HEAD` có hunk của `app.py`, có dòng `diff of .env hidden (secret file)`, chuỗi canary xuất hiện 0 lần; `git.show HEAD:.env` và `git.blame .env` → `permission_denied`.
- [ ] AC7. Workspace không phải git repo → cả 5 tool `git.*` trả `tool_unavailable`; diff 2 MB → artifact + `truncated`; `ref="--output=x"` → `invalid_arguments`.
- [ ] AC8. Mọi argv git (bắt bằng runner giả) bắt đầu bằng `git --no-pager -c core.quotepath=off -c color.ui=never`; effects của 7 tool đều `[read]`; chỉ `search.grep` có `pinned_candidate`.
- [ ] AC9. `python -m pytest python/tests/unit/tools/search python/tests/unit/tools/git -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** tham số và giới hạn; phân tích output JSON của `rg` từ mẫu ghi sẵn; `.gitignore` cơ bản; file nhị phân và BOM; lọc file bí mật; phân tích `status -z`, `log`, `blame --porcelain`; `filter_secret_sections` với diff nhiều file, file đổi tên, file nhị phân.
- **Integration:** repo git tạm thật (`git init`, commit, sửa file) cho 5 tool git; so sánh hai backend `grep` khi có `rg`.
- **Lệnh:** `python -m pytest python/tests/unit/tools/search python/tests/unit/tools/git -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** chạy `grep` trên chính repo Shiro bằng cả hai backend, so thời gian, ghi vào nhật ký.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2 |
| 2026-11-30 | NOT_STARTED | Theo ADR-037: plugin đi kèm ở `python/plugins/`, thêm phụ thuộc Step 095 |
