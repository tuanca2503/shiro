# Execution Engine

> Draft 0.1 · 2026-11-28 · Liên quan: ADR-013

## 1. Purpose

Thực hiện mọi thao tác có hiệu ứng lên máy một cách có kiểm soát: chạy process, truy cập workspace, quản lý worktree cho worker, tạo checkpoint để hoàn tác.

## 2. Scope

- **Trong:** process runner, workspace, worktree, checkpoint, giới hạn tài nguyên, lưu output, tích hợp sandbox.
- **Ngoài:** quyết định quyền, hợp đồng tool.

## 3. Responsibilities

1. Chạy lệnh với timeout, khả năng hủy, giới hạn output và env đã được lọc.
2. Phân giải đường dẫn và chặn mọi truy cập ra ngoài `workspace_root`.
3. Tạo và xoá worktree và nhánh cho các job ghi; thực hiện merge.
4. Tạo checkpoint trước khi thay đổi.
5. Lưu toàn bộ output thành artifact và trả về bản rút gọn.

## 4. Architecture

### 4.1 Workspace `[ĐỀ XUẤT]`

- Mỗi job có một `workspace_root`: repo chính hoặc một worktree.
- Mọi đường dẫn được resolve (kể cả symlink) rồi kiểm tra có nằm trong root hay không.

### 4.2 Worktree cho worker `[ĐỀ XUẤT · ADR-013]`

- Job có hiệu ứng ghi chạy song song: mỗi job một worktree và một nhánh `shiro/<session>/<job>`.
- Job chỉ đọc dùng chung workspace.
- Merge vào nhánh tích hợp của session. Khi có conflict, manager xử lý hoặc escalate (OQ-21).
- Sau merge luôn chạy integration gate.

```mermaid
flowchart LR
  I[Nhánh tích hợp] --> W1[worktree job A]
  I --> W2[worktree job B]
  W1 --> MG[Merge]
  W2 --> MG
  MG -->|conflict| C[Manager / escalate]
  MG -->|ok| IG[Integration gate]
```

### 4.3 Checkpoint `[ĐỀ XUẤT · OQ-22]`

- Tạo checkpoint trước thay đổi đầu tiên của job, và trước mỗi lần hoàn tác (để có thể làm lại).
- Checkpoint là một commit snapshot, tạo từ index tạm và lưu dưới ref riêng `refs/shiro/checkpoints/<session>/<job>/<n>`. Cách này:
  - Không di chuyển `HEAD`, không tạo commit trên nhánh của người dùng.
  - Không đụng vào staging area của người dùng.
  - Không làm thay đổi `git log` của bất kỳ nhánh nào.
- Hoàn tác là khôi phục file trong `workspace_root` theo snapshot. Người dùng hoàn tác qua HTTP API.
- Job có worktree riêng (cấp 1–2) commit trên nhánh `shiro/<session>/<job>` như §4.2.
- Job cấp 0 chạy trong cây làm việc chính: thay đổi được để ở dạng chưa commit cho người dùng xem lại. Việc agent tự commit theo OQ-22.
- Ở chế độ tự động, không bao giờ sửa trực tiếp nhánh chính của người dùng.

### 4.4 Process runner

- Nền tảng hiện tại: Windows (ADR-022). Lõi trừu tượng hoá thành khái niệm "shell profile".
- Shell `[THỐNG NHẤT · ADR-026]`: profile mặc định `powershell`, chạy `powershell.exe` 5.1 có sẵn trên Windows, không cài thêm gì; Git Bash tuỳ chọn. Output của PowerShell 5.1 mặc định không phải UTF-8, nên runner đặt encoding cho output trước khi chạy lệnh.
- Mọi lời gọi phụ thuộc OS (spawn process, kill cây process, encoding, đường dẫn) nằm trong `platforms/windows/`. `platforms/posix/` là thư mục dự trù, chưa có code.
- Mỗi lệnh ghi nhận: `cwd`, env (theo allowlist), timeout, giới hạn output, mã thoát, thời gian chạy.
- Process nền (dev server, watcher): đăng ký với engine, đọc output tăng dần, tự dừng khi job kết thúc.

## 5. Interfaces

- `run(command, cwd, env, timeout, limits) -> ExecResult{exit_code, excerpt, stdout_ref, stderr_ref, duration, timed_out}`
- `start_background`, `read_output(handle, since)`, `stop(handle)`
- `resolve_path(job, path) -> Path | PolicyViolation`
- `create_worktree(job)`, `merge(job, target) -> MergeResult`, `remove_worktree(job)`
- `checkpoint(job) -> CheckpointRef`, `restore(ref)`

## 6. Dependencies

git (bắt buộc cho worktree và checkpoint), hệ điều hành, công cụ sandbox nếu được chọn.

## 7. Data Flow

Tool plugin → Execution Engine → hệ điều hành → `ExecResult` → artifact (bản đầy đủ) + excerpt (đưa vào context).

## 8. Failure Handling

| Tình huống | Xử lý |
|---|---|
| Timeout | Kill cả cây process; trả về output một phần |
| Lệnh chờ nhập từ bàn phím | Kill; báo `interactive_prompt_detected` |
| Repo không phải git | Tắt worktree và checkpoint; chỉ cho chạy cấp 0, tuần tự; cảnh báo người dùng |
| Ref checkpoint tích tụ | Dọn các ref `refs/shiro/checkpoints/<session>/` theo hạn giữ lại trong cấu hình; không xoá ref của session còn resume được |
| Merge lỗi | Giữ nguyên worktree để điều tra |

## 9. Security Considerations

- Kiểm tra đường dẫn sau khi resolve để chặn `..` và symlink trỏ ra ngoài.
- Không truyền API key của Shiro cho process con, trừ khi được cấu hình rõ.
- Sandbox `[THỐNG NHẤT · ADR-026]`: giai đoạn đầu chỉ có xin phép trước lệnh + Job Object, không phải cô lập thật; nâng lên restricted token hoặc tài khoản riêng khi public (`security.md` §4.8). Trên Windows có ít lựa chọn hơn so với Linux hay macOS.

## 10. Implementation Considerations

- Trên Windows, kill cây process cần cơ chế riêng (job objects).
- Chuẩn hoá encoding của output (UTF-8 và code page của Windows).
- Ghi lệnh đầy đủ vào event log để phục vụ audit.
- Giới hạn mặc định cho process nền: 10 process mỗi session; giữ 256 KiB output gần nhất khi đang chạy và 16 KiB sau khi kết thúc, phần còn lại vào artifact `[ĐỀ XUẤT · ADR-034]`.
- Sandbox báo mức áp dụng `full` hoặc `partial` trong event của từng lệnh; thiếu backend thì từ chối với `sandbox_unavailable`, không bao giờ chạy lệnh mà không cô lập; nới quyền cho một lệnh cần phê duyệt `[THỐNG NHẤT · ADR-034]`.

## 11. Open Questions

OQ-21, OQ-22. (OQ-04 đã đóng bằng ADR-026.)