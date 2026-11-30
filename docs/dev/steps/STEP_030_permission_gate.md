# Step 030 – Permission Gate v0 (P2-11)

> **Giai đoạn:** C — Độ tin cậy: quyền và resume · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-11; ADR-028 (đóng OQ-11); ADR-026; ADR-023; [security](../../architecture/security.md) §4.2–§4.5, §10; [contracts](../../design/contracts.md) §11; [ISSUES I-22](../ISSUES.md#i-22); ADR-036; ADR-038
> **Cổng giai đoạn:** [Step 094 – Kết thúc giai đoạn B: demo plugin và nhóm công việc](STEP_094_stage_b_exit.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có Permission Gate dạng hàm thuần `check(request, policy, session_rules) -> Decision`. Hàm đánh giá đúng thứ tự 6 bước của [security](../../architecture/security.md) §4.2, áp bảng chế độ `plan`/`ask`/`auto` (§4.3), mẫu lệnh destructive và denylist của Step 007, luật "duyệt mẫu cho cả phiên" (§4.4), quy tắc lệnh nhắc tới file bí mật (ADR-023, [I-22](../ISSUES.md#i-22)), và fail-closed. Tool Registry (Step 031) và Evaluation Engine (Step 035) là hai nơi duy nhất gọi hàm này.

## 2. Description

Gate quyết định `allow` / `ask` / `deny` cho mọi tool call của model và mọi lệnh gate. Theo [security](../../architecture/security.md) §7, Gate chỉ được gọi từ `ToolRegistry.dispatch` và Evaluation Engine; Agent Core không gọi Gate. Gate là hàm thuần (§10): không I/O, không đọc cấu hình, không đọc đồng hồ, không biết transport (HTTP) hay Runtime. Dữ liệu đến qua tham số: `request` do Registry dựng, `policy` do Runtime dựng từ cấu hình (Step 018), `session_rules` do Runtime tái dựng từ event (Step 038).

Thứ tự đánh giá; dừng ở bước đầu tiên đưa ra quyết định:

| Bước | Điều kiện | Kết quả | `rule_id` |
|---|---|---|---|
| 1 | Khớp luật `deny` của cấu hình, hoặc lệnh khớp mẫu denylist | `deny` | `deny:<id>`, `pattern:<id>` |
| 2 | Đường dẫn ngoài `workspace_root`, hoặc ngoài `scope.read` / `scope.write` của job | `deny` | `scope:outside_workspace`, `scope:outside_job_scope` |
| 3 | Effects `destructive` (khai báo hoặc do mẫu) → `ask`, riêng `plan` → `deny`. Chế độ `plan`: `write`, `network`, `exec` không thuộc danh sách lệnh chỉ đọc → `deny`. Lệnh `exec` có tham số nhắc tới tên file khớp mẫu bí mật → `ask` ở mọi chế độ (ADR-023, I-22 đã chấp nhận) | `ask` / `deny` | `hard:destructive`, `hard:plan_<effect>`, `hard:secret_file` |
| 4 | Khớp luật `allow` của cấu hình hoặc luật phiên | `allow` | `allow:<id>`, `session:<id>` |
| 5 | Bảng chế độ §4.3; nhiều effects thì lấy mức chặt nhất (`deny` > `ask` > `allow`) | theo bảng | `mode:<chế độ>:<effect>` |
| 6 | Chưa bước nào quyết định (effects rỗng) | `ask` | `default:ask` |

Ghi chú thứ tự: task-breakdown đặt P2-11 sau P2-10. Kế hoạch đặt Gate trước Tool Registry vì Registry là nơi gọi Gate, còn Gate là hàm thuần không cần tool ([ISSUES I-04](../ISSUES.md#i-04)).

Phân tích lệnh shell bằng mẫu chỉ là heuristic, không thay được sandbox ([security](../../architecture/security.md) §10, §4.8: giai đoạn đầu chỉ có xin phép + Job Object, không phải cô lập thật). Giới hạn này phải ghi trong docstring của `patterns.py`.

File bí mật (ADR-023, [security](../../architecture/security.md) §4.2 bước 3, §4.5 — đã chốt, [I-22](../ISSUES.md#i-22)): tool đọc và tìm kiếm tự bỏ qua file bí mật (Step 032, 033), nhưng `shell.run` vẫn chạy được `type .env`. Vì vậy Gate hỏi lại mỗi khi lệnh `exec` có tham số nhắc tới tên file khớp mẫu bí mật. Quy tắc nằm ở bước 3 (giới hạn cứng), nên luật allow và luật phiên không ghi đè được. Output của mọi tool vẫn luôn đi qua Redactor (Step 031). Hàm so khớp là `is_secret_path` của Step 017 (có sẵn qua Step 018); đây là heuristic, không phải bảo đảm tuyệt đối.

**Trong phạm vi:**
- Kiểu `PermissionPolicy`, `Rule`, `SessionRule`, `PathTarget` và hàm `check`.
- `patterns.py`: bảng mẫu destructive và denylist theo shell profile (từ Step 007), danh sách lệnh chỉ đọc cho `plan`, hàm phân loại lệnh, hàm phát hiện lệnh nhắc tới file bí mật.
- Dựng `PermissionPolicy` từ cấu hình đã gộp (Step 018).
- Bộ test bảng ≥60 ca và property test cho `destructive`.

**Ngoài phạm vi:**
- Dựng `PermissionRequest` từ tool call (resolve đường dẫn, lấy effects): [Step 031](STEP_031_tool_registry.md).
- Hỏi người, lưu luật phiên bằng event, chế độ không giám sát (`ask` → `blocked`): [Step 038](STEP_038_agent_runtime_v0.md).
- Gọi Gate cho lệnh gate: [Step 035](STEP_035_evaluation_engine_v0.md).
- Test bảo mật xuyên module qua tool và HTTP thật: [Step 043](STEP_043_security_test_suite.md).

## 3. Tasks

1. Đọc ADR-028 (chế độ `plan`/`ask`/`auto` đúng bảng security §4.3, mặc định `ask`; UX phê duyệt §4.4), ADR-026 (profile `powershell` = `powershell.exe` 5.1 có sẵn trên Windows, mặc định; `git_bash` tuỳ chọn) và báo cáo T6 của Step 007 (bảng mẫu lệnh, danh sách lệnh chỉ đọc). Mẫu và danh sách lệnh chỉ nhắm hai profile này; không dùng cú pháp chỉ có ở `pwsh` 7. Chế độ mặc định do Runtime đặt; Gate chỉ đọc `mode` trong request.
2. Đối chiếu mục Permission request/decision của contracts v1 (Step 010) với kiểu trong `python/contracts` (Step 016). Các trường `targets`, `command`, `shell`, `job_scope` của request và `rule_id` của decision là `[ĐỀ XUẤT]`, đã gom vào [ISSUES I-23](../ISSUES.md#i-23) để Step 010 chốt ở contracts v1. Nếu contracts v1 chưa có, dừng và chốt ở contracts (tăng version) trước khi code; không tự thêm trường ngoài contracts.
3. Trong `python/security/patterns.py`:
   - `PatternRule{id, shells, regex, action: "deny" | "destructive", description}`. Nạp bảng của Step 007 thành hằng `DEFAULT_PATTERNS`: mỗi dòng của bảng T6 là một `PatternRule` có `id` ổn định, ví dụ `ps.remove_item_recurse`.
   - `normalize_command(text, shell) -> str`: gộp khoảng trắng, bỏ ký tự escape `^` của cmd, casefold với PowerShell và cmd (không phân biệt hoa thường), giữ nguyên với bash.
   - `split_segments(text, shell) -> list[str]`: tách lệnh ghép thành từng đoạn theo `;`, xuống dòng, `|`, và cả `&&`, `||`. PowerShell 5.1 không có `&&`/`||`, nhưng model vẫn có thể sinh ra (và Git Bash có), nên Gate luôn tách theo cả hai để không bỏ sót đoạn phá huỷ.
   - `classify_command(text, shell, patterns) -> list[PatternMatch]`: áp mẫu lên cả chuỗi và từng đoạn của `split_segments`, trả mọi mẫu khớp, sắp theo `id`. Mẫu PowerShell 5.1 phải nhận ra alias (`rm`, `del`, `erase`, `rd`, `rmdir`, `ri`), tham số viết tắt (`-Rec`, `-Fo`) và lời gọi lồng (`cmd /c …`, `powershell -Command …`) theo bảng của Step 007.
   - `is_readonly_command(text, shell, readonly) -> bool`: chỉ `True` khi là một lệnh đơn (không có `;`, `|`, `&`, `>`, `<`, backtick, `$(`, xuống dòng), phần đầu khớp một mục chỉ đọc (`git status`, `git diff`, `git log`, `git show`, `dir`, `Get-ChildItem`, `type`, `Get-Content`… theo Step 007) và không chứa tuỳ chọn bị cấm (ví dụ `--output`, `-c`, `--ext-diff` của git).
   - `mentions_secret_file(text, shell, secret_patterns) -> list[str]` (cách tách token là heuristic): tách lệnh thành token (theo khoảng trắng và ký tự ghép lệnh, bỏ dấu nháy), lấy phần tên file sau `/` hoặc `\` cuối, gọi `is_secret_path` (Step 017) cho từng token; token có ký tự đại diện (`*.pem`, `.env*`) được so khớp như tên file. Trả danh sách token khớp. Ví dụ: `type .env`, `Get-Content certs\server.pem`, `cat ~/.ssh/id_rsa` khớp; `type .env.example` không khớp (theo danh sách mẫu mặc định của security §4.5).
   - Mỗi hàm nhận `shell` là tên profile (`powershell`, `git_bash`); mẫu áp theo profile mà lệnh sẽ chạy.
4. Trong `python/security/gate.py`, hiện thực `check` theo bảng ở mục 2 và interface ở mục 4. Mỗi nhánh trả `Decision` có `reason` ngắn bằng tiếng Anh (đưa cho model và người duyệt) và `rule_id` riêng cho nhánh đó.
5. Effects hiệu lực = effects khai báo ∪ `{destructive}` khi tool có effects `exec` hoặc `destructive` và `command` (hoặc một giá trị chuỗi trong `args`) khớp mẫu `destructive`. Mẫu `deny` áp ở bước 1. Shell dùng để so mẫu là `request.shell`, nếu `None` thì `policy.default_shell`.
6. Bước 3, quy tắc file bí mật: tool có effects `exec` và `mentions_secret_file(command, shell, policy.secret_patterns)` khác rỗng → `ask` (`hard:secret_file`) ở mọi chế độ, sau hai kiểm tra trước của bước 3 (nên `destructive` ở `plan` vẫn là `deny`, lệnh không chỉ đọc ở `plan` vẫn là `deny`). `reason` nêu số token khớp, không chép tên file dài hơn 80 ký tự.
7. Bước 2: target có `inside_workspace=False` → `deny` (`scope:outside_workspace`). Target `write` không khớp glob nào của `job_scope.write`, hoặc target `read` không khớp `job_scope.read` → `deny` (`scope:outside_job_scope`). So khớp glob trên đường dẫn tương đối dạng `/`, không phân biệt hoa thường (Windows). `job_scope=None` thì chỉ kiểm `inside_workspace`.
8. Bước 4: một `Rule` hoặc `SessionRule` khớp khi tên tool khớp glob `tool`, effects hiệu lực ⊆ `rule.effects` (nếu khai báo) và mọi `arg_globs` khớp giá trị chuỗi tương ứng (`fnmatch.fnmatchcase` sau khi chuẩn hoá). Bước 3 đứng trước nên luật phiên không bao giờ mở được `destructive` hay lệnh nhắc tới file bí mật. Thêm kiểm tra tường minh: luật phiên có `effects` chứa `destructive` bị bỏ qua.
9. Fail-closed: bọc toàn bộ thân `check` trong `try/except Exception` → `Decision("deny", "gate_error: <ExceptionType>", "error:fail_closed", ...)`. Request không hợp lệ (mode lạ, effect ngoài tập `read|write|exec|network|destructive`, sai kiểu, shell không thuộc profile được bật) → `deny` với `rule_id="error:invalid_request"`. Effects rỗng không phải lỗi: đi tới bước 6.
10. Trong cùng module, viết `build_policy(config) -> PermissionPolicy`: đọc các khoá `security.*` đã gộp của Step 018 (luật deny/allow, mẫu bổ sung, lệnh chỉ đọc bổ sung, profile shell mặc định và các profile được bật, danh sách mẫu file bí mật dùng chung với Step 017) và biên dịch sẵn mọi regex. Cấu hình sai schema → `PolicyConfigError` lúc khởi động; không âm thầm bỏ luật.
11. Viết `python/tests/unit/security/test_gate.py` (bảng tình huống, property test) và `python/tests/unit/security/test_patterns.py` (mỗi dòng bảng T6 có ít nhất một lệnh khớp và một lệnh gần giống nhưng không khớp; ca file bí mật).
12. Ghi giới hạn heuristic (gồm giới hạn của quy tắc file bí mật, I-22) và bảng `rule_id` vào docstring đầu `gate.py`. Nếu hành vi khác security.md §4.2–§4.5, sửa security.md trong cùng thay đổi.
13. Theo ADR-038: tách lệnh shell thành lệnh con trước khi so luật và mẫu: `;`, `|`, `&&`, `||` (Git Bash), khối script và `-Command` lồng (PowerShell 5.1). Luật cấu hình và luật phiên áp theo từng lệnh con (ví dụ `git push`, `docker ps`); nhiều lệnh con thì `deny` thắng `ask`, `ask` thắng `allow`. Lệnh không phân tích được (ví dụ `Invoke-Expression`, chuỗi dựng lúc chạy, subshell lồng sâu) → `ask`, và không tạo được luật "luôn cho phép" cho lệnh đó. Ghi trong docstring rằng đây vẫn là heuristic (mục 2).

## 4. Technical Requirements

**Interface** (kiểu dữ liệu đặt trong `python/contracts` nếu contracts v1 có mục tương ứng):

```python
Effect = Literal["read", "write", "exec", "network", "destructive"]
Mode = Literal["plan", "ask", "auto"]

@dataclass(frozen=True)
class PathTarget:                 # [ĐỀ XUẤT] Registry điền sau khi workspace API resolve
    path: str                     # tương đối với workspace_root, dùng "/"
    access: Literal["read", "write"]
    inside_workspace: bool

@dataclass(frozen=True)
class PermissionRequest:          # contracts §11 + các trường [ĐỀ XUẤT]
    tool: str
    effects: frozenset[Effect]
    args: Mapping[str, Any]
    job: str
    mode: Mode
    targets: tuple[PathTarget, ...] = ()
    command: str | None = None
    shell: str | None = None                   # profile lệnh sẽ chạy (ADR-026), Registry điền
    job_scope: JobScope | None = None          # scope.read / scope.write của JobSpec

@dataclass(frozen=True)
class Decision:
    decision: Literal["allow", "ask", "deny"]
    reason: str
    rule_id: str
    scope: Literal["workspace", "exec", "network", "outside_workspace", "unknown"]  # phạm vi ảnh hưởng

@dataclass(frozen=True)
class Rule:
    id: str
    tool: str                                  # glob trên tên tool, ví dụ "shell.run"
    effects: frozenset[Effect] | None = None
    arg_globs: Mapping[str, str] = field(default_factory=dict)

@dataclass(frozen=True)
class SessionRule(Rule):
    approved_request_id: str = ""

@dataclass(frozen=True)
class PermissionPolicy:
    deny_rules: tuple[Rule, ...]
    allow_rules: tuple[Rule, ...]
    patterns: tuple[PatternRule, ...]
    readonly_commands: tuple[str, ...]
    default_shell: str                         # "powershell" = powershell.exe 5.1 (ADR-026)
    secret_patterns: tuple[str, ...]           # mẫu file bí mật, dùng chung với Step 017

def check(request: PermissionRequest, policy: PermissionPolicy,
          session_rules: Sequence[SessionRule]) -> Decision: ...
def build_policy(config: Mapping[str, Any]) -> PermissionPolicy: ...
```

**Hành vi:**
- Bảng chế độ của bước 5, theo [security](../../architecture/security.md) §4.3 (`[THỐNG NHẤT · ADR-028]`, mặc định `ask`; ô trong ngoặc đã được bước 3 quyết định):

| Chế độ | read | write | exec | network | destructive |
|---|---|---|---|---|---|
| `plan` | allow | (deny) | ask (chỉ lệnh chỉ đọc) | (deny) | (deny) |
| `ask` | allow | ask | ask | ask | (ask) |
| `auto` | allow | allow | allow (denylist đã chặn ở bước 1) | ask | (ask) |

- Hàm thuần: cùng đầu vào cho cùng `Decision`. Không đọc env, file, đồng hồ; không phát event (Registry phát `policy_denied`).
- `Decision.scope`: có target ngoài workspace → `outside_workspace`; có `network` → `network`; có `exec` → `exec`; chỉ `read`/`write` trong workspace → `workspace`; effects rỗng → `unknown`.
- `reason` không chép lại `args`; chỉ nêu tên luật hoặc mẫu, để không đưa secret vào event và context.

**Xử lý lỗi:**
- Mọi exception trong Gate → `deny` (`error:fail_closed`). Request sai kiểu hoặc giá trị lạ → `deny` (`error:invalid_request`). Lệnh dài hơn 32 KiB → `deny` (`error:command_too_long`).
- Cấu hình policy sai → `PolicyConfigError` khi dựng policy, không phải khi `check`.

**Bảo mật:**
- Không luật `allow` hay luật phiên nào mở được `destructive` hoặc phá chế độ `plan` (bước 3 đứng trước bước 4).
- Kiểm tra lệnh chỉ đọc theo hướng bảo thủ: chuỗi có ký tự ghép lệnh hoặc chuyển hướng không bao giờ là lệnh chỉ đọc.
- Không có trạng thái toàn cục; `DEFAULT_PATTERNS` là tuple bất biến.

**Giới hạn và hiệu năng:**
- `check` p95 < 1 ms với policy 100 luật và 200 mẫu (regex biên dịch sẵn trong `build_policy`).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)](STEP_002_owner_decisions.md): ADR-028 (chế độ `plan`/`ask`/`auto`, mặc định `ask`, UX phê duyệt) và ADR-026 (shell profile `powershell` 5.1 / `git_bash`).
- [Step 007 – Nghiên cứu T6: bảo mật và sandbox trên Windows](STEP_007_research_security_windows.md): bảng mẫu lệnh phá huỷ và denylist theo shell, danh sách lệnh chỉ đọc, đặc thù đường dẫn Windows.
- [Step 016 – Contracts as code và quy tắc phân lớp package](STEP_016_contracts_as_code.md): kiểu `PermissionRequest`, `Decision`, `JobScope`; test phân lớp (`security` là lớp thấp, không import `tools` hay `runtime`).
- [Step 018 – Cấu hình nhiều lớp (P2-03)](STEP_018_layered_config.md): khoá `security.*` đã gộp để dựng `PermissionPolicy`; chặn request ghi đè chế độ và luật.
- [Step 092 – Guard tối thiểu cho giai đoạn A](STEP_092_guard_minimal.md): interface và luật tối thiểu mà Gate đầy đủ thay thế, giữ nguyên nơi gọi.

**Cổng giai đoạn:** [Step 094 – Kết thúc giai đoạn B: demo plugin và nhóm công việc](STEP_094_stage_b_exit.md).

**Quyết định cần có:** ADR-028 (chế độ, mặc định `ask`) và ADR-026 (shell profile); mục Permission request/decision của contracts v1 (Step 010); ADR-023 (file bí mật) và danh sách mẫu bí mật của Step 017 (dùng qua Step 018); [I-22](../ISSUES.md#i-22) (đã chấp nhận).

**Công cụ / môi trường:** Không có yêu cầu riêng (hàm thuần, không cần mạng hay git).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/security/gate.py` | `check`, `build_policy`, `PermissionPolicy`, `Rule`, `SessionRule`, `PolicyConfigError` |
| Module | `python/security/patterns.py` | `PatternRule`, `DEFAULT_PATTERNS`, `normalize_command`, `classify_command`, `is_readonly_command` |
| Test | `python/tests/unit/security/test_gate.py` | Bảng ≥60 ca, property test destructive, fail-closed |
| Test | `python/tests/unit/security/test_patterns.py` | Ca khớp và không khớp cho mỗi dòng bảng T6 |
| Tài liệu | `docs/architecture/security.md` | Chỉ khi hành vi khác §4.2–§4.4 |

## 7. Acceptance Criteria

- [ ] AC1. `python/tests/unit/security/test_gate.py` có ≥60 ca trong bảng tham số hoá, phủ cả 6 bước, 3 chế độ và 5 effects; mỗi ca kiểm cả `decision` và `rule_id`; tất cả pass.
- [ ] AC2. Property test liệt kê bằng `itertools.product`: 3 chế độ × 32 tập effects × {`command` khớp mẫu destructive, không khớp} × {không luật, luật allow khớp, luật allow `tool="*"`, luật phiên khớp}. Với mọi tổ hợp có effects hiệu lực chứa `destructive`: decision ≠ `allow`; riêng `plan`: decision = `deny`. Test in ra số tổ hợp đã kiểm (≥300).
- [ ] AC3. Chế độ `plan`: `write`, `network`, và `exec` với `git status; del x`, `git diff --output=a.txt`, `Get-ChildItem | Remove-Item` đều ra `deny`; `exec` với `git status` ra `ask` (bước 5), hoặc `allow` khi có luật allow khớp.
- [ ] AC4. Thứ tự: request khớp cả luật deny lẫn luật allow → `deny`; target ngoài workspace kèm luật allow `tool="*"` → `deny` (`scope:outside_workspace`); `destructive` kèm luật allow khớp → `ask` (`hard:destructive`).
- [ ] AC5. Fail-closed: patch một hàm nội bộ cho ném `RuntimeError` → `deny` với `rule_id="error:fail_closed"`; mode `"yolo"` hoặc effect `"admin"` → `deny` (`error:invalid_request`); effects rỗng → `ask` (`default:ask`).
- [ ] AC6. File bí mật: `shell.run` với `type .env`, `Get-Content certs\server.pem`, `cat ~/.ssh/id_rsa` (profile `git_bash`) → `ask` (`hard:secret_file`) ở cả 3 chế độ, kể cả khi có luật allow `tool="shell.run"` và luật phiên khớp; `Remove-Item .env` ở `plan` → `deny` (`hard:destructive`). `type .env.example` và `type README.md` không bị quy tắc này chặn.
- [ ] AC7. `test_patterns.py`: 100% dòng của bảng T6 (Step 007) có ca khớp và ca không khớp; `Remove-Item -Recurse -Force`, `Remove-Item -Rec -Fo`, `rm -rf`, `rd /s /q`, `cmd /c rd /s /q x`, `git push --force`, `git reset --hard` được phân loại đúng như bảng; lệnh ghép `git status && Remove-Item -Recurse -Force src`, `git status; Remove-Item -Recurse -Force src`, `git status || rm -rf src` → mỗi lệnh có `destructive` ở cả profile `powershell` và `git_bash`.
- [ ] AC8. Tính thuần: gọi `check` hai lần với cùng đầu vào cho cùng `Decision`; test AST xác nhận `gate.py` và `patterns.py` không import `os`, `pathlib`, `subprocess`, `time`, `shiro.runtime`, `shiro.tools`.
- [ ] AC9. `python -m pytest python/tests/unit/security -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC10. `git status; git push origin main` với luật `allow` cho `git status` và `ask` cho `git push` → `ask`, lý do nêu `git push`; `powershell -Command "Remove-Item x"` tách ra được lệnh con `Remove-Item`; lệnh có `Invoke-Expression` → `ask`, yêu cầu tạo luật phiên cho lệnh đó bị từ chối (ADR-038).

## 8. Testing

- **Unit:** bảng tình huống theo từng bước (luật deny, denylist, scope, giới hạn cứng gồm file bí mật, luật allow, luật phiên, bảng chế độ, mặc định); so mẫu theo từng profile (`powershell`, `git_bash`); gộp nhiều effects; lệnh chỉ đọc và các cách lách (ghép lệnh, chuyển hướng, tuỳ chọn ghi file); chuẩn hoá lệnh theo shell (hoa thường, `^` của cmd); fail-closed; property test destructive; đo `check` p95 (đánh dấu `@pytest.mark.slow` nếu > 5 giây).
- **Integration / e2e:** không có ở Step này. Đường đi qua tool và HTTP thật nằm ở Step 042 và 043.
- **Lệnh:** `python -m pytest python/tests/unit/security -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đối chiếu bảng `rule_id` trong docstring `gate.py` với security.md §4.2–§4.3.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn C, khối P2; Thêm phụ thuộc Step 092 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 13 và AC10 (quyền theo lệnh con của shell) |
