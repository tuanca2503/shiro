# Step 087 – Nâng cấp cô lập (sandbox) trên Windows

> **Giai đoạn:** E — Nâng cao · **Khối:** P7 — Benchmark & Optimization · **Phân loại:** Advanced · **Ánh xạ:** OQ-04 (sandbox; đã đóng bằng ADR-026); [security](../../architecture/security.md) §4.8; ADR-034; ADR-036
> **Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Process do agent chạy (lệnh shell, lệnh gate, MCP server, process nền) được cô lập ở mức hệ điều hành mạnh hơn mức hiện tại "xin phép trước lệnh + Job Object", theo phương án chọn từ kết quả T6 (Step 007): restricted token hoặc tài khoản riêng (hoặc phương án khác T6 khuyến nghị). Điểm xuất phát đã chốt ở ADR-026; cơ chế nâng cấp cụ thể được chốt bằng một ADR sandbox mới. Bộ test bảo mật của Step 043 pass khi bật sandbox, và có thêm test chứng minh lớp OS chặn được hành vi khi chính sách bị vượt qua.

## 2. Description

ADR-026 (Accepted, đóng OQ-04) và [security](../../architecture/security.md) §4.8: giai đoạn đầu chỉ có xin phép trước khi chạy lệnh (Permission Gate) + Job Object (giới hạn tài nguyên, kill cả cây process) — **không phải cô lập thật**; khi public thì nâng lên restricted token hoặc tài khoản riêng; container/WSL2 và Windows Sandbox đã được cân nhắc. Step này hiện thực bước nâng cấp đó; điểm xuất phát không cần quyết định lại. Shell mặc định là `powershell.exe` 5.1, `git_bash` tuỳ chọn (ADR-026), nên sandbox phải chạy được với cả hai profile. ADR-022 giới hạn ở Windows native, nên container Linux/WSL2 nằm ngoài phạm vi nếu không có ADR mới. security §10: phân tích lệnh shell chỉ là heuristic, không thay sandbox.

