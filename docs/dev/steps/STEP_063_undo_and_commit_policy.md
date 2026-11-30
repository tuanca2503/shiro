# Step 063 – Hoàn tác qua checkpoint và chính sách commit/push (OQ-22)

> **Giai đoạn:** E — Nâng cao · **Khối:** P4 — Coding Workflow · **Phân loại:** Important · **Ánh xạ:** OQ-22; [execution-engine](../../architecture/execution-engine.md) §4.3; [roadmap](../../planning/roadmap.md) Phase 4 (hoàn tác); [ISSUES I-11](../ISSUES.md#i-11); ADR-036
> **Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Người dùng liệt kê và khôi phục checkpoint qua HTTP API; khôi phục trả workspace về đúng snapshot của Step 029 và luôn làm lại được. OQ-22 (agent có được tự commit/push không) được chốt bằng ADR, cùng cách hiểu câu "Ở chế độ tự động, không bao giờ sửa trực tiếp nhánh chính của người dùng" cho job cấp 0 chạy trong cây làm việc chính. Tool `git.commit` (effects `write`) chạy đúng chính sách đó; push luôn là `ask` hoặc `deny`, không bao giờ `allow`.

## 2. Description

[execution-engine.md](../../architecture/execution-engine.md) §4.3: checkpoint là commit snapshot dưới ref riêng `refs/shiro/checkpoints/<session>/<job>/<n>`, không di chuyển `HEAD`, không tạo commit trên nhánh của người dùng, không đụng staging area. Step 029 đã có `checkpoint` và `restore`; Step này đưa hoàn tác ra HTTP API và quyết định commit/push.

OQ-22 khuyến nghị: chỉ commit trên nhánh riêng của job; không push khi chưa có phê duyệt. [ISSUES I-11](../ISSUES.md#i-11) chỉ ra chỗ chưa rõ: job cấp 0 chạy trong cây làm việc chính, nên ở chế độ `auto` vẫn sửa file trên nhánh hiện tại. Hai cách hiểu: (a) "không commit, không push lên nhánh của người dùng", thay đổi để ở dạng chưa commit cho người dùng xem lại; (b) chế độ `auto` luôn chạy trong worktree riêng, nên phải đưa phần worktree lên trước Phase 6.

Push không có tool riêng (tool-system §4.6); agent chỉ push được qua `shell.run`, nên chính sách push nằm ở mẫu lệnh của Permission Gate (Step 030). Endpoint mới được bảo vệ như mọi endpoint khác theo ADR-024 (đóng OQ-25): bind `127.0.0.1`, bắt buộc token, bắt buộc kiểm tra `Origin`/`Host`.

**Trong phạm vi:** ADR đóng OQ-22 và I-11; bảng chính sách commit/push; endpoint liệt kê và khôi phục checkpoint; tool `git.commit`; mẫu lệnh push trong Gate; cập nhật http-api.md.

**Ngoài phạm vi:**
- Worktree và nhánh `shiro/<session>/<job>`: [Step 073](STEP_073_worktree_lifecycle.md). Nếu ADR chọn (b), phần worktree cho `auto` cần Step chèn sau Step 029.
- Merge vào nhánh tích hợp: [Step 075](STEP_075_merge_integration_gate.md).
- Dọn ref checkpoint theo hạn giữ lại: Step 029.

## 3. Tasks

**Quyết định:**

1. Soạn đề xuất ngắn cho chủ dự án: OQ-22 (khuyến nghị ở trên) và hai cách hiểu (a)/(b) của I-11, nêu hệ quả của từng phương án: với (a), `git.commit` ở cấp 0 trong cây làm việc chính bị từ chối ở `auto`; với (b), cần Step chèn (đánh số theo quy tắc hậu tố chữ của README §6) và Step này chờ Step đó.
2. Chủ dự án chọn. Viết ADR mới (số kế tiếp trong decisions.md) đóng OQ-22, ghi cách hiểu đã chọn và bảng chính sách cuối cùng; cập nhật open-questions.md, execution-engine.md §4.3, security.md và trạng thái I-11 trong ISSUES.md. Nếu chọn (b): đổi Step này sang `BLOCKED`, ghi lý do và điều kiện gỡ.
3. Bảng chính sách khuyến nghị (phương án (a)); ADR là bản chốt, test bám theo bảng trong ADR:

| Tình huống | `git.commit` | push qua `shell.run` |
|---|---|---|
| Job có nhánh riêng `shiro/<session>/<job>` (worktree, Phase 6) | theo effects `write` của chế độ (`ask` → hỏi, `auto` → cho phép) | `ask` hoặc `deny` theo ADR; không bao giờ `allow` |
| Job cấp 0 trong cây làm việc chính, chế độ `auto` | `deny`, gợi ý "thay đổi được giữ chưa commit để người dùng xem lại" | `deny` |
| Job cấp 0 trong cây làm việc chính, chế độ `ask` | `ask`, lời hỏi ghi rõ commit sẽ vào nhánh hiện tại của người dùng | `ask` hoặc `deny` theo ADR |
| Chế độ `plan` | `deny` | `deny` |

**Endpoint checkpoint:**

4. Đọc quy ước endpoint trong `docs/design/http-api.md` (Step 003, 040). Thêm thao tác Runtime độc lập transport `list_checkpoints(session, job=None)` và `restore_checkpoint(session, checkpoint_id)`, rồi ánh xạ sang HTTP; đề xuất `GET /sessions/{session_id}/checkpoints?job=` và `POST /sessions/{session_id}/checkpoints/{checkpoint_id}/restore` `[ĐỀ XUẤT]`. Lớp HTTP không chứa logic nghiệp vụ (ADR-022).
5. `list_checkpoints` trả cho mỗi checkpoint: `checkpoint_id`, `job`, `n`, thời điểm, lý do tạo (`before_first_change`, `before_restore`), số file khác so với trạng thái hiện tại.
6. `restore_checkpoint`:
   - Từ chối với 409 khi session có job ở `running` hoặc `waiting_approval`.
   - Tạo checkpoint của trạng thái hiện tại trước khi khôi phục (lý do `before_restore`) để làm lại được.
   - Khôi phục file trong `workspace_root` theo snapshot bằng `restore` của Step 029; không di chuyển `HEAD`, không đổi index, không đổi ref nhánh nào.
   - Phát event checkpoint theo contracts v1; loại event cho khôi phục đã được đề xuất ở [ISSUES I-23](../ISSUES.md#i-23), dùng đúng kết quả Step 010 chốt.
7. `checkpoint_id` kiểm bằng regex; chỉ chấp nhận ref dưới `refs/shiro/checkpoints/<session>/` của đúng session trong URL. Ref khác (kể cả `refs/heads/*`) → 404, không tiết lộ ref có tồn tại hay không.
8. Bảo vệ như mọi endpoint của Step 040 (ADR-024): bind `127.0.0.1`; bắt buộc token; bắt buộc kiểm tra `Origin`/`Host`. Thiếu hoặc sai token → 401. Dùng lại cơ chế token đã có: token không nằm trong env của process con, không ghi vào workspace, đã đăng ký với Redactor nên không xuất hiện trong log hay event. Ghi vào http-api.md rủi ro còn lại theo [ISSUES I-21](../ISSUES.md#i-21): một process cùng user cố ý đọc token.

**`git.commit` và push:**

9. Trong `python/plugins/tool_group/git/`, hiện thực `git.commit(message, paths?)`, effects `[write]`, chạy qua runner (Step 028). Trước khi commit, tool tự kiểm lại chính sách (phòng thủ nhiều lớp, quyết định vẫn do Gate): nhánh hiện tại phải là nhánh riêng của job khi bảng yêu cầu; chỉ stage và commit file đã đổi nằm trong `scope.write` của job; message có giới hạn độ dài; author/committer lấy từ cấu hình.
10. Hook git của repo là code của repo, tức dữ liệu không tin cậy với agent. `git.commit` chạy với hook bị tắt (`-c core.hooksPath=<thư mục rỗng do Shiro tạo>`) `[ĐỀ XUẤT]`; nếu người dùng muốn kiểm như hook, khai báo thành gate. Phương án thay thế là coi commit có effects `exec`; hai phương án đã gom ở [ISSUES I-23](../ISSUES.md#i-23). Ghi lựa chọn cuối trong ADR.
11. Thêm luật vào Permission Gate (Step 030) để bảng chính sách được áp ở Gate: `git.commit` theo loại workspace của job (nhánh riêng hay cây làm việc chính) và chế độ tự chủ.
12. Thêm mẫu lệnh push vào `python/security/patterns.py`: mọi lời gọi `git ... push` qua `shell.run` (kể cả `git -C <dir> push`, `--force`, `--force-with-lease`, `--mirror`, `--delete`, refspec `:branch`) được coi là effects `network`; `--force`, `--mirror`, `--delete` thêm `destructive`. Quyết định là `ask` hoặc `deny` theo ADR ở mọi chế độ, và luật "duyệt cho cả phiên" không áp cho push `[ĐỀ XUẤT]`. Ghi giới hạn heuristic (alias git, script bọc) như security §10.
13. Cập nhật http-api.md (endpoint, mã lỗi, ví dụ) và tool-system.md §4.6 (`git.commit`).
14. Viết test theo mục 8, gồm e2e qua HTTP.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class CheckpointInfo:
    checkpoint_id: str          # ứng với refs/shiro/checkpoints/<session>/<job>/<n>
    job: str
    n: int
    created_at: str
    reason: Literal["before_first_change", "before_restore"]
    changed_files: int

class Runtime:  # bổ sung vào Runtime API (Step 038)
    def list_checkpoints(self, session_id: str, job: str | None = None) -> list[CheckpointInfo]: ...
    def restore_checkpoint(self, session_id: str, checkpoint_id: str) -> RestoreResult: ...
```

**Hành vi:**
- Khôi phục rồi khôi phục checkpoint `before_restore` vừa tạo đưa workspace về đúng trạng thái trước lần khôi phục đầu (làm lại được).
- Khôi phục chỉ tác động file trong `workspace_root`; không đổi `HEAD`, index, ref nhánh, stash.
- Checkpoint không bao giờ là commit trên nhánh của người dùng; chỉ tồn tại dưới `refs/shiro/checkpoints/`.

**Xử lý lỗi:**
- Checkpoint không tồn tại hoặc không thuộc session → 404. Session đang có job chạy → 409. Lỗi git khi khôi phục → 500 kèm mã lỗi; workspace giữ nguyên hoặc được đưa về checkpoint `before_restore`.
- `git.commit` bị chặn → `ToolResult` `permission_denied` kèm `hint` theo bảng chính sách.

**Bảo mật:**
- Endpoint yêu cầu token và kiểm tra `Origin`/`Host` như mọi endpoint (Task 8); không nhận đường dẫn hay ref tuỳ ý từ client.
- Push không bao giờ được `allow`, kể cả ở `auto` hay qua luật phiên.

**Giới hạn và hiệu năng:**
- Liệt kê checkpoint < 1 giây với 200 checkpoint; version git tối thiểu theo Step 029 ([ISSUES I-07](../ISSUES.md#i-07)).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 029 – Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2)](STEP_029_workspace_path_checkpoint.md): `checkpoint`, `restore`, định dạng ref, version git tối thiểu.
- [Step 030 – Permission Gate v0 (P2-11)](STEP_030_permission_gate.md): luật theo chế độ tự chủ, mẫu lệnh destructive, luật phiên, fail-closed.
- [Step 033 – Tool group search và git chỉ đọc (P2-10 phần)](STEP_033_tools_search_git_read.md): group `git` để thêm `commit`, cách chạy git qua runner và giới hạn output.
- [Step 040 – HTTP API v0 (P2-14)](STEP_040_http_api_v0.md): server, quy ước endpoint, bind `127.0.0.1`, bắt buộc token và kiểm tra `Origin`/`Host`.

**Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md).

**Quyết định cần có:** OQ-22 và cách hiểu I-11 (chốt trong Step này, bởi chủ dự án); ADR-024 (token bắt buộc cho mọi endpoint; cách sinh và phân phối token ở Step 003, [ISSUES I-21](../ISSUES.md#i-21)); event khôi phục và cách xử lý hook git ([ISSUES I-23](../ISSUES.md#i-23), Step 010).

**Công cụ / môi trường:** Windows; git đạt version tối thiểu của Step 029; repo mẫu tạm cho integration test.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/runtime/` (cập nhật) | `list_checkpoints`, `restore_checkpoint` |
| Module | `python/interfaces/http/` (cập nhật) | Endpoint checkpoint |
| Tool | `python/plugins/tool_group/git/` (cập nhật) | `git.commit` |
| Module | `python/security/gate.py`, `patterns.py` (cập nhật) | Luật commit, mẫu push |
| Test | `python/tests/unit/security/test_git_policy.py`, `python/tests/integration/execution/test_restore.py`, `python/tests/e2e/test_checkpoint_api.py` | Bảng chính sách, khôi phục, e2e |
| Tài liệu | ADR mới; `docs/open-questions.md`; `execution-engine.md` §4.3; `security.md`; `docs/design/http-api.md`; `docs/dev/ISSUES.md` (I-11) | Chốt OQ-22, endpoint mới |

## 7. Acceptance Criteria

- [ ] AC1. ADR đóng OQ-22 tồn tại, có cách hiểu I-11 đã chọn và bảng chính sách; dòng OQ-22 trong open-questions.md và I-11 trong ISSUES.md trỏ tới ADR.
- [ ] AC2. Mỗi dòng của bảng chính sách trong ADR có ít nhất một test ở `python/tests/unit/security/test_git_policy.py` cho đúng quyết định của Gate.
- [ ] AC3. Job cấp 0 ở chế độ `auto` gọi `git.commit` → `permission_denied`; `git rev-parse HEAD`, `git status --porcelain` và danh sách ref nhánh trước và sau giống hệt.
- [ ] AC4. `shell.run` với `git push`, `git push origin main`, `git -C . push --force`, `git push --mirror`, `git push origin :main` → Gate trả `ask` hoặc `deny` (không bao giờ `allow`) ở cả ba chế độ, kể cả khi phiên đã có luật allow cho `git *`.
- [ ] AC5. `GET .../checkpoints` sau một job có 2 checkpoint trả đúng 2 mục với đủ trường; thiếu hoặc sai token → 401; `Origin` lạ hoặc `Host` sai → 403; `checkpoint_id` của session khác hoặc `refs/heads/main` → 404.
- [ ] AC6. `POST .../restore`: hash mọi file không bị ignore trong workspace bằng hash lúc tạo checkpoint; có thêm một checkpoint `before_restore`; khôi phục checkpoint đó cho lại đúng trạng thái trước; `HEAD`, `git diff --cached` và ref nhánh không đổi.
- [ ] AC7. Khôi phục khi session có job `running` → 409, workspace không đổi (so hash).
- [ ] AC8. Sau toàn bộ kịch bản e2e, `git for-each-ref refs/heads refs/tags` không đổi; mọi ref mới đều nằm dưới `refs/shiro/checkpoints/`.
- [ ] AC9. `git.commit` trên nhánh riêng giả lập (fixture) chỉ commit file trong `scope.write`; hook `pre-commit` của repo fixture (ghi một file đánh dấu) không chạy.
- [ ] AC10. http-api.md có hai endpoint mới kèm mã lỗi 401/403/404/409 và ghi chú rủi ro còn lại của I-21; test e2e trong `python/tests/e2e/test_checkpoint_api.py` pass.
- [ ] AC11. `python -m pytest python/tests/unit/security python/tests/unit/tools/git python/tests/integration/execution python/tests/e2e -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** bảng chính sách commit/push (chế độ × loại workspace × lệnh); regex `checkpoint_id`; phân tích lệnh push (các biến thể ở AC4).
- **Integration:** repo git tạm trên Windows: tạo checkpoint, sửa file (gồm CRLF và file mới chưa track), khôi phục, làm lại; `git.commit` trên nhánh riêng với hook giả.
- **E2E:** qua HTTP với ScriptedProvider: chạy job sửa file → liệt kê checkpoint → khôi phục → kiểm workspace; kiểm token và `Origin`/`Host`.
- **Lệnh:** `python -m pytest python/tests/unit/security python/tests/unit/tools/git python/tests/integration/execution python/tests/e2e -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** trên một repo thật, chạy một job, khôi phục qua HTTP, rồi xác nhận bằng `git log --all --oneline` và `git status` rằng lịch sử và staging của người dùng không đổi.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P4 |
