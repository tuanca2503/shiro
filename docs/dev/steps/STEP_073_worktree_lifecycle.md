# Step 073 – Worktree cho job ghi (P6a)

> **Giai đoạn:** E — Nâng cao · **Khối:** P6 — Multi-Agent & Advanced Capabilities · **Phân loại:** Advanced · **Ánh xạ:** Phase 6a; ADR-013; [execution-engine](../../architecture/execution-engine.md) §4.2; ADR-036
> **Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Mỗi job con có hiệu ứng ghi chạy trong một git worktree riêng, trên nhánh `shiro/<session>/<job>` tách từ nhánh tích hợp của session; `workspace_root` của job trỏ vào worktree đó. Worktree được tạo trước lượt đầu tiên, gắn lại khi resume, xoá khi thay đổi đã được merge và giữ lại khi merge lỗi. Đây là lớp bảo vệ thứ nhất của ADR-013 (chống xung đột văn bản). Step 074 dựa vào đó để chạy song song; Step 075 merge từ các nhánh này.

## 2. Description

ADR-013 cần hai lớp: worktree riêng cho mỗi job ghi (xung đột văn bản), và tập file sở hữu cùng integration gate (xung đột ngữ nghĩa, Step 074–075). Thao tác worktree thuộc Execution Engine, không phải tool cho model ([tool-system](../../architecture/tool-system.md) §4.6): Runtime ra lệnh, model không gọi trực tiếp.

Bố cục `[ĐỀ XUẤT]`:

```
<repo>/                                # cây làm việc chính, nhánh của người dùng — Shiro không ghi gì vào đây
<repo>/.git/worktrees/<job>/           # metadata worktree do git quản lý (ngoại lệ của ADR-025)
~/.shiro/worktrees/<session>/<job>/    # git worktree trên nhánh shiro/<session>/<job>
nhánh shiro/<session>/integration      # nhánh tích hợp, tạo từ HEAD của người dùng lúc cần lần đầu
```

