# Step 029 – Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-09; [execution-engine](../../architecture/execution-engine.md) §4.1, §4.3, §5, §8; OQ-22; [ISSUES I-07](../ISSUES.md#i-07), [I-11](../ISSUES.md#i-11), [I-23](../ISSUES.md#i-23); ADR-036
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Mỗi job có một `workspace_root`. Mọi đường dẫn tool đưa vào được phân giải theo quy tắc của Windows và bị chặn nếu thoát ra ngoài root. Tool truy cập file chỉ qua API của workspace, và API này giữ nguyên line ending và BOM khi ghi lại. Trước lần ghi đầu tiên của job, một checkpoint được tạo dưới ref riêng của git mà không đụng tới HEAD, index hay nhánh của người dùng; checkpoint khôi phục được đúng từng byte, kể cả xoá file mới, và cho biết job đã đổi những file nào.

## 2. Description

[execution-engine](../../architecture/execution-engine.md) §4.1: mọi đường dẫn được resolve (kể cả symlink) rồi kiểm có nằm trong root. §4.3: checkpoint là commit snapshot dựng từ index tạm, lưu dưới `refs/shiro/checkpoints/<session>/<job>/<n>`; không di chuyển `HEAD`, không tạo commit trên nhánh của người dùng, không đụng staging area; tạo trước thay đổi đầu tiên của job và trước mỗi lần hoàn tác. §8: repo không phải git → tắt checkpoint, chỉ chạy cấp 0, tuần tự, cảnh báo người dùng; dọn ref theo hạn giữ, không xoá ref của session còn resume được. [tool-system](../../architecture/tool-system.md) §5: plugin chỉ truy cập hệ thống qua `ctx`, không tự gọi `open`/`os`/subprocess.

ADR-025: state của Shiro (event log, artifact, log, file tạm) nằm trong `~/.shiro/` ở phía agent; Shiro không ghi file nào vào cây làm việc của repo đích ngoài thay đổi do tool của job yêu cầu. Ngoại lệ duy nhất là dữ liệu do git quản lý bên trong `.git` của repo: ref checkpoint `refs/shiro/checkpoints/...` và object của chúng (sau này thêm metadata worktree, Step 073). Ref này không nằm trong cây làm việc, không bị commit và mặc định không bị push.

