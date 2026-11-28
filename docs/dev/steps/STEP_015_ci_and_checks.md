# Step 015 – CI trên Windows, script kiểm tra và kiểm tra tài liệu

> **Phase:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** [testing/strategy](../../testing/strategy.md) §7; ADR-019
> **Cổng phase:** [Step 013 – Kết thúc Phase 1](STEP_013_phase1_exit_review.md) · **Cập nhật:** 2026-11-28

## 1. Objective

Mỗi push và pull request lên GitHub chạy bộ kiểm tra trên runner Windows. Máy dev chạy đúng các bước đó bằng `python/scripts/check.ps1`. `python/scripts/check_docs.py` bắt lỗi nhất quán của tài liệu: ADR/OQ không tồn tại, link hỏng, file Step sai quy chuẩn, PROGRESS.md lệch trạng thái, đồ thị phụ thuộc có chu trình. [Step 045](STEP_045_phase2_exit_m2.md) dùng CI xanh làm một điều kiện kết thúc Phase 2.

## 2. Description

[testing/strategy](../../testing/strategy.md) §7 yêu cầu CI có runner Windows (ADR-022) và không dùng key thật. ADR-019 đòi giảm rủi ro supply chain, nên action của GitHub được ghim theo commit SHA, và mọi gói được cài bằng `--require-hashes`. [README của docs/dev](../README.md) §6 giao cho Step này kiểm tự động sự khớp nhau giữa file Step, DEVELOPMENT_PLAN.md, DEPENDENCIES.md và PROGRESS.md.

Remote là `github.com/tuanca2503/shiro`. Để các bước ở CI và ở máy dev không lệch nhau, workflow gọi chính `python/scripts/check.ps1` `[ĐỀ XUẤT]`: danh sách bước chỉ có một nguồn.