- Worktree nằm **ngoài** cây làm việc chính ([lifecycle](../../design/lifecycle-and-data-flow.md) §6), dưới thư mục state phía agent `~/.shiro/worktrees/<session>/<job>` `[ĐỀ XUẤT]`, vì state chỉ nằm ở `~/.shiro/` (ADR-025). Gốc `worktrees_root` (mặc định `~/.shiro/worktrees`) cấu hình được và nên ngắn để giảm nguy cơ vượt MAX_PATH.
- Metadata của worktree do git giữ trong `.git` của repo đích. Đây là ngoại lệ ADR-025 cho phép (cùng với ref checkpoint): không nằm trong cây làm việc, không bị commit, mặc định không bị push.
- Worktree là workspace của agent, nên `worktrees_root` không được trùng hoặc chứa thư mục lưu token của HTTP API (token không bao giờ nằm trong workspace — ADR-024, [ISSUES I-21](../ISSUES.md#i-21)).
- Job chỉ đọc (`scope.write` rỗng) không có worktree, dùng chung workspace của job cha.
- Nhánh tích hợp là nhánh mới của Shiro; nhánh của người dùng chỉ được đọc để lấy commit gốc.

Lưu ý Windows: đường dẫn dài (MAX_PATH 260 ký tự khi chưa bật long path); file bị khoá bởi process khác (antivirus, indexer, process nền chưa thoát) làm xoá thư mục thất bại. Máy dev đang dùng git 2.17.1 ([ISSUES I-07](../ISSUES.md#i-07)); version git tối thiểu do Step 029 đặt. Liên quan [ISSUES I-11](../ISSUES.md#i-11): nếu Step 063 chọn cho chế độ `auto` chạy trong worktree riêng thì dùng lại cùng `WorktreeManager`.

**Trong phạm vi:**
- `WorktreeManager`: nhánh tích hợp; tạo, gán, xoá, giữ, liệt kê worktree; gắn lại khi resume; dọn theo hạn giữ.
- Commit thay đổi của job lên nhánh job khi job hoàn tất `[ĐỀ XUẤT]`, để Step 075 có commit để merge.
- Tích hợp với `spawn_child` (Step 072); repo không phải git; đường dẫn dài; file bị khoá.

**Ngoài phạm vi:**
- Merge vào nhánh tích hợp, conflict, integration gate: [Step 075](STEP_075_merge_integration_gate.md). Trước Step 075, thay đổi của job con nằm trên nhánh job và được báo qua `JobResult.changes.branch`.
- Chạy song song, kiểm tập file sở hữu: [Step 074](STEP_074_parallel_scheduler.md).
- Push nhánh lên remote: không làm (OQ-22, Step 063).

## 3. Tasks

1. Đọc ADR version git tối thiểu và API workspace/checkpoint của Step 029. Liệt kê các lệnh git dùng ở Step này (`worktree add -b`, `worktree list --porcelain`, `worktree remove`, `worktree prune`, `branch`, `rev-parse`, `add`, `commit`) và kiểm chúng có trong version tối thiểu. Nếu cần lệnh mới hơn, nâng version tối thiểu ở nơi Step 029 khai báo, ghi lý do.
2. Trong `python/execution/worktree.py`, hiện thực `WorktreeManager` theo interface ở mục 4. Mọi lệnh git chạy qua runner của Step 028 (timeout, env đã lọc, encoding), không gọi `subprocess` trực tiếp.
3. `ensure_integration_branch(session)`: nếu chưa có, tạo `shiro/<session>/integration` trỏ vào commit `HEAD` hiện tại bằng `git branch` — không checkout, không đổi `HEAD`, không đụng index của người dùng. Ghi commit gốc vào event.
4. `create(session, job)` cho job ghi:
   - Resolve `worktrees_root` và kiểm nó nằm ngoài cây làm việc chính (Step 029); đường dẫn là `<worktrees_root>/<session>/<job>`.
   - Kiểm độ dài: đường dẫn worktree cộng đường dẫn tương đối dài nhất trong cây của commit gốc vượt giới hạn cấu hình (mặc định theo MAX_PATH) → `WorktreePathTooLong` trước khi tạo bất cứ thứ gì. Lệnh git của Step này chạy với `-c core.longpaths=true`.
   - `git worktree add -b shiro/<session>/<job> <path> shiro/<session>/integration`. Nhánh job đã tồn tại (resume) → dùng lại nhánh, không tạo mới.
   - Trả `Worktree{session, job, path, branch, base_commit}`. Runtime gán `workspace_root = path` cho job (Step 029) trước lượt đầu tiên.
5. Tích hợp `spawn_child` (Step 072): job con có `scope.write` khác rỗng → gọi `create` trước khi job chuyển `ready`. Tạo worktree lỗi → job con không được tạo, `delegate` trả lỗi có cấu trúc. Job chỉ đọc giữ `workspace_root` của cha.
6. Artifact của session được đọc theo ref qua ArtifactStore (Step 019), không qua đường dẫn workspace. Nhờ vậy job trong worktree vẫn đọc được `context_refs` dù thư mục session `~/.shiro/sessions/<id>/` nằm ngoài `workspace_root` của nó.
   - Worktree chỉ chứa file đã commit; file chưa track hoặc bị ignore của cây làm việc chính (ví dụ `.env`) không có trong worktree. Không tự sao chép file nào khớp danh sách mẫu file bí mật (ADR-023, [security](../../architecture/security.md) §4.5). Nếu gate của job cần file cấu hình chưa commit, người dùng khai báo danh sách sao chép tường minh trong thiết lập theo dự án ở `~/.shiro/` `[ĐỀ XUẤT]` (không đọc từ repo — ADR-025); file khớp mẫu bí mật vẫn bị loại trừ trừ khi người dùng mở ngoại lệ theo cơ chế của security §4.5.
7. `finalize(wt, message)` `[ĐỀ XUẤT]`: khi job ghi đã qua gate của chính nó (gồm gate `scope`), commit mọi thay đổi trong worktree lên nhánh job; thông điệp commit chứa id job và tóm tắt. Không có thay đổi → không commit, `changes.files = []`. Hành vi với git hook của repo theo chính sách commit của Step 063 (OQ-22).
8. `remove(wt)`: chỉ gọi khi thay đổi của job đã được merge (Step 075), hoặc job hoàn tất mà không có commit cần giữ. Trình tự: kiểm đường dẫn nằm dưới `<worktrees_root>/<session>/` → `git worktree remove` → nếu lỗi vì file bị khoá thì thử lại theo backoff (số lần, khoảng chờ cấu hình; dùng `Clock` được inject) → vẫn lỗi thì trả `cleanup_pending`, không ném lỗi lên job. Nhánh job chỉ xoá bằng `git branch -d` (git tự từ chối nếu chưa merge).
9. `keep(wt, reason)`: job `failed`, `cancelled`, `escalated` hoặc merge lỗi → giữ worktree và nhánh để điều tra ([execution-engine](../../architecture/execution-engine.md) §8, [multi-agent](../../architecture/multi-agent.md) §8); ghi lý do và đường dẫn vào event.
10. `reattach(session, recorded)` cho resume ([lifecycle](../../design/lifecycle-and-data-flow.md) §7 bước 4), gọi trong luồng `resume(session_id)` của Step 039 sau khi cây job đã được dựng lại và trước khi job nào chuyển `ready`; với mỗi worktree đã ghi của job chưa ở trạng thái cuối:
    - Thư mục còn và có trong `git worktree list --porcelain` với đúng nhánh → gắn lại `workspace_root`.
    - Thư mục mất nhưng nhánh còn → `git worktree prune`, tạo lại worktree từ nhánh (giữ nguyên commit), ghi cảnh báo.
    - Nhánh mất → không tạo lại từ nhánh tích hợp (sẽ mất việc đã làm); job chuyển `blocked: needs_human` với lý do `worktree_lost`.
11. `cleanup_session(session, older_than)`: dọn worktree `cleanup_pending` và worktree đã giữ quá hạn (cấu hình). Không dọn của session còn resume được (cùng quy tắc với ref checkpoint, execution-engine §8).
12. Repo không phải git: tắt worktree; `delegate` job ghi trả lỗi nêu lý do (chỉ chạy được cấp 0, tuần tự — execution-engine §8); job con chỉ đọc vẫn chạy.
13. Event cho tạo, giữ, xoá, gắn lại worktree. Nếu contracts v1 chưa có loại event hoặc trường phù hợp, đề xuất bổ sung contracts (tăng `schema`) trước khi code; không tự thêm loại event.
14. Nếu bố cục khác tài liệu, cập nhật [lifecycle](../../design/lifecycle-and-data-flow.md) §6 và execution-engine §4.2 trong cùng thay đổi.
15. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class Worktree:
    session: str
    job: str
    path: Path
    branch: str          # "shiro/<session>/<job>"
    base_commit: str

class WorktreeManager:
    def ensure_integration_branch(self, session: str) -> str: ...        # tên nhánh
    def create(self, session: str, job: str) -> Worktree: ...            # idempotent theo job
    def finalize(self, wt: Worktree, message: str) -> str | None: ...    # sha, hoặc None khi không đổi
    def remove(self, wt: Worktree) -> RemoveReport: ...                  # removed | cleanup_pending
    def keep(self, wt: Worktree, reason: str) -> None: ...
    def reattach(self, session: str, recorded: Iterable[Worktree]) -> list[ReattachResult]: ...
    def list(self, session: str) -> list[Worktree]: ...
    def cleanup_session(self, session: str, older_than: timedelta) -> CleanupReport: ...
```

**Hành vi:**
- Không bao giờ: checkout trong cây làm việc chính, đổi `HEAD` của người dùng, ghi vào index của người dùng, sửa hoặc xoá nhánh không có tiền tố `shiro/<session>/`.
- Một job ghi có đúng một worktree; gọi `create` lần hai cho cùng job trả lại worktree đã có.
- Tên nhánh và đường dẫn chỉ sinh từ id session/job đã kiểm bằng regex, không lấy từ tham số của model.

**Xử lý lỗi:**
- `WorktreePathTooLong`, `NotAGitRepository`, `GitVersionTooOld`, `WorktreeError` (kèm stderr rút gọn). Tạo lỗi → không để lại thư mục hay nhánh dở (dọn ngay; kiểm bằng `git worktree list` và `git branch --list`).
- Xoá thất bại do khoá file → `cleanup_pending`, trạng thái job không đổi.

**Bảo mật:**
- Trước khi xoá thư mục nào: resolve và kiểm nằm dưới `<worktrees_root>/<session>/`; không dùng lệnh xoá đệ quy của shell.
- Lệnh git chạy với env đã lọc (Step 017), không nhận API key của Shiro.
- Không sao chép file khớp mẫu bí mật vào worktree (ADR-023).

**Giới hạn và hiệu năng:**
- Số worktree đồng thời của một session có giới hạn (cấu hình; mặc định bằng giới hạn job song song của Step 074).
- Đo thời gian tạo worktree trên repo fixture và ghi vào docstring để Step 074 ước lượng chi phí chạy song song.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 029 – Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2)](STEP_029_workspace_path_checkpoint.md): `workspace_root`, phân giải đường dẫn, version git tối thiểu, quy tắc giữ ref theo session.
- [Step 039 – Resume và phục hồi sau crash (P2-02 phần)](STEP_039_resume_recovery.md): luồng `resume(session_id)` dựng lại cây job từ event log; Step này thêm bước gắn lại worktree cho job chưa kết thúc.
- [Step 072 – delegate, await_jobs và job con (P6a)](STEP_072_delegate_subjobs.md): `spawn_child` là nơi gán worktree cho job con ghi; cây job cho biết session và job.

**Cổng giai đoạn:** [Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](STEP_071_phase5_exit_m5.md).

**Quyết định cần có:** state chỉ ở `~/.shiro/` (ADR-025); tên theo ADR-029 (`~/.shiro/`, nhánh `shiro/<session>/<job>`, ref `refs/shiro/…`); version git tối thiểu (Step 029, [ISSUES I-07](../ISSUES.md#i-07)); chính sách commit (OQ-22, Step 063) cho `finalize`.

**Công cụ / môi trường:** Windows; git trên PATH, đạt version tối thiểu; repo fixture tạo tạm trong test; không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/execution/worktree.py` | `WorktreeManager`, `Worktree`, các lỗi |
| Module | `python/runtime/handle.py`, `python/runtime/resume.py` | Gán worktree trong `spawn_child`; gắn lại khi resume |
| Test | `python/tests/integration/execution/test_worktree.py` | Vòng đời đầy đủ trên repo git thật |
| Test | `python/tests/unit/execution/test_worktree_paths.py` | Đường dẫn, tên nhánh, độ dài (không cần git) |
| Tài liệu | `docs/design/lifecycle-and-data-flow.md`, `docs/architecture/execution-engine.md` | Vị trí `worktrees_root`, chỉ khi khác tài liệu |

## 7. Acceptance Criteria

- [ ] AC1. `create` cho job ghi: `git worktree list --porcelain` có đường dẫn mới nằm dưới `worktrees_root` (mặc định `~/.shiro/worktrees/<session>/<job>`); nhánh `shiro/<s>/<j>` trỏ vào đỉnh nhánh tích hợp; đường dẫn không nằm trong cây làm việc chính (so sánh sau resolve).
- [ ] AC2. Job con ghi file qua workspace API: file xuất hiện trong worktree; `git status --porcelain` của cây làm việc chính rỗng cả trước và sau.
- [ ] AC3. Job con chỉ đọc không tạo worktree (số worktree không đổi) và có `workspace_root` của cha. Job con trong worktree đọc được artifact nêu trong `context_refs`. Repo fixture có `.env` bị ignore: worktree mới không có `.env`, kể cả khi danh sách sao chép của dự án liệt kê nó (file khớp mẫu bí mật).
- [ ] AC4. `finalize` tạo đúng một commit trên nhánh job, thông điệp chứa id job; worktree không có thay đổi → không có commit.
- [ ] AC5. Sau khi thay đổi được đánh dấu đã merge, `remove` xoá thư mục và mục trong `git worktree list`; nhánh đã merge bị xoá, nhánh chưa merge vẫn còn.
- [ ] AC6. Job `failed`/`cancelled` và trường hợp merge lỗi: worktree và nhánh còn nguyên; event có đường dẫn và lý do.
- [ ] AC7. Resume: (a) worktree còn → gắn lại cùng đường dẫn; (b) thư mục bị xoá tay, nhánh còn → tạo lại, `HEAD` của worktree bằng commit mà nhánh đang trỏ tới; (c) nhánh bị xoá → job `blocked` với lý do `worktree_lost`.
- [ ] AC8. Test giữ một file mở (handle Windows) trong worktree khi `remove`: không ném lỗi, kết quả `cleanup_pending`; đóng handle rồi gọi `cleanup_session` → thư mục được xoá.
- [ ] AC9. Fixture có đường dẫn tương đối dài làm tổng vượt giới hạn → `WorktreePathTooLong`; không có thư mục hay nhánh nào được tạo.
- [ ] AC10. Repo không phải git: `delegate` job ghi trả lỗi có cấu trúc nêu lý do; job chỉ đọc vẫn chạy.
- [ ] AC11. Sau toàn bộ kịch bản: kết quả `git for-each-ref refs/heads` (bỏ `refs/heads/shiro/`) và `HEAD` của repo giống hệt trước khi chạy; cây làm việc chính không có file hay thư mục mới (không có `.shiro/`); thay đổi duy nhất trong repo nằm trong `.git` (ADR-025).
- [ ] AC12. `python -m pytest python/tests/unit/execution python/tests/integration/execution -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** sinh đường dẫn và tên nhánh; regex id; tính độ dài; quyết định `remove`/`keep` theo trạng thái job.
- **Integration:** repo git tạm (`git init` trong `tmp_path`); vòng đời create → ghi → finalize → remove/keep; ba nhánh của resume; khoá file bằng handle đang mở; repo không phải git. Ghi version git của máy vào output test.
- **Lệnh:** `python -m pytest python/tests/unit/execution python/tests/integration/execution -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** sau một kịch bản có 2 job ghi, so `git worktree list` và `git branch --list "shiro/*"` với event log.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P6 |
