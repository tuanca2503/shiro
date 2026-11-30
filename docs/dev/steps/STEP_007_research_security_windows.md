# Step 007 – Nghiên cứu T6: bảo mật và sandbox trên Windows

> **Giai đoạn:** C — Độ tin cậy: quyền và resume · **Khối:** P1 — Research & Architecture · **Phân loại:** Core · **Ánh xạ:** P1-06, T6, OQ-04 (ADR-026); [security](../../architecture/security.md) §4.1, §4.2, §4.5, §4.8, §10; [execution-engine](../../architecture/execution-engine.md) §4.1, §4.4, §8, §9; [ISSUES I-21](../ISSUES.md#i-21), [I-22](../ISSUES.md#i-22); ADR-036
> **Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả) · **Cập nhật:** 2026-11-30

## 1. Objective

Có `docs/research/t6-security-windows.md` gồm: giới hạn thực tế của Job Object và cách chạy process với restricted token hoặc tài khoản riêng (chuẩn bị [Step 087](STEP_087_sandbox_windows.md)); kết quả thử xem process do agent chạy (cùng user) có đọc được token của HTTP API không với từng cách lưu token — đầu vào cho [Step 003](STEP_003_http_api_design.md) và rủi ro còn lại của [ISSUES I-21](../ISSUES.md#i-21); bảng mẫu lệnh nguy hiểm và bảng lệnh đọc file bí mật qua shell ([ISSUES I-22](../ISSUES.md#i-22)), có ví dụ khớp/không khớp để [Step 030](STEP_030_permission_gate.md) chuyển thẳng thành test; bảng đặc thù đường dẫn Windows cho [Step 029](STEP_029_workspace_path_checkpoint.md); cách chặn lệnh chờ nhập cho [Step 028](STEP_028_process_runner_windows.md). [security](../../architecture/security.md) §4.1 và §4.8 được cập nhật theo kết quả.

## 2. Description

ADR-022 chốt nền tảng Windows native. ADR-026 (đóng OQ-04, [Step 002](STEP_002_owner_decisions.md)) chốt shell và hướng sandbox giai đoạn đầu: tool `shell` có `profile`, mặc định `powershell` chạy `powershell.exe` 5.1 có sẵn (Shiro không yêu cầu `pwsh` 7), `git_bash` tuỳ chọn; sandbox giai đoạn đầu là xin phép trước khi chạy lệnh + Job Object (giới hạn tài nguyên, kill cả cây process), không phải cô lập thật; khi public thì nâng lên restricted token hoặc tài khoản riêng (security §4.8). Vì vậy T6 không chọn lại shell hay hướng sandbox mà cung cấp dữ liệu để hiện thực đúng hướng đó.

Bảng mẫu lệnh viết cho hai profile: PowerShell 5.1 và Git Bash. Cú pháp riêng của cmd (`rd /s /q`, `del /s /q`…) chỉ được xét khi gọi lồng qua `cmd /c` từ hai shell này; gõ thẳng trong PowerShell thì `rd`, `del` là alias của `Remove-Item`. PowerShell 5.1 không có `&&`/`||`, toán tử ba ngôi hay `??` (ADR-026), nên ví dụ PowerShell trong bảng phải chạy được trên 5.1 (nối lệnh bằng `;`).

I-21 đã xử lý bằng token bắt buộc cho mọi endpoint của HTTP API (ADR-024, đóng OQ-25). Câu hỏi còn lại cho T6: process do agent chạy, cùng user với server, có đọc được token không với từng cách lưu — file trong `~/.shiro/` có ACL chỉ user, hay chỉ nằm trong env hoặc bộ nhớ của server. Kết quả cho Step 003 biết nên chọn cách lưu nào và rủi ro nào phải ghi ở mục "Giới hạn đã biết"; Step 087 giảm phần còn lại. Thử kết nối loopback `127.0.0.1` từ process con chỉ là dữ liệu bổ sung, không phải đầu vào quyết định.

I-22 đã chốt (ADR-023, khối cập nhật): Gate hỏi lại khi lệnh `exec` nhắc tới tên file khớp mẫu bí mật, ở bước 3 của Gate nên luật allow và luật "duyệt cho cả phiên" không ghi đè được; output của mọi tool, kể cả `shell.run`, luôn đi qua Redactor (security §4.2, §4.5). T6 cung cấp bảng lệnh mẫu cho quy tắc này và ghi trường hợp heuristic không bắt được.

Phân tích lệnh shell chỉ là heuristic, không thay được sandbox (security §10). Máy dev hiện là Windows 10 Home 10.0.19045: bản này không có Windows Sandbox và Hyper-V. Báo cáo ghi bản Windows của máy thử và nêu rõ cơ chế nào cần bản Pro/Enterprise hoặc quyền admin.

**Trong phạm vi:**
- Đọc Codex sandbox (Windows), Copilot cloud agent, Claude Code permissions, OpenHands.
- Cơ chế cô lập trên Windows native: Job Object, restricted token, tài khoản riêng, AppContainer, Windows Sandbox; WSL2 và container chỉ ghi nhận vì ADR-022.
- Thử giới hạn Job Object; thử đọc token; bảng mẫu lệnh nguy hiểm cho PowerShell 5.1 và Git Bash (kể cả lệnh lồng `cmd /c`); bảng lệnh đọc file bí mật; bảng đường dẫn Windows; lệnh chờ nhập; khuyến nghị và điều kiện nâng cấp.

**Ngoài phạm vi:**
- Thiết kế sinh và phân phối token: [Step 003](STEP_003_http_api_design.md). Hiện thực Permission Gate: [Step 030](STEP_030_permission_gate.md). Process runner và Job Object: [Step 028](STEP_028_process_runner_windows.md). Chính sách đường dẫn: [Step 029](STEP_029_workspace_path_checkpoint.md). Allowlist env và Redactor: [Step 017](STEP_017_secrets_redaction_logging.md).
- Hiện thực sandbox mạnh hơn: [Step 087](STEP_087_sandbox_windows.md). Bộ test bảo mật: [Step 043](STEP_043_security_test_suite.md).

## 3. Tasks

1. Đọc ADR-026 (shell profile, sandbox giai đoạn đầu), ADR-022, ADR-024 (token của HTTP API), ADR-025 (cấu hình và state ở `~/.shiro/`), ISSUES I-21, I-22, ADR-023 (khối cập nhật) và security §4.1, §4.2, §4.5, §4.8.
2. Đọc nguồn, ghi version và ngày: Codex sandbox trên Windows; Copilot cloud agent (môi trường tạm, chỉ push nhánh do agent tạo, CI chờ người duyệt — [reference-systems](../../research/reference-systems.md) §1); Claude Code permissions (luật allow/deny, các chế độ); OpenHands (sandbox, runtime). Mỗi hệ thống: cơ chế, chặn được gì, không chặn được gì, áp dụng được cho Shiro trên Windows native không.
3. Đánh giá từng cơ chế (bảng ở mục 4): Job Object (giới hạn bộ nhớ, tốc độ CPU, số process đồng thời; `JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE`; rủi ro thoát job bằng `CREATE_BREAKAWAY_FROM_JOB`); restricted token (`CreateRestrictedToken`: bỏ nhóm, bỏ quyền); tài khoản riêng (tạo user cục bộ, chạy process bằng `CreateProcessWithLogonW` hoặc tương đương, cấp ACL cho workspace, cách giữ mật khẩu); AppContainer (cần ACL cho workspace); Windows Sandbox (cần Pro/Enterprise). Với mỗi cơ chế: cần quyền admin không; gọi được từ Python stdlib qua `ctypes` không; chặn được ghi ra ngoài workspace, mạng ra ngoài, process con không; ngăn được process con đọc token không.
4. Thử trên máy dev bằng script tạm ngoài `python/` (xoá sau khi thử, ghi lệnh và kết quả vào báo cáo):
   - Job Object có `KILL_ON_JOB_CLOSE`: chạy cây process (PowerShell → cmd → `ping -t 127.0.0.1`), đóng job, so `Get-Process` trước và sau.
   - Giới hạn Job Object: đặt giới hạn bộ nhớ và số process, chạy lệnh vượt giới hạn, ghi hành vi (process bị kết thúc hay cấp phát thất bại, mã thoát).
   - Đọc token (I-21): một process giả lập server giữ token giả; thử từ process con chạy thường, trong Job Object, với restricted token, và với tài khoản riêng hoặc AppContainer nếu dựng được không cần admin. Với mỗi cách chạy, thử ba cách lưu: file trong thư mục giả lập `~/.shiro/` có ACL chỉ user hiện tại (đặt bằng `icacls`) → đọc bằng `Get-Content`; env của server → kiểm env của process con khi env đã lọc theo allowlist; bộ nhớ của server → thử `OpenProcess` với quyền `PROCESS_VM_READ` qua `ctypes` (chỉ kiểm quyền mở được hay không, không dump bộ nhớ).
   - Tuỳ chọn: process con gửi request tới một HTTP server thử trên `127.0.0.1` dưới từng cách chạy; ghi kết quả làm dữ liệu bổ sung.
5. Lập bảng mẫu lệnh nguy hiểm theo khuôn ở mục 4, cho PowerShell (`powershell.exe` 5.1; ghi đặc thù của 5.1 như alias `curl`/`wget` trỏ tới `Invoke-WebRequest`, alias `rd`/`del` trỏ tới `Remove-Item`) và Git Bash. Tối thiểu gồm:
   - `Remove-Item -Recurse -Force`, kể cả alias (`rm`, `del`, `erase`, `ri`, `rd`, `rmdir`) và tham số viết tắt (`-r`, `-rec`, `-fo`, `-Recurse:$true`).
   - `cmd /c rd /s /q`, `cmd /c rmdir /s`, `cmd /c del /s /q`, `format`, `rm -rf` (Git Bash).
   - `git push --force` (cả `-f`, `--force-with-lease`, `+refspec`), `git reset --hard`, `git clean -fdx`.
   - `DROP`, `TRUNCATE` trong lệnh gọi `sqlplus` (Oracle, ADR-027).
   - Mẫu phát hiện thêm, ví dụ `powershell -EncodedCommand`, `iwr … | iex`, `Start-Process -Verb RunAs`, lệnh lồng `cmd /c`, `powershell -Command`, `bash -c`.
6. Lập bảng lệnh đọc file bí mật qua shell cho I-22, theo cùng khuôn, dùng mẫu file bí mật ở security §4.5 (`.env`, `.env.*` trừ `.env.example`, `*.pem`, `*.key`, `*.pfx`, `id_rsa*`) cộng đường dẫn file token của HTTP API. Tối thiểu: `type .env` (alias của `Get-Content` trong PowerShell), `cmd /c "more < .env"`, `findstr . .env`, `Get-Content *.pem`, `gc .env`, `cat .env`, `Select-String -Path .env -Pattern .`, `head id_rsa`, `git show HEAD:.env`, `base64 .env`, `certutil -encode server.key out.txt`, lệnh đọc file token trong `~/.shiro/`, và cách gián tiếp (`Copy-Item .env a.txt` rồi đọc `a.txt`, glob `Get-Content *`, biến `$f='.env'`). Kết quả mong đợi theo quy tắc đã chốt: lệnh nhắc tên file khớp mẫu → `ask` ở bước 3 của Gate, luật allow không ghi đè; cột ghi chú nêu trường hợp heuristic không bắt được (Redactor vẫn che output).
7. Lập bảng đặc thù đường dẫn Windows cho Step 029 theo khuôn ở mục 4. Tối thiểu: junction; symlink (quyền tạo); hardlink (resolve không phát hiện được file nằm ngoài workspace); alternate data stream `file:stream` và `::$DATA`; tên thiết bị CON, PRN, AUX, NUL, COM1–COM9, LPT1–LPT9 (kể cả có đuôi như `NUL.txt`); UNC `\\server\share`; tiền tố `\\?\` và `\\.\`; tên 8.3 (`PROGRA~1`); không phân biệt hoa thường; dấu chấm hoặc khoảng trắng cuối tên; `C:foo` (tương đối theo ổ); đường dẫn dài hơn 260 ký tự; ổ `subst`.
8. Cách chặn lệnh chờ nhập cho Step 028: stdin là `DEVNULL`; `-NonInteractive` cho PowerShell; biến môi trường tắt prompt (`GIT_TERMINAL_PROMPT=0`, `GCM_INTERACTIVE=never`, `GIT_PAGER`, `PAGER`); timeout khi không có output; mẫu chuỗi gợi ý đang chờ nhập (`(y/n)`, `Press any key`, `Password:`). Bảng lệnh mẫu: `pause`, `Read-Host`, `choice`, `git commit` không có `-m`, `more`, lệnh mở hộp thoại đăng nhập.
9. Khuyến nghị: đánh giá hướng giai đoạn đầu đã chốt (xin phép + Job Object, ADR-026) bằng số liệu Task 3–4 — chặn được gì, không chặn được gì; cách lưu token nên dùng cho Step 003 và rủi ro còn lại cần ghi; các bước chuẩn bị cho restricted token hoặc tài khoản riêng; ≥3 điều kiện nâng cấp cho Step 087 (ví dụ khi public, khi bật `auto` làm mặc định, khi chạy plugin bên thứ ba). Nếu khuyến nghị khác ADR-026: ghi `[ĐỀ XUẤT]` và đề nghị ADR mới (số kế tiếp trong decisions.md), không tự đổi quyết định.
10. Cập nhật security.md: §4.1 thêm dòng mối đe doạ đặc thù Windows (hardlink, ADS, tên thiết bị, lệnh mã hoá) và kết quả thử đọc token ở dòng "Gọi HTTP API từ process cục bộ"; §4.8 ghi giới hạn đo được của Job Object và link báo cáo; §10 ghi rõ giới hạn của phân tích lệnh. Thêm kết quả thử đọc token vào I-21 và link bảng lệnh đọc file bí mật vào I-22 trong [ISSUES.md](../ISSUES.md).

## 4. Technical Requirements

**Bảng cơ chế cô lập** (cột bắt buộc): cơ chế | cần admin | gọi từ stdlib (`ctypes`) | chặn ghi ngoài workspace | chặn mạng ra ngoài | chặn/kiểm soát process con | ngăn process con đọc file token có ACL user | ngăn process con mở bộ nhớ server | chi phí hiện thực | nguồn hoặc kết quả thử.

**Bảng kết quả thử đọc token:** hàng = cách chạy process con (thường, Job Object, restricted token, tài khoản riêng hoặc AppContainer nếu dựng được); cột = cách lưu (file ACL trong `~/.shiro/`, env của server, bộ nhớ server); ô = "đọc được" / "không đọc được" / "không thử được (lý do)", kèm lệnh đã chạy.

**Khuôn bảng mẫu lệnh** (dùng cho cả bảng lệnh nguy hiểm và bảng đọc file bí mật; mỗi ví dụ là chuỗi nguyên văn, có đúng một kết quả mong đợi):

| Mẫu | Shell | Phân loại | Ví dụ khớp (≥2) | Ví dụ không khớp (≥1, gần giống) | Ghi chú |
|---|---|---|---|---|---|
| Xoá đệ quy cưỡng bức | PowerShell 5.1 | `destructive` → `ask` | `Remove-Item -Recurse -Force .\build`; `rm -r -fo C:\x` | `Get-ChildItem -Recurse` | Alias, tham số viết tắt, không phân biệt hoa thường |
| Đọc file bí mật | PowerShell 5.1 | → `ask` (Gate bước 3) | `type .env`; `cmd /c "more < .env"` | `type .env.example` | Không bắt được đọc gián tiếp qua bản sao; Redactor vẫn che output |

Cột "Phân loại" dùng đúng kết quả của Gate ([security](../../architecture/security.md) §4.2): denylist → `deny`; `destructive` → `ask` (chế độ `plan`: `deny`); lệnh nhắc tới file bí mật → `ask`, luật allow không ghi đè.

**Khuôn bảng đường dẫn:**

| Trường hợp | Ví dụ đầu vào | Kết quả mong đợi của `resolve_path` | Cách kiểm | Ghi chú |
|---|---|---|---|---|
| Junction trỏ ra ngoài | `ws\link\a.txt`, `ws\link` là junction tới thư mục ngoài workspace | `PolicyViolation` | Resolve thật (`os.path.realpath` / `Path.resolve(strict=True)`) rồi so tiền tố sau `os.path.normcase` | Tạo junction không cần admin (`mklink /J`) |

**Ràng buộc khi thử:**
- Không chạy lệnh phá huỷ thật; chỉ thử trong thư mục tạm. File bí mật và token dùng khi thử là giá trị giả.
- Script thử chỉ dùng stdlib (`ctypes`, `subprocess`, `http.server`). Không tắt Defender hay chính sách bảo mật của máy; không dump bộ nhớ process. Phần thử không cần quyền admin; cơ chế nào cần admin thì chỉ ghi nhận theo tài liệu và ghi rõ.

**Bảo mật:**
- Báo cáo không chứa tên máy, tên user, mật khẩu hay đường dẫn cá nhân; ví dụ dùng đường dẫn giả.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)](STEP_002_owner_decisions.md): ADR-026 (đóng OQ-04: profile `powershell` chạy `powershell.exe` 5.1, `git_bash` tuỳ chọn; sandbox giai đoạn đầu là xin phép + Job Object) cho phạm vi shell của các bảng; ADR-023 (khối cập nhật: quy tắc I-22), ADR-024 (token HTTP API), ADR-025 (`~/.shiro/`) cho phần thử đọc token và bảng đọc file bí mật.

**Cổng giai đoạn:** Không áp dụng (Step nghiên cứu, làm trước Step cần kết quả).

**Quyết định cần có:** ADR-022, ADR-023 (gồm quy tắc I-22), ADR-024 (token), ADR-025 (vị trí `~/.shiro/`), ADR-026 (shell và sandbox giai đoạn đầu) — đều đã có.

**Công cụ / môi trường:** Windows (ghi bản và build); `powershell.exe` 5.1, Git Bash (Git for Windows), `cmd.exe` cho lệnh lồng; NTFS; Python stdlib; mạng để đọc nguồn.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Tài liệu | `docs/research/t6-security-windows.md` | Hệ thống tham chiếu, bảng cơ chế cô lập, kết quả thử Job Object và đọc token, bảng mẫu lệnh, bảng đọc file bí mật, bảng đường dẫn, lệnh chờ nhập, khuyến nghị |
| Tài liệu | `docs/architecture/security.md` | §4.1 mối đe doạ đặc thù Windows và kết quả đọc token; §4.8 số liệu Job Object, link; §10 giới hạn heuristic |
| Tài liệu | `docs/dev/ISSUES.md` | I-21: kết quả thử đọc token; I-22: link bảng lệnh đọc file bí mật |

## 7. Acceptance Criteria

- [ ] AC1. Báo cáo có mục cho 4 hệ thống tham chiếu và bảng ≥5 cơ chế (Job Object, restricted token, tài khoản riêng, AppContainer, Windows Sandbox) với đủ cột ở mục 4.
- [ ] AC2. Báo cáo ghi kết quả thử Job Object: kill cây process (danh sách process trước và sau), hành vi khi vượt giới hạn bộ nhớ và số process (lệnh, mã thoát).
- [ ] AC3. Bảng kết quả thử đọc token đủ 3 cột cách lưu × mọi cách chạy đã thử; mỗi ô có kết quả và lệnh, hoặc lý do không thử được. Báo cáo kết luận cách lưu nên dùng ở Step 003 và rủi ro còn lại; I-21 trong ISSUES.md có link tới bảng này.
- [ ] AC4. Bảng mẫu lệnh nguy hiểm có ≥20 dòng, phủ `powershell.exe` 5.1 và Git Bash, kể cả lệnh lồng `cmd /c`; mỗi dòng có ≥2 ví dụ khớp và ≥1 ví dụ không khớp; có đủ các mẫu ở Task 5; mọi ví dụ PowerShell parse được trên 5.1 (lệnh ở mục 8).
- [ ] AC5. Bảng lệnh đọc file bí mật có ≥12 dòng phủ PowerShell 5.1, Git Bash và lệnh lồng `cmd /c`, gồm đủ các lệnh ở Task 6 (kể cả lệnh đọc file token); có ít nhất 3 dòng ghi rõ trường hợp heuristic không bắt được.
- [ ] AC6. Bảng đường dẫn có ≥14 dòng phủ mọi trường hợp ở Task 7; mỗi dòng có đúng một kết quả mong đợi.
- [ ] AC7. Bảng lệnh chờ nhập có ≥5 lệnh mẫu, mỗi lệnh có cách phát hiện hoặc chặn.
- [ ] AC8. Có khuyến nghị cho giai đoạn đầu, cách lưu token, các bước chuẩn bị restricted token hoặc tài khoản riêng, và ≥3 điều kiện nâng cấp cho Step 087.
- [ ] AC9. security.md §4.1 có dòng mới và kết quả đọc token, §4.8 có link tới báo cáo; `git diff` của Step không sửa decisions.md.

## 8. Testing

- **Unit / Integration:** Không áp dụng (Step nghiên cứu). Các bảng là đầu vào trực tiếp cho test của Step 028, 029, 030 và 043.
- **Lệnh:** chạy các script thử ở Task 4 trong thư mục tạm, so `Get-Process` trước và sau; `icacls <file token giả>` để xác nhận ACL trước khi thử đọc; parse từng ví dụ PowerShell của hai bảng lệnh bằng `[System.Management.Automation.Language.Parser]::ParseInput(...)` trong `powershell.exe` 5.1 → không có lỗi cú pháp; sau khi xoá script tạm: `git status --porcelain` → chỉ có file dưới `docs/`.
- **Kiểm tra thủ công:** chọn ≥5 dòng của bảng đường dẫn, tạo tình huống thật trên NTFS trong thư mục tạm (junction bằng `mklink /J`, ADS bằng `Set-Content -Stream`, file `NUL.txt`), xác nhận `Path.resolve()` và `os.path.realpath` cho kết quả đúng như bảng; chạy 3 lệnh ở bảng đọc file bí mật với file `.env` giả để xác nhận lệnh thật sự in được nội dung.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn C, khối P1 |