Version Python đã chốt là 3.15 (ADR-030, đóng [ISSUES I-17](../ISSUES.md#i-17)); chủ dự án đã dựng `python/.venv` bằng 3.15.2. CI và máy dev dùng cùng version này. Theo ADR-030, project Python nằm trong `python/` (bố cục phẳng), package `shiro` được cài editable và mọi lệnh chạy ở gốc repo.

Cổng phase: Step thuộc P2 nhưng không phụ thuộc quyết định nào của P1, nên có thể làm sớm nếu chủ dự án đồng ý, như Step 014 ([ISSUES I-03](../ISSUES.md#i-03), [DEPENDENCIES](../DEPENDENCIES.md) §2). Khi làm sớm, ghi quyết định vào nhật ký ở mục 9.

**Trong phạm vi:**
- Cài dev requirements và package `shiro` (editable) vào `python/.venv`; ghim setuptools cho bước cài editable.
- `.github/workflows/ci.yml`, `python/scripts/check.ps1`, `python/scripts/check_docs.py` và test của nó.
- Đăng ký marker pytest `live` và `slow`; mặc định bỏ qua test `live`.
- Cập nhật overview §10 cho thư mục mới (`python/scripts/`, `.github/workflows/` — [ISSUES I-06](../ISSUES.md#i-06)) và mục "Kiểm tra" của `README.md`.

**Ngoài phạm vi:**
- Test gọi model thật, smoke eval, eval runner: [Step 042](STEP_042_mvp_e2e_integration.md), [Step 044](STEP_044_metrics_eval_runner.md); không chạy trong CI mặc định.
- Runner Linux/macOS (ADR-022). Kiểm tra anchor (`#...`) trong link: chưa làm.

## 3. Tasks

1. Ghi version đã chốt (3.15, ADR-030) vào `.python-version` (một dòng `3.15`) làm nguồn duy nhất cho CI và hướng dẫn cài `[ĐỀ XUẤT]`. Ghim setuptools (build backend của ADR-030) bằng `==` và hash trong `python/requirements-dev.txt`, kèm dòng lý do (ADR-019), để cài editable với `--no-build-isolation` mà không tải gói chưa ghim. Mỗi khi thêm dependency, kiểm có wheel Windows x64 cho Python 3.15.
2. Trong `python/.venv`: `python -m pip install --require-hashes -r python/requirements-dev.txt`, `python -m pip install --no-build-isolation --no-deps -e python`, rồi `python -m pytest python`, `ruff check .`, `ruff format --check .`. Cập nhật lệnh cài trong `README.md` và ghi kết quả vào mục 9.
3. Viết `python/scripts/check.ps1`, chạy được trên Windows PowerShell 5.1 và PowerShell 7 (không dùng `&&`, `??`, toán tử ba ngôi):
   - Tham số: `-Install` (thêm bước cài đặt đầu tiên), `-KeepGoing` (chạy hết các bước rồi tổng kết, mặc định dừng ở bước fail đầu tiên như CI).
   - Chọn interpreter: `python\.venv\Scripts\python.exe` nếu tồn tại, ngược lại `python` trên PATH (CI).
   - Các bước theo thứ tự: `python -m pip install --require-hashes -r python/requirements-dev.txt` rồi `python -m pip install --no-build-isolation --no-deps -e python` (chỉ khi `-Install`); `python -m pytest python`; `python -m ruff check .`; `python -m ruff format --check .`; `python python/scripts/check_docs.py`.
   - Sau mỗi lệnh kiểm `$LASTEXITCODE`; in `==> <tên bước>` trước mỗi bước; khi `$env:GITHUB_ACTIONS -eq 'true'` bọc mỗi bước bằng `::group::`/`::endgroup::`.
   - Cuối cùng in bảng `PASS`/`FAIL`/`SKIP` từng bước; exit code bằng exit code của bước fail đầu tiên (hoặc 1 nếu bước đó trả 0 bất thường), bằng 0 khi mọi bước pass. Script không sửa file nào.
4. Viết `.github/workflows/ci.yml`:
   - `on: push` (nhánh `main`) và `pull_request`; `permissions: contents: read`; `concurrency` theo `github.ref`, `cancel-in-progress: true`.
   - Job `check`: `runs-on: windows-latest`, `timeout-minutes: 20`. Bước 1: `actions/checkout` với `persist-credentials: false`. Bước 2: `actions/setup-python` với `python-version-file: .python-version`. Bước 3: `run: .\python\scripts\check.ps1 -Install` với `shell: powershell` (Windows PowerShell 5.1, giống máy dev).
   - Mọi `uses:` ghim commit SHA 40 ký tự, kèm chú thích tag (`# v4.x.y`). Đầu file ghi cách cập nhật: tra SHA từ trang release chính thức của action, không dùng tag trôi.
   - Không có `secrets.`, không dùng `pull_request_target`, không có quyền ghi; không chạy `pip install --upgrade pip`.
5. Viết `python/scripts/check_docs.py`, chỉ dùng stdlib. Gọi `python python/scripts/check_docs.py [--root <thư mục repo>]`. Mỗi quy tắc là một hàm trả `list[Finding]`:
   - **R1** — mọi `ADR-\d{3}` và `OQ-\d{2}` xuất hiện trong `docs/**/*.md` và `README.md` phải có trong bảng của `docs/design/decisions.md` và `docs/open-questions.md`.
   - **R2** — link markdown tương đối (cả link thường và link ảnh) trỏ tới file hoặc thư mục tồn tại. Bỏ qua `http(s)://`, `mailto:`, link chỉ có `#anchor`; bỏ phần `#...` và `?...` trước khi kiểm; bỏ qua nội dung trong khối code fenced và trong `code` inline.
   - **R3** — với mỗi `docs/dev/steps/STEP_*.md` (trừ `_TEMPLATE.md`): tên file khớp `^STEP_(\d{3}[A-Z]?)_[a-z0-9_]+\.md$`; dòng H1 `# Step <ID> – ` (gạch ngang dài) cùng ID; phần đầu có `**Phase:**`, `**Phân loại:**` thuộc {Core, Important, Advanced}, `**Ánh xạ:**`, `**Cổng phase:**`, `**Cập nhật:**`; có đúng 9 heading `## 1. Objective` … `## 9. Status` đúng thứ tự; `**Trạng thái:**` thuộc {NOT_STARTED, IN_PROGRESS, BLOCKED, COMPLETED}; `**Bằng chứng:**` khác `—` khi trạng thái là IN_PROGRESS, BLOCKED hoặc COMPLETED; dòng cuối của bảng nhật ký có cùng trạng thái; mọi link Step trong khối `**Step phụ thuộc:**` trỏ tới file Step tồn tại và có ID nhỏ hơn (so sánh `(số, hậu tố)`, ví dụ 037 < 037A < 038).
   - **R4** — bảng §5 của `docs/dev/PROGRESS.md` có đúng một dòng cho mỗi file Step, trạng thái khớp mục 9 của file đó; số liệu bảng §1 khớp số đếm thực tế.
   - **R5** — đồ thị phụ thuộc dựng từ R3 không có chu trình (Kahn); khi có, báo một chu trình cụ thể.
   - **R6** — bảng §4 của `DEVELOPMENT_PLAN.md` và bảng §7 của `DEPENDENCIES.md`: tập Step, cột phụ thuộc và cột trạng thái khớp file Step (yêu cầu của README docs/dev §6).
   - Output: mỗi dòng `<đường dẫn>:<dòng>: [Rn] <thông báo>`, sắp theo đường dẫn rồi số dòng. Exit 0 khi không có finding, 1 khi có, 2 khi chính script lỗi (ví dụ thiếu `docs/`).
6. Đăng ký marker trong `python/pyproject.toml` (`markers = ["live: gọi model hoặc API thật", "slow: chạy lâu hơn 5 giây"]`) và tạo `python/tests/conftest.py`: test `live` bị skip trừ khi chạy với `--run-live` hoặc env `SHIRO_LIVE_TESTS=1`. CI không bao giờ bật hai cờ này. Nếu Step khác đã thêm marker trước, giữ một nơi định nghĩa.
7. Viết `python/tests/unit/scripts/test_check_docs.py`. Nạp module bằng `importlib.util.spec_from_file_location` (không biến `python/scripts/` thành package). Mỗi quy tắc R1–R6 có một cây docs mẫu sạch trong `tmp_path` và ít nhất một bản đã làm hỏng.
8. Cập nhật overview §10 (thêm `python/scripts/`, `.github/workflows/`, `python/tests/unit/scripts/`) và mục "Kiểm tra" trong `README.md` (thêm `.\python\scripts\check.ps1`).
9. Push lên nhánh, mở PR, xác nhận workflow chạy xanh; tạo một commit cố ý sai lint trên nhánh nháp để xác nhận CI fail, rồi bỏ commit đó. Ghi URL hai lần chạy vào mục 9.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True, slots=True)
class Finding:
    path: str        # tương đối so với root, dùng "/"
    line: int        # 1-based; 0 khi lỗi cấp file
    rule: str        # "R1".."R6"
    message: str

def run_checks(root: Path) -> list[Finding]: ...
def find_cycles(graph: Mapping[str, Collection[str]]) -> list[list[str]]: ...
def main(argv: Sequence[str] | None = None) -> int: ...
```

- `python/scripts/check.ps1 [-Install] [-KeepGoing]` → exit 0 khi mọi bước pass.

**Hành vi:**
- CI và `check.ps1` chạy cùng danh sách bước vì CI gọi script. Thêm bước mới chỉ sửa `check.ps1`.
- `check_docs.py` đọc mọi file bằng UTF-8; output tất định (cùng input cho cùng output).

**Xử lý lỗi:**
- File không đọc được hoặc không phải UTF-8 → finding `[R0]`, script vẫn chạy hết các quy tắc khác.
- Một bước của `check.ps1` không tìm thấy lệnh (ví dụ thiếu `python`) → bước đó `FAIL` với thông báo rõ.

**Bảo mật:**
- Workflow chỉ có quyền `contents: read`, không có secret, checkout không lưu credential.
- Action ghim SHA; dependency cài bằng `--require-hashes`, không cài gói nào ngoài requirements.

**Giới hạn và hiệu năng:**
- `check_docs.py` chạy hết bộ docs hiện tại (khoảng 120 file markdown) trong dưới 5 giây.
- Job CI có `timeout-minutes: 20`.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 014 – Khung project và công cụ phát triển (P2-01)](STEP_014_project_skeleton.md): `python/pyproject.toml`, requirements ghim hash, pytest + ruff (bố cục theo ADR-030).

**Cổng phase:** [Step 013 – Kết thúc Phase 1](STEP_013_phase1_exit_review.md). Có thể làm sớm nếu chủ dự án đồng ý ([ISSUES I-03](../ISSUES.md#i-03)).

**Quyết định cần có:** sự đồng ý của chủ dự án nếu làm trước cổng. Version Python đã chốt bằng ADR-030.

**Công cụ / môi trường:** quyền cấu hình GitHub Actions trên `tuanca2503/shiro`; runner `windows-latest`; Windows PowerShell 5.1 trên máy dev; Python 3.15 (ADR-030); mạng tới PyPI để lấy version và hash của setuptools.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| CI | `.github/workflows/ci.yml` | Job Windows gọi `python/scripts/check.ps1 -Install` |
| Script | `python/scripts/check.ps1` | Chạy các bước kiểm tra như CI |
| Script | `python/scripts/check_docs.py` | Quy tắc R1–R6, chỉ stdlib |
| Cấu hình | `.python-version`, `python/pyproject.toml` (marker), `python/requirements-dev.txt` (setuptools) | Version Python chung; marker `live`, `slow`; build backend ghim hash |
| Test | `python/tests/conftest.py`, `python/tests/unit/scripts/test_check_docs.py` | Skip `live` mặc định; test từng quy tắc |
| Tài liệu | `README.md`, `docs/architecture/overview.md` §10 | Lệnh cài và kiểm tra; thư mục mới |

## 7. Acceptance Criteria

- [ ] AC1. `ci.yml` có `runs-on: windows-latest`, `permissions: contents: read`, không chứa chuỗi `secrets.`, và mọi dòng `uses:` khớp `@[0-9a-f]{40}` (kiểm bằng một test đọc file).
- [ ] AC2. Một lần chạy CI trên GitHub cho commit của Step này xanh, và một lần chạy cho commit cố ý sai lint đỏ ở bước ruff; URL cả hai được ghi ở mục 9.
- [ ] AC3. Trên máy dev, `.\python\scripts\check.ps1` (Windows PowerShell 5.1) chạy 4 bước, exit 0 với repo sạch. Thêm một file có import không dùng → exit khác 0 và tên bước `ruff check` xuất hiện với `FAIL`; xoá file → exit 0.
- [ ] AC4. `python python/scripts/check_docs.py` trên repo → exit 0 và in số file đã kiểm.
- [ ] AC5. Mỗi quy tắc R1–R6 có ít nhất một test trên cây docs làm hỏng, cho đúng một finding với đúng mã quy tắc và đường dẫn; cây docs sạch cho 0 finding. `find_cycles({"A": ["B"], "B": ["A"]})` trả về đúng một chu trình chứa A và B.
- [ ] AC6. Một test đánh dấu `@pytest.mark.live` bị skip khi chạy `python -m pytest python -q` và chạy khi thêm `--run-live`; `--strict-markers` không báo lỗi với `live` và `slow`.
- [ ] AC7. `.python-version` ghi `3.15`; `python/requirements-dev.txt` có setuptools ghim `==` và hash; trong venv sạch Python 3.15, `pip install --require-hashes -r python/requirements-dev.txt` rồi `pip install --no-build-isolation --no-deps -e python` thành công và `python -c "import shiro.platforms.windows"` chạy được.
- [ ] AC8. `python -m pytest python -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass nếu đã có.

## 8. Testing

- **Unit:** từng quy tắc của `check_docs.py` trên cây docs mẫu; tách khối code fenced và `code` inline; so sánh ID có hậu tố (`037A`); `find_cycles`; đọc `ci.yml` để kiểm AC1.
- **Integration:** `python python/scripts/check_docs.py` trên repo thật; `.\python\scripts\check.ps1` trên máy dev; lần chạy CI thật trên GitHub.
- **Lệnh:** `python -m pytest python/tests/unit/scripts -q`; `python python/scripts/check_docs.py`; `.\python\scripts\check.ps1 -Install`.
- **Kiểm tra thủ công:** mở trang Actions, xác nhận log có các nhóm bước và không có secret; xác nhận lần chạy cố ý sai lint fail ở đúng bước.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-28 | NOT_STARTED | Cập nhật theo ADR-030: Python 3.15, project trong `python/`, cài editable, ghim setuptools; bỏ việc chạy lại test khung của Step 014 |