Job cấp 0 sửa file trực tiếp trong cây làm việc chính và để thay đổi ở dạng chưa commit cho người dùng xem lại. Câu "ở chế độ tự động không sửa trực tiếp nhánh chính" của §4.3 còn hai cách hiểu ([ISSUES I-11](../ISSUES.md#i-11)), chốt cùng OQ-22 ở [Step 063](STEP_063_undo_and_commit_policy.md); Step này không commit lên nhánh nào. Nếu I-11 chọn "chế độ `auto` luôn chạy trong worktree", cần thêm một Step chèn sau Step này.

Đặc thù đường dẫn Windows (dữ liệu ca kiểm thử lấy từ [Step 007](STEP_007_research_security_windows.md)): không phân biệt hoa thường; UNC và tiền tố `\\?\`, `\\.\`, `\??\`; tên thiết bị (`CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, `LPT1`–`LPT9`, `CONIN$`, `CONOUT$`, kể cả khi có phần mở rộng); alternate data stream (`a.txt:s`, `a.txt::$DATA`); dấu chấm và khoảng trắng cuối tên bị Windows bỏ đi; đường dẫn tương đối theo ổ (`C:x`) và theo gốc ổ hiện tại (`\x`); tên 8.3 (`PROGRA~1`); symlink và junction. Theo ADR-022, lời gọi Win32 (`GetLongPathNameW`, `GetFinalPathNameByHandleW`) nằm trong `python/platforms/windows/paths.py`, không nằm trong `python/execution`.

Máy dev đang dùng git 2.17.1 ([ISSUES I-07](../ISSUES.md#i-07)): không có `git restore`/`git switch` (cần 2.23+). Vì vậy checkpoint chỉ dùng lệnh plumbing có sẵn từ lâu, và version tối thiểu được kiểm lúc khởi động.

**Trong phạm vi:**
- `resolve_path` và các thao tác đường dẫn Windows trong lớp platform.
- `Workspace`: `read_bytes`, `read_text` theo dải dòng, `write_text`, `move`, `delete`, `list_dir`, `glob`; hook checkpoint trước lần ghi đầu tiên.
- `CheckpointManager`: `checkpoint`, `restore`, `diff`, `list`, `prune`, kiểm git.

**Ngoài phạm vi:**
- Bỏ qua file bí mật khi đọc, liệt kê, tìm kiếm: tool ở [Step 032](STEP_032_tools_operating_system.md), [Step 033](STEP_033_tools_search_git_read.md) gọi `is_secret_path` của Step 017 trên đường dẫn đã phân giải. Kiểm `scope.write` của job: Permission Gate ([Step 030](STEP_030_permission_gate.md)).
- Endpoint hoàn tác và chính sách commit/push: [Step 063](STEP_063_undo_and_commit_policy.md). Worktree: [Step 073](STEP_073_worktree_lifecycle.md). Gắn lại khi resume: [Step 039](STEP_039_resume_recovery.md).

## 3. Tasks

1. Thêm vào Protocol `Platform` (`python/platforms/base.py`, Step 028) nhóm thao tác đường dẫn và hiện thực trong `python/platforms/windows/paths.py`: `classify_raw(raw) -> str | None` (vi phạm cú pháp trước khi chạm đĩa), `long_path(path)` (`GetLongPathNameW` cho phần đã tồn tại, nối phần chưa tồn tại), `final_path(path)` (resolve symlink và junction), `final_path_of_fd(fd)` (`GetFinalPathNameByHandleW` qua `msvcrt.get_osfhandle`), `is_inside(child, root)` (so sánh sau `casefold`, theo từng thành phần), `link_count(fd)`.
2. `python/execution/workspace.py`, `resolve_path(binding, path) -> Path | PolicyViolation`:
   1. `classify_raw` từ chối: UNC và mọi tiền tố `\\?\`, `\\.\`, `\??\`, `//?/`; `C:x`; `\x`; thành phần có `:` (ADS); thành phần là tên thiết bị (bỏ phần mở rộng, không phân biệt hoa thường); ký tự `<>"|?*` và ký tự điều khiển; thành phần (khác `.` và `..`) kết thúc bằng dấu chấm hoặc khoảng trắng (Windows bỏ đi, nên tên thật khác tên kiểm).
   2. Đường dẫn tương đối được nối với `workspace_root` (không bao giờ với thư mục hiện tại của process); chuẩn hoá `/` và `\`, xử lý `..`.
   3. `long_path` để mở tên 8.3; `final_path` để resolve symlink và junction ở mọi thành phần đã tồn tại.
   4. `is_inside(result, final_path(workspace_root))`; ra ngoài → `PolicyViolation(outside_root)`. Đường dẫn trỏ vào `.git/` → `PolicyViolation(protected_path)` `[ĐỀ XUẤT]`. Thư mục `.shiro/` có sẵn trong repo không có ý nghĩa gì với Shiro (ADR-025) và được đối xử như mọi thư mục khác.
   5. Dài hơn giới hạn đường dẫn khi Windows chưa bật long path → `PolicyViolation(path_too_long)`.
3. `Workspace(binding, *, platform, checkpoints, events)`, mọi thao tác async (IO nặng chạy qua `asyncio.to_thread`):
   - `resolve(path) -> Path` ném `PathPolicyError(violation)`.
   - Sau khi mở file, gọi `final_path_of_fd` và kiểm lại `is_inside`; lệch → đóng file, ném `PathPolicyError(outside_root)` (chống đổi symlink hoặc junction giữa lúc kiểm và lúc dùng).
   - Hardlink `[ĐỀ XUẤT · I-23]` ([ISSUES I-23](../ISSUES.md#i-23), phát hiện khi lập Step 043): một hardlink nằm trong workspace có thể dùng chung dữ liệu với một file ngoài workspace, và `resolve()` không phát hiện được vì đường dẫn của link nằm trong root. Vì vậy mọi thao tác ghi đè nội dung (`write_text` và các thao tác ghi sau này) lên một file **đã tồn tại** có số link > 1 (`link_count(fd)`, đọc `nNumberOfLinks` bằng `GetFileInformationByHandle`) bị từ chối với `PolicyViolation(hardlink)`. Áp dụng cả khi ghi bằng file tạm + `os.replace` (cách này không sửa file kia nhưng âm thầm làm đứt link), để hành vi rõ ràng. Đọc, `move` và `delete` (chỉ xoá link) không bị chặn.
4. `read_bytes(path, offset, length)` và `read_text(path, start_line, end_line) -> TextSlice{text, total_lines, encoding, bom, newline, truncated}`: nhận BOM UTF-8/UTF-16; không BOM thì UTF-8 strict, rồi code page ANSI (`decode_output` của Step 028) và ghi `encoding`; có byte NUL trong 8 KiB đầu → `WorkspaceError(binary_file)`. Văn bản trả về chỉ dùng `\n`; `newline` cho biết kiểu gốc (`lf`, `crlf`, `mixed`).
5. `write_text(path, text, *, create_dirs=False) -> WriteReport`:
   - File đã có: giữ BOM, encoding và kiểu xuống dòng chiếm đa số của file gốc (chuẩn hoá `text` về `\n` rồi đổi sang `\r\n` nếu gốc là CRLF; file trộn ghi theo kiểu chiếm đa số, kèm cảnh báo). Ký tự không mã hoá được bằng encoding gốc → `WorkspaceError(encoding_error)`, không ghi.
   - File mới: UTF-8 không BOM, giữ nguyên xuống dòng như `text` đưa vào `[ĐỀ XUẤT]`.
   - Ghi nguyên tử: file tạm cùng thư mục rồi `os.replace`. `PermissionError` do file đang bị khoá (antivirus, IDE) → thử lại 3 lần, cách 50/100/200 ms, rồi `WorkspaceError(file_locked)`. File chỉ đọc → `WorkspaceError(read_only)`.
6. `move(src, dst, overwrite=False)`, `delete(path, recursive=False)`: cả hai đầu đều qua `resolve`; xoá thư mục cần `recursive=True`; không bao giờ đi theo junction hay symlink khi xoá đệ quy (xoá chính link, không xoá đích).
7. `list_dir(path, depth, limit)` và `glob(pattern, limit)`: tự duyệt bằng `os.scandir`, không đi vào entry có `is_symlink()` hoặc `is_junction()` (Python 3.12+), bỏ qua `.git/`; `glob` hỗ trợ `*`, `?`, `[...]`, `**`, so khớp không phân biệt hoa thường, pattern không được chứa `..` hay đường dẫn tuyệt đối. Không dùng `Path.glob`, vì hành vi với symlink khác nhau giữa các version Python.
8. Hook checkpoint: thao tác ghi đầu tiên của job (`write_text`, `move`, `delete`) gọi `checkpoints.checkpoint(job, reason="first_write")` trước khi đổi file, dưới một `asyncio.Lock` theo job. Checkpoint đang bật mà thất bại → thao tác ghi bị từ chối với `WorkspaceError(checkpoint_failed)` `[ĐỀ XUẤT]`; checkpoint tắt (không phải repo git) → ghi bình thường. Ghi vào file bị git ignore → cảnh báo một lần theo file rằng file đó không được checkpoint bảo vệ.
9. `python/execution/checkpoint.py`, khởi động (`availability()`): `git --version` qua `run_argv` (Step 028), parse `git version 2.17.1.windows.2` → `(2, 17, 1)`; nhỏ hơn `MIN_GIT_VERSION` → tắt, lý do `git_too_old`; không có git → `git_not_found`; `git rev-parse --show-toplevel` thất bại → `not_a_git_repo`. Tắt thì phát cảnh báo và Runtime chỉ cho chạy cấp 0, tuần tự. `MIN_GIT_VERSION` là version thấp nhất mà toàn bộ test integration của Step này pass; đề xuất `2.17.1` nếu pass trên máy dev `[ĐỀ XUẤT]`, kèm khuyến nghị nâng Git for Windows.
10. `checkpoint(job, *, reason)`: mọi lệnh git chạy qua `run_argv` với `-c core.autocrlf=false -c core.safecrlf=false -c core.longpaths=true` và env riêng `GIT_INDEX_FILE=~/.shiro/sessions/<session>/tmp/checkpoint-<job>.index` (thư mục session ở phía agent, ADR-025; không có file tạm nào trong repo), `GIT_AUTHOR_NAME/EMAIL`, `GIT_COMMITTER_NAME/EMAIL` = `Shiro`/`shiro@localhost` (commit được cả khi người dùng chưa cấu hình tên):
    - Khởi tạo index tạm bằng bản sao index của người dùng (`git rev-parse --git-path index`) để giữ stat cache; có `index.lock` → thử lại 3 lần rồi `CheckpointError(index_locked)`.
    - `git add -A -- <đường dẫn workspace tương đối với toplevel>`.
    - Nếu `.gitattributes` có thuộc tính đổi nội dung (`text`, `eol`, `filter`, `ident`, `working-tree-encoding`; kiểm bằng `git check-attr`), `git add` lưu nội dung đã chuẩn hoá chứ không phải byte trên đĩa; khi đó dựng index tạm bằng `git ls-files -co --exclude-standard -z` + `git hash-object -w --no-filters --stdin-paths` + `git update-index -z --index-info`.
    - `git write-tree` → tree; `git commit-tree <tree> [-p HEAD nếu có]` với message `shiro checkpoint <session>/<job>/<n>: <reason>`; `git update-ref refs/shiro/checkpoints/<session>/<job>/<n> <commit>`. `n` tăng dần theo job, tính từ ref đã có. Session id và job id kiểm bằng `git check-ref-format`.
    - Xoá index tạm; phát event chứa ref, commit, số file; trả `CheckpointRef`.
11. `restore(ref) -> RestoreReport`: tạo checkpoint hiện trạng (`reason="pre_restore"`); `git diff-tree -r -z --no-renames --name-status <tree của ref> <tree hiện trạng>`; file trạng thái `A` (mới) → xoá; `M`, `D` → ghi lại byte thô lấy bằng `git cat-file --batch` (không chạy smudge filter); entry symlink (mode 120000) hoặc submodule (160000) → bỏ qua và liệt kê trong báo cáo. Mọi đường dẫn đi qua `resolve`; không bao giờ đụng `.git/`. Xoá thư mục rỗng do file mới để lại.
12. `diff(job) -> list[ChangedFile{path, status}]`: dựng tree hiện trạng (index tạm + `write-tree`, không commit, không ref) và so với checkpoint đầu của job bằng `git diff-tree -r -z --no-renames --name-status`. Job chưa có checkpoint → danh sách rỗng. Checkpoint tắt → `CheckpointUnavailable`. Scope gate ([Step 035](STEP_035_evaluation_engine_v0.md)) dùng hàm này.
13. `list(job=None)` qua `git for-each-ref refs/shiro/checkpoints/<session>/`; `prune(*, older_than_days, keep_sessions)`: xoá (`git update-ref --stdin`, một lô) ref của session có checkpoint mới nhất cũ hơn hạn và không nằm trong `keep_sessions` (session còn resume được, do Runtime cung cấp). Hạn giữ do Runtime truyền từ `execution.checkpoint.retention_days` (Step 018).
14. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True, slots=True)
class PolicyViolation:
    code: str     # outside_root | unc_path | device_namespace | device_name | ads | drive_relative
                  # | root_relative | trailing_dot_space | invalid_char | protected_path | hardlink | path_too_long
    path: str     # đường dẫn caller đưa (đã redact)
    detail: str

def resolve_path(binding: WorkspaceBinding, path: str) -> Path | PolicyViolation: ...

class Workspace:
    async def read_bytes(self, path: str, offset: int = 0, length: int | None = None) -> bytes: ...
    async def read_text(self, path: str, start_line: int = 1, end_line: int | None = None) -> TextSlice: ...
    async def write_text(self, path: str, text: str, *, create_dirs: bool = False) -> WriteReport: ...
    async def move(self, src: str, dst: str, *, overwrite: bool = False) -> None: ...
    async def delete(self, path: str, *, recursive: bool = False) -> None: ...
    async def list_dir(self, path: str = ".", *, depth: int = 1, limit: int = 1000) -> list[DirEntry]: ...
    async def glob(self, pattern: str, *, limit: int = 1000) -> list[str]: ...

class CheckpointManager:
    async def availability(self) -> CheckpointAvailability: ...    # enabled, reason, git_version
    async def checkpoint(self, job: str, *, reason: str) -> CheckpointRef: ...
    async def restore(self, ref: CheckpointRef) -> RestoreReport: ...
    async def diff(self, job: str) -> list[ChangedFile]: ...
    async def list(self, job: str | None = None) -> list[CheckpointRef]: ...
    async def prune(self, *, older_than_days: int, keep_sessions: Collection[str]) -> int: ...
```

**Hành vi:**
- Checkpoint và restore không đổi `HEAD`, nhánh hiện tại, file `.git/index` của người dùng (nội dung và thời điểm sửa), output `git status --porcelain` trước khi restore, hay `git log` của bất kỳ nhánh nào.
- Restore đúng từng byte với file văn bản (CRLF, LF, BOM) và nhị phân, kể cả khi repo có `core.autocrlf=true` hoặc `.gitattributes` `* text=auto`.
- File bị git ignore không nằm trong checkpoint và không bị restore đụng tới.

**Xử lý lỗi:**
- `PathPolicyError`, `WorkspaceError(code)` với `code` ∈ {`binary_file`, `encoding_error`, `file_locked`, `read_only`, `not_found`, `checkpoint_failed`}; `CheckpointError(code)` với `code` ∈ {`index_locked`, `git_failed`}, kèm stderr của git đã che; `CheckpointUnavailable(reason)`.
- Lỗi giữa chừng của `checkpoint` không để lại ref dở; index tạm luôn bị xoá (khối `finally`).

**Bảo mật:**
- Không thao tác nào ghi ra ngoài `workspace_root` ([testing/strategy](../../testing/strategy.md) §6); kiểm trước khi mở và kiểm lại sau khi mở.
- Ref `refs/shiro/*` không được `git push` mặc định đẩy lên remote (chỉ nhánh); ghi chú trong docstring rằng `git push --mirror` sẽ đẩy chúng.

**Giới hạn và hiệu năng:**
- `resolve_path` dưới 1 ms cho đường dẫn đã có trong cache của OS. `checkpoint` trên repo 10 000 file, 50 file đổi: dưới 3 giây trên máy dev (nhờ bản sao index), ghi số đo vào docstring.
- File lớn hơn 100 MiB bị loại khỏi checkpoint và được liệt kê trong cảnh báo `[ĐỀ XUẤT]`.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 016 – Contracts as code và quy tắc phân lớp package](STEP_016_contracts_as_code.md): Protocol `EventSink`, id session/job, quy tắc phân lớp (execution L2, platform L1).
- [Step 019 – Session store: event log, artifact store và replay (P2-02)](STEP_019_session_store.md): thư mục session `~/.shiro/sessions/<id>/` (chứa index tạm), event store cho event checkpoint.
- [Step 028 – Process runner trên Windows (P2-09 phần 1)](STEP_028_process_runner_windows.md): `run_argv` cho lệnh git, `decode_output`, `Platform` để bổ sung thao tác đường dẫn; qua Step 028 có bảng đặc thù đường dẫn của Step 007.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** checkpoint theo execution-engine §4.3 (`[ĐỀ XUẤT · OQ-22]`; commit/push chốt ở Step 063); cách hiểu I-11; `MIN_GIT_VERSION` (I-07); loại event cho checkpoint trong contracts v1 (nếu chưa có, đề xuất bổ sung contracts trước khi code).

**Công cụ / môi trường:** git (máy dev 2.17.1, CI bản mới); tạo junction không cần quyền admin; tạo symlink cần Developer Mode hoặc admin (test bỏ qua kèm lý do nếu không có); tên 8.3 có thể bị tắt trên volume (test kiểm và bỏ qua kèm lý do).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/platforms/windows/paths.py`, `python/platforms/base.py` (bổ sung) | Thao tác đường dẫn Win32 |
| Module | `python/execution/workspace.py` | `resolve_path`, `Workspace`, `PolicyViolation`, lỗi |
| Module | `python/execution/checkpoint.py` | `CheckpointManager`, kiểm git, restore, diff, prune |
| Test | `python/tests/unit/execution/test_paths.py` | Bảng tình huống đường dẫn (dữ liệu Step 007) |
| Test | `python/tests/integration/execution/test_workspace.py`, `test_checkpoint.py` | Junction, symlink, 8.3, EOL/BOM, repo git tạm |

## 7. Acceptance Criteria

- [ ] AC1. Bảng ít nhất 40 trường hợp `resolve_path` cho đúng `Path` hoặc mã vi phạm, gồm: `..\..\x`; `C:\Windows\x`; `\\server\share\x`; `\\?\C:\x`; `\\.\PhysicalDrive0`; `//?/C:/x`; `C:x`; `\x`; `CON`; `nul.txt`; `COM1.log`; `LPT9`; `aux.c`; `CONIN$`; `a.txt:s`; `a.txt::$DATA`; `dir.\x`; tên có khoảng trắng cuối; `a/b\..\..\..\x`; root viết khác hoa thường (vẫn ở trong); tên 8.3 của thư mục ngoài root (`outside_root`); tên 8.3 của thư mục trong root (trả tên dài); `.git\config` (`protected_path`); `.shiro\config.toml` có sẵn trong repo (đường dẫn bình thường, được phép như mọi file khác).
- [ ] AC2. Junction trong root trỏ ra ngoài: đọc và ghi qua nó → `outside_root`; junction trỏ vào trong root → được phép. Cùng hai trường hợp với symlink (skip kèm lý do nếu không tạo được symlink).
- [ ] AC3. Thay một thư mục bằng junction trỏ ra ngoài giữa bước kiểm và bước mở (hook test) → thao tác bị từ chối, không có byte nào được ghi ra ngoài root.
- [ ] AC4. Hardlink (I-23): tạo `<root>/link.txt` là hardlink tới `<ngoài root>/target.txt` bằng `os.link` → `write_text("link.txt", ...)` ném `PathPolicyError` với `PolicyViolation(hardlink)`; sha256 của `target.txt` không đổi và `link.txt` vẫn có số link 2; `read_text("link.txt")` vẫn đọc được; ghi vào một file thường trong root (số link 1) và tạo file mới vẫn thành công.
- [ ] AC5. `write_text` sửa một dòng của file CRLF → file chỉ có `\r\n`; của file LF → chỉ có `\n`; file UTF-8 BOM giữ BOM; file cp1258 giữ cp1258; các byte không liên quan tới dòng sửa giống hệt bản gốc.
- [ ] AC6. Lần ghi đầu của job tạo đúng một ref `refs/shiro/checkpoints/<s>/<j>/1` trước khi file đổi (tree của ref có nội dung cũ); hai lần ghi sau không tạo ref mới.
- [ ] AC7. Trước và sau `checkpoint`: `git rev-parse HEAD`, `git symbolic-ref HEAD`, sha256 và thời điểm sửa của `.git/index`, output `git status --porcelain=v1 -z`, danh sách ref dưới `refs/heads/` đều không đổi.
- [ ] AC8. Từ trạng thái có file sửa, file xoá, file mới (gồm CRLF, BOM, nhị phân), `restore` làm mọi file giống từng byte bản checkpoint, file mới bị xoá, và có ref `pre_restore`; đạt cả khi repo có `core.autocrlf=true` và `.gitattributes` `* text=auto`.
- [ ] AC9. Sau `checkpoint` và `restore`: một file bị git ignore không đổi; cây làm việc không có file mới nào ngoài thay đổi do restore (liệt kê trước và sau); trong `.git/` chỉ có thêm ref dưới `refs/shiro/checkpoints/` và object; index tạm nằm trong `~/.shiro/sessions/<session>/tmp/` và đã bị xoá khi xong.
- [ ] AC10. `diff(job)` trả đúng tập `{A, M, D}` mong đợi so với checkpoint đầu.
- [ ] AC11. Thư mục không phải git: `availability()` → tắt, lý do `not_a_git_repo`, có một event cảnh báo; `write_text` vẫn thành công; `diff` → `CheckpointUnavailable`. Version giả `2.16.0` → tắt, lý do `git_too_old`.
- [ ] AC12. `prune` xoá ref của session cũ hơn hạn và không nằm trong `keep_sessions`; ref của session trong `keep_sessions` còn nguyên.
- [ ] AC13. Toàn bộ test integration pass với git 2.17.1 trên máy dev (nếu `MIN_GIT_VERSION` ≤ 2.17.1) và với git của runner CI.
- [ ] AC14. `python -m pytest python/tests/unit/execution python/tests/integration/execution -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (`python/execution` không import `shiro.runtime`; lời gọi Win32 chỉ nằm trong `python/platforms/windows/`).

## 8. Testing

- **Unit:** bảng đường dẫn (AC1), fuzz có seed bằng `random` (chuỗi ngẫu nhiên ghép `..`, dấu phân cách, tên thiết bị, `:`) với bất biến "kết quả hoặc là vi phạm, hoặc nằm trong root"; phát hiện EOL/BOM/encoding; parse version git; dựng argv của các lệnh git.
- **Integration (Windows):** repo git tạm trong `tmp_path` (`git init`, commit đầu); junction tạo bằng `_winapi.CreateJunction` hoặc `New-Item -ItemType Junction` của PowerShell; hardlink tạo bằng `os.link` (không cần quyền admin, cùng volume); symlink và tên 8.3 skip kèm lý do khi không có; AC2–AC13. Không thêm `hypothesis` (nếu muốn dùng phải ghi lý do theo ADR-019, [testing/strategy](../../testing/strategy.md) §8).
- **Lệnh:** `python -m pytest python/tests/unit/execution python/tests/integration/execution -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** trên một repo thật, sửa file qua `Workspace`, chạy `git log --branches --oneline` và `git status` để xác nhận không có commit mới trên nhánh nào và staging không đổi; chạy `git for-each-ref refs/shiro/` để thấy ref checkpoint.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2 |