Liên quan [ISSUES I-21](../ISSUES.md#i-21): HTTP API bắt buộc token cho mọi endpoint (ADR-024; nếu token lưu ra file thì file nằm trong `~/.shiro/`, chỉ user hiện tại đọc được); token không có trong env của process con, không nằm trong workspace và được đăng ký với Redactor. Rủi ro còn lại là process do agent chạy (cùng user) cố ý đọc file token hoặc bộ nhớ của server rồi tự duyệt. Restricted token hoặc tài khoản riêng chặn được việc đọc file token và mở process server; mức chặn thực tế do T6 (Step 007) đánh giá. Giảm rủi ro còn lại này là mục tiêu chính của Step đối với I-21.

**Điều kiện kích hoạt:** trước khi public, hoặc trước khi dùng chế độ `auto` trên máy dùng chung. Khi một trong hai xảy ra trước Phase 7, kéo Step lên sớm (các phụ thuộc kỹ thuật vẫn phải xong) và ghi quyết định của chủ dự án vào nhật ký (tiền lệ Step 014).

Lưu ý môi trường: máy dev là Windows 10 Home, không có Windows Sandbox và Hyper-V ([ISSUES I-07](../ISSUES.md#i-07)); restricted token, AppContainer và tài khoản cục bộ dùng được trên bản Home. Kiểm lại edition trên máy của team.

**Trong phạm vi:**
- ADR sandbox; hiện thực trong `python/platforms/windows/`; tích hợp runner; cấu hình bật/tắt; mở rộng `python/tests/security/`; đo overhead.

**Ngoài phạm vi:**
- Sandbox trên Linux/macOS (ADR-022).
- Thay Permission Gate: sandbox là lớp bổ sung, Gate và phê duyệt giữ nguyên.

## 3. Tasks

1. Đọc báo cáo T6 (Step 007) và security §4.8. Lập bảng so sánh ứng viên (restricted token/low integrity, tài khoản cục bộ riêng, AppContainer; Job Object giữ nguyên làm lớp tài nguyên): mức chặn ghi filesystem ngoài `workspace_root`, registry, mạng; chặn đọc file token của HTTP API và mở bộ nhớ process server (rủi ro còn lại của I-21); tương thích `powershell.exe` 5.1 và `git_bash` (ADR-026) và công cụ build/test của stack MVP (ADR-027: .NET SDK, Python, công cụ của PL/SQL Oracle); yêu cầu edition Windows và quyền admin; cách quản lý thông tin đăng nhập nếu dùng tài khoản riêng (không lưu mật khẩu dạng văn bản); overhead khởi động process; độ phức tạp code (Win32 API qua `ctypes` hay dependency mới — ADR-019).
2. Chủ dự án chốt cơ chế nâng cấp (restricted token hay tài khoản riêng, hoặc kết hợp) bằng ADR mới (số kế tiếp trong [decisions.md](../../design/decisions.md)) bổ sung ADR-026, gồm phương án dự phòng khi máy không hỗ trợ (từ chối chế độ `auto`, hoặc chạy chỉ với chính sách kèm cảnh báo). OQ-04 không mở lại.
3. Hiện thực trong `python/platforms/windows/sandbox.py` `[ĐỀ XUẤT]` sau interface trong `python/platforms/base.py` (Step 028): `SandboxProfile` (thư mục được ghi, mạng cho phép, loopback, giới hạn tài nguyên); runner áp profile khi spawn process. Lõi không gọi Win32 API trực tiếp (ADR-022).
4. Thư mục được ghi: `workspace_root` của job (worktree nếu có), thư mục tạm của job, thư mục artifact; nơi khác chỉ đọc hoặc không truy cập theo ADR. File token của HTTP API (vị trí theo đặc tả Step 003) và process server không đọc/mở được từ process trong sandbox (I-21). File khớp mẫu bí mật (security §4.5) không đọc được khi cơ chế hỗ trợ — bổ sung cho việc Gate hỏi lại và Redactor của [ISSUES I-22](../ISSUES.md#i-22).
5. Mạng: chặn mặc định, chỉ mở cho tool có effects `network` đã được duyệt, nếu cơ chế hỗ trợ; chặn kết nối tới cổng HTTP API của Shiro khi cơ chế cho phép (lớp bổ sung, ngoài token).
6. Tích hợp: mọi process đi qua runner của Step 028 (shell, lệnh gate, MCP server, process nền), nên áp sandbox ở runner là đủ; thêm test bảo đảm không có đường spawn nào bỏ qua runner. Cấu hình `security.sandbox: off | on`; options của request không ghi đè được.
7. Mở rộng `python/tests/security/`: test gọi runner trực tiếp (bỏ qua Gate) với lệnh ghi file ngoài workspace, ghi registry HKCU, kết nối mạng khi bị cấm, đọc file token của HTTP API, mở process server với quyền đọc bộ nhớ, đọc file mẫu bí mật → bị OS chặn khi bật sandbox (theo đúng những gì ADR cam kết); thêm dòng vào bảng mối đe doạ ↔ test (`python/tests/security/README.md`).
8. Đo overhead: thời gian khởi động process và thời gian chạy bộ gate mẫu khi bật/tắt, ≥3 lần; ghi vào báo cáo của Step.
9. Cập nhật security §4.8, execution-engine §9 và mục "Giới hạn bảo mật đã biết" của tài liệu hướng dẫn (Step 090, nếu đã có) trong cùng thay đổi.
10. Theo ADR-034, sandbox báo mức áp dụng `full` hoặc `partial` trong event của từng lệnh; thiếu backend thì từ chối với `sandbox_unavailable`, không bao giờ chạy lệnh mà không cô lập; nới quyền cho một lệnh cần phê duyệt.

## 4. Technical Requirements

**Interface:**

```python
# python/platforms/base.py (mở rộng Step 028)
@dataclass(frozen=True)
class SandboxProfile:
    writable: tuple[Path, ...]
    network: Literal["deny", "allow"]
    deny_read: tuple[Path, ...]                  # file token của HTTP API, file mẫu bí mật (I-21, I-22)
    block_loopback_ports: tuple[int, ...]        # cổng HTTP API của Shiro (lớp bổ sung ngoài token)
    resource_limits: ResourceLimits              # Job Object (đã có)

class ProcessLauncher(Protocol):
    def spawn(self, argv: Sequence[str], cwd: Path, env: Mapping[str, str],
              sandbox: SandboxProfile | None) -> ProcessHandle: ...
```

**Hành vi:**
- Bật sandbox mà cơ chế không khởi tạo được → làm theo phương án dự phòng của ADR, không âm thầm chạy không sandbox.
- Kill cả cây process bằng Job Object vẫn áp khi bật sandbox.

**Bảo mật:**
- Sandbox không mở rộng quyền nào: Gate, phê duyệt và lọc env giữ nguyên.
- Tài liệu ghi rõ những gì sandbox chặn và không chặn được.

**Giới hạn và hiệu năng:**
- Overhead đo được và ghi trong báo cáo; không có ngưỡng cứng, chủ dự án xét khi duyệt ADR.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 007 – Nghiên cứu T6: bảo mật và sandbox trên Windows](STEP_007_research_security_windows.md): so sánh cơ chế cô lập trên Windows native, đánh giá rủi ro còn lại của I-21 (process cùng user đọc token hoặc bộ nhớ server).
- [Step 028 – Process runner trên Windows (P2-09 phần 1)](STEP_028_process_runner_windows.md): runner, Job Object, interface `python/platforms/base.py` nơi áp `SandboxProfile`.
- [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md): bộ test phải pass khi bật sandbox; bảng mối đe doạ ↔ test để mở rộng.

**Cổng giai đoạn:** [Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](STEP_083_phase6_exit_m6.md).

**Quyết định cần có:** ADR-026 (Accepted: điểm xuất phát của sandbox và shell mặc định); cơ chế nâng cấp (chốt trong Step này bằng ADR mới); ADR-027 (stack cần chạy được trong sandbox); ADR-024 (token bắt buộc) và cách phân phối token cụ thể trong đặc tả Step 003 ([ISSUES I-21](../ISSUES.md#i-21)) — cần biết vị trí file token để chặn đọc.

**Công cụ / môi trường:** Windows (ghi edition khi chạy test); có thể cần quyền admin để tạo tài khoản cục bộ trong test (đánh dấu và bỏ qua có lý do khi không có quyền); không cần mạng ngoài.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/platforms/windows/sandbox.py`, `python/platforms/base.py` | `SandboxProfile`, áp sandbox khi spawn |
| Test | `python/tests/security/test_sandbox.py`, `python/tests/security/README.md` | Test bỏ qua Gate; bảng mối đe doạ ↔ test |
| Báo cáo | `docs/testing/reports/sandbox-windows.md` | Bảng so sánh ứng viên, overhead bật/tắt |
| ADR | `docs/design/decisions.md` | ADR sandbox mới: cơ chế nâng cấp, bổ sung ADR-026 |
| Tài liệu | `docs/architecture/security.md`, `docs/architecture/execution-engine.md` | §4.8, §9 theo ADR |

## 7. Acceptance Criteria

- [ ] AC1. ADR sandbox mới có trong decisions.md, dẫn chiếu ADR-026, nêu cơ chế nâng cấp đã chọn và phương án dự phòng; nhật ký ghi lý do nếu Step được kéo sớm.
- [ ] AC2. `python -m pytest python/tests/security -q` pass với `security.sandbox: on` và với `off`.
- [ ] AC3. Test mới (gọi runner trực tiếp, bỏ qua Gate): ghi file ngoài workspace, ghi registry HKCU, kết nối mạng khi bị cấm → thất bại do OS khi bật sandbox (kiểm mã lỗi truy cập bị từ chối), thành công khi tắt (chứng minh test có ý nghĩa).
- [ ] AC4. Process trong sandbox đọc file token của HTTP API hoặc mở process server để đọc bộ nhớ → bị OS từ chối nếu ADR cam kết; phần ADR không cam kết được ghi rõ trong mục "Giới hạn bảo mật đã biết" (Step 090) như rủi ro còn lại của I-21.
- [ ] AC5. Lệnh build/test mẫu của ba stack ADR-027 (.NET, PL/SQL Oracle, Python) chạy pass khi bật sandbox, qua cả profile `powershell` (5.1) và `git_bash`.
- [ ] AC6. Báo cáo overhead có số đo bật/tắt (≥3 lần mỗi bên).
- [ ] AC7. Máy không hỗ trợ cơ chế đã chọn (giả lập bằng lỗi khởi tạo) → hành vi đúng phương án dự phòng của ADR.
- [ ] AC8. `python -m pytest python/tests/integration/execution python/tests/security -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 và thư mục dự trù chỉ có `README.md` (không có code mới trong `python/platforms/posix/`).
- [ ] AC9. Tắt backend (giả lập) → lệnh bị từ chối với `sandbox_unavailable`; event của mỗi lệnh có mức `full`/`partial`; lệnh xin nới quyền tạo yêu cầu phê duyệt (ADR-034).

## 8. Testing

- **Unit:** dựng `SandboxProfile` từ job; chọn phương án dự phòng.
- **Security / integration:** `python/tests/security/test_sandbox.py` trên Windows thật với process con thật; chạy bộ Step 043 hai lần (bật/tắt).
- **Lệnh:** `python -m pytest python/tests/integration/execution python/tests/security -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** chạy một job chế độ `auto` có sandbox trên máy dùng chung thử nghiệm, xác nhận job hoàn tất và không ghi ra ngoài workspace.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 10 và AC9 (mức áp dụng sandbox, sandbox_unavailable) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P7 |
