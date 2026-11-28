# Step 014 – Khung project và công cụ phát triển (P2-01)

> **Phase:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-01; ADR-019; ADR-022; [overview](../../architecture/overview.md) §10
> **Cổng phase:** Không áp dụng (làm trước cổng [Step 013](STEP_013_phase1_exit_review.md) theo yêu cầu chủ dự án ngày 2026-11-28 — [ISSUES I-03](../ISSUES.md#i-03)) · **Cập nhật:** 2026-11-28

## 1. Objective

Repo có khung package `shiro/` đúng bố cục [overview](../../architecture/overview.md) §10, file `pyproject.toml`, requirements ghim version và hash, công cụ pytest và ruff, và một test chặn việc thêm file vào thư mục dự trù. File Step này ghi lại hiện trạng tại commit ba6fac9 để làm cơ sở cho mọi Step viết code sau.

## 2. Description

**Cập nhật sau khi hoàn tất (ADR-030, 2026-11-28):** chủ dự án chuyển khung vào `python/` theo bố cục phẳng: thư mục `python/` chính là package `shiro`, tên import giữ nguyên nhờ khai `package-dir` cho setuptools. `platform/` đổi thành `platforms/`, `tests/test_skeleton.py` bị bỏ, Python dùng lâu dài là 3.15. Đường dẫn và nội dung trong file này là hiện trạng tại commit ba6fac9; bố cục hiện tại ở [overview](../../architecture/overview.md) §10.

Step được làm sớm, trước khi Phase 1 đóng, theo yêu cầu của chủ dự án ngày 2026-11-28 ([ISSUES I-03](../ISSUES.md#i-03)). Đây là ngoại lệ có chủ đích: các Step P2 khác vẫn chờ cổng [Step 013](STEP_013_phase1_exit_review.md).

Khung chỉ có cấu trúc, không có logic nghiệp vụ. Mỗi thành phần kiến trúc có một subpackage, `__init__.py` chỉ chứa docstring trỏ tới tài liệu thành phần. Hai thư mục dự trù theo ADR-022 (`shiro/interfaces/cli/`, `shiro/platform/posix/`) chỉ có `README.md` cảnh báo và không có `__init__.py`, nên không import được. Công cụ phát triển chọn theo ADR-019 và [testing/strategy](../../testing/strategy.md) §8: pytest (test runner) và ruff (lint + format). Hash trong requirements chỉ gồm wheel Windows x64 hoặc wheel thuần Python, vì giai đoạn hiện tại chỉ hỗ trợ Windows.

**Trong phạm vi:**
- Cấu trúc package và thư mục dự trù; `pyproject.toml`; `requirements.txt`, `requirements-dev.txt`; `.gitignore`; `README.md`.
- `tests/test_skeleton.py`: mọi subpackage import được; thư mục dự trù chỉ chứa `README.md`.
- Cập nhật `docs/architecture/overview.md` §10 (bố cục khung) và `docs/testing/strategy.md` §8 (công cụ đã chọn) trong cùng commit.

**Ngoài phạm vi:**
- CI trên Windows, `scripts/check.ps1`, kiểm tra tài liệu: [Step 015](STEP_015_ci_and_checks.md).
- Chốt version Python lâu dài và dựng lại `.venv`: [Step 015](STEP_015_ci_and_checks.md) ([ISSUES I-17](../ISSUES.md#i-17)).
- Package `shiro/contracts/` và test phân lớp import: [Step 016](STEP_016_contracts_as_code.md).
- Dependency lúc chạy: thêm cùng Step cần nó (thư viện JSON Schema ở Step 016, thư viện đọc cấu hình ở Step 018 nếu OQ-09 cần, HTTP client ở Step 021, HTTP server ở Step 040).

## 3. Tasks

1. Tạo `.gitignore` cho dự án Python: bytecode, build, `.venv/`, cache của pytest/ruff/mypy/coverage, `.env` và `.env.*` (trừ `.env.example`), `.shiro/sessions/` (không ignore cả `.shiro/`, vì lúc đó phần còn lại là cấu hình dự án; lý do này không còn sau ADR-025 — xem nhật ký mục 9), file IDE/OS, `.claude/settings.local.json`.
2. Tạo `pyproject.toml`: metadata (`name = "shiro"`, `version = "0.0.1"`, `requires-python = ">=3.12"`, `dependencies = []` vì dependency nằm trong requirements); `[tool.pytest.ini_options]` với `minversion = "9.0"`, `testpaths = ["tests"]`, `pythonpath = ["."]`, `addopts = "-ra --strict-markers --strict-config"`; `[tool.ruff]` với `line-length = 100`, `extend-exclude = [".shiro"]`; `[tool.ruff.lint] select = ["E", "W", "F", "I", "B", "UP"]`; `[tool.ruff.format] quote-style = "double"`.
3. Tạo `requirements.txt` chưa có gói nào: dòng đầu `# -*- coding: utf-8 -*-` (pip 23.2 trên Windows đọc file bằng code page hệ thống nếu thiếu — [ISSUES I-07](../ISSUES.md#i-07)), khối chú thích quy tắc ADR-019 và danh sách thời điểm thêm dependency đầu tiên.
4. Tạo `requirements-dev.txt`: dòng coding, `-r requirements.txt`, pytest 9.2.0 và ruff 0.17.6 kèm một dòng lý do mỗi gói, 5 gói kéo theo của pytest (colorama 0.4.6, iniconfig 2.3.1, packaging 26.4, pluggy 1.7.0, pygments 2.21.0). Mọi gói ghim `==` và `--hash=sha256:`; ghi cách nâng version (`pip install --dry-run --report`).
5. Tạo `shiro/__init__.py` và subpackage cho từng thành phần: `core`, `runtime`, `providers`, `context`, `planning`, `tools`, `skills`, `execution`, `evaluation`, `security`, `multi_agent`, `interfaces`, `interfaces/http`, `platform`, `platform/windows`. Mỗi `__init__.py` chỉ có docstring trỏ tới tài liệu thành phần.
6. Tạo `shiro/interfaces/cli/README.md` và `shiro/platform/posix/README.md` cảnh báo "THƯ MỤC DỰ TRÙ: KHÔNG CAN THIỆP", không tạo `__init__.py`.
7. Viết `tests/test_skeleton.py`: `test_package_importable` (tham số hoá 16 package) và `test_reserved_dir_only_has_readme` (2 thư mục dự trù).
8. Viết `README.md`: yêu cầu môi trường, lệnh dựng `.venv` và cài `--require-hashes`, lệnh kiểm tra, quy ước ADR-019 và ADR-022.
9. Cập nhật overview §10 và strategy §8 trong cùng commit; chạy kiểm tra ở mục 8 và ghi bằng chứng.

## 4. Technical Requirements

**Bố cục và import:**
- Mỗi subpackage ứng với một tài liệu thành phần; docstring nêu đường dẫn tài liệu.
- `shiro/interfaces/cli/` và `shiro/platform/posix/` không phải package Python. Mọi file khác `README.md` trong hai thư mục này làm `test_reserved_dir_only_has_readme` fail.

**Dependency (ADR-019):**
- Mỗi gói, kể cả gói kéo theo, có `==<version>` và ít nhất một `--hash=sha256:`; cài bằng `pip install --require-hashes`, nên gói nào thiếu hash thì pip từ chối cài.
- Mỗi gói mới có một dòng chú thích nêu lý do; giữ dòng `# -*- coding: utf-8 -*-` ở đầu mọi file requirements.
- Hash chỉ gồm wheel Windows x64 hoặc wheel thuần Python (ADR-022). Cài trên nền tảng khác sẽ thất bại, đây là hành vi mong muốn.

**Bảo mật:**
- Không có secret trong repo; `.env*` bị ignore. `.shiro/sessions/` bị ignore để phòng hờ; từ ADR-025, Shiro lưu cấu hình và state ở `~/.shiro/`, không ghi vào repo.

**Giới hạn:**
- Chưa có dependency lúc chạy; khung không chứa code nghiệp vụ.

## 5. Dependencies

**Step phụ thuộc:** Không có.

**Cổng phase:** Không áp dụng. Step thuộc P2 nhưng đã làm trước cổng [Step 013 – Kết thúc Phase 1](STEP_013_phase1_exit_review.md) theo yêu cầu chủ dự án ([ISSUES I-03](../ISSUES.md#i-03)).

**Quyết định cần có:** Không có. Áp dụng ADR-019 và ADR-022. Tên package `shiro` và thư mục `~/.shiro/` đã được xác nhận bằng ADR-029 (đóng OQ-18, 2026-11-28), nên khung giữ nguyên tên.

**Công cụ / môi trường:** Windows 10, Python 3.12.0 trong `.venv` tại thời điểm làm. Sau đó chủ dự án chọn Python 3.15 và dựng `python/.venv` (ADR-030, đóng [ISSUES I-17](../ISSUES.md#i-17)).

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Cấu hình | `pyproject.toml` | Metadata, cấu hình pytest và ruff |
| Cấu hình | `requirements.txt`, `requirements-dev.txt` | Dependency ghim version + hash, có dòng lý do |
| Cấu hình | `.gitignore` | Python, `.venv`, cache, `.env*`, `.shiro/sessions/`, IDE/OS |
| Module | `shiro/__init__.py`, `shiro/*/__init__.py` | 16 package chỉ có docstring |
| Tài liệu | `shiro/interfaces/cli/README.md`, `shiro/platform/posix/README.md` | Cảnh báo thư mục dự trù |
| Test | `tests/test_skeleton.py` | Import được; thư mục dự trù chỉ có README |
| Tài liệu | `README.md` | Cài đặt, lệnh kiểm tra, quy ước |
| Tài liệu | `docs/architecture/overview.md` §10, `docs/testing/strategy.md` §8 | Bố cục khung; công cụ đã chọn |

## 7. Acceptance Criteria

- [x] AC1. 16 package (`shiro`, 13 subpackage thành phần, `shiro.interfaces`, `shiro.platform`) import được, mỗi `__init__.py` chỉ có docstring. Bằng chứng: commit ba6fac9; `test_package_importable` 16 trường hợp pass.
- [x] AC2. `shiro/interfaces/cli/` và `shiro/platform/posix/` chỉ chứa `README.md`, không có `__init__.py`. Bằng chứng: `test_reserved_dir_only_has_readme` 2 trường hợp pass.
- [x] AC3. `pyproject.toml` có `requires-python = ">=3.12"`, pytest `pythonpath = ["."]` và `--strict-markers --strict-config`, ruff `line-length = 100` với lint `E, W, F, I, B, UP`. Bằng chứng: nội dung file tại commit ba6fac9.
- [x] AC4. `requirements-dev.txt` ghim pytest 9.2.0, ruff 0.17.6 và 5 gói kéo theo, mỗi gói có `==` và `--hash=sha256:`, dòng đầu là `# -*- coding: utf-8 -*-`. Bằng chứng: `pip install --require-hashes -r requirements-dev.txt` thành công ngày 2026-11-28.
- [x] AC5. `requirements.txt` không có gói nào, có dòng coding và khối quy tắc ADR-019. Bằng chứng: nội dung file tại commit ba6fac9.
- [x] AC6. `.gitignore` ignore `.shiro/sessions/` nhưng không ignore `.shiro/`, ignore `.env` và `.env.*` trừ `.env.example`. Bằng chứng: nội dung file tại commit ba6fac9.
- [x] AC7. `python -m pytest` → 18 passed; `ruff check .` → All checks passed; `ruff format --check .` → sạch. Bằng chứng: kiểm lại ngày 2026-11-28, trước 11:03.

## 8. Testing

- **Unit:** `tests/test_skeleton.py`: 16 trường hợp import và 2 trường hợp thư mục dự trù.
- **Lệnh:** `python -m pip install --require-hashes -r requirements-dev.txt`; `python -m pytest`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra lại:** không còn áp dụng, vì test khung đã bị bỏ theo ADR-030. Kiểm tra môi trường mới (cài editable trong `python/.venv`) thuộc [Step 015](STEP_015_ci_and_checks.md).

## 9. Status

**Trạng thái:** COMPLETED

**Bằng chứng:** Commit ba6fac9 (2026-11-28). Kiểm lại 2026-11-28: `python -m pytest` → 18 passed; `ruff check .` → All checks passed; `ruff format --check .` → sạch; `pip install --require-hashes -r requirements-dev.txt` thành công. Ghi chú môi trường: bằng chứng được ghi trước 11:03 ngày 2026-11-28; sau thời điểm đó `.venv` bị hỏng (Python 3.12 có vẻ đã bị gỡ — [ISSUES I-17](../ISSUES.md#i-17)). Trạng thái COMPLETED vẫn đúng vì sản phẩm của Step là file trong repo. Sau đó bố cục đổi theo ADR-030 và test khung bị bỏ (dòng nhật ký cuối).

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | COMPLETED | Làm trước cổng Step 013 theo yêu cầu chủ dự án ([ISSUES I-03](../ISSUES.md#i-03)). Commit ba6fac9; `python -m pytest` → 18 passed; `ruff check .` → All checks passed; `ruff format --check .` → sạch; cài `--require-hashes` thành công |
| 2026-11-28 | COMPLETED | Tạo file Step ghi lại hiện trạng. Sau 11:03 `.venv` hỏng ([ISSUES I-17](../ISSUES.md#i-17)); trạng thái giữ nguyên, chờ chạy lại kiểm tra khi dựng lại `.venv` |
| 2026-11-28 | COMPLETED | Theo ADR-025 (cấu hình và state ở `~/.shiro/`): sửa chú thích mục state trong `.gitignore`; dòng `.shiro/sessions/` giữ lại để phòng hờ, AC6 vẫn đúng |
| 2026-11-28 | COMPLETED | ADR-030: chủ dự án chuyển khung vào `python/` (bố cục phẳng), bỏ `tests/test_skeleton.py`, chọn Python 3.15; `platform/` đổi thành `platforms/`, `python/pyproject.toml` khai `package-dir = {"shiro" = "."}`. Kiểm lại trong venv tạm (Python 3.14 có sẵn setuptools 80.9.0, không tải gói): cài editable → `import shiro` trỏ vào `python/__init__.py`, module chuẩn `platform` không bị che; wheel có đủ 16 package. AC1, AC2, AC7 là bằng chứng tại ba6fac9, không chạy lại được vì test đã bỏ |
