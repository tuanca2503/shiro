# shiro

Harness cho autonomous coding agent dùng nội bộ. Giai đoạn hiện tại: Windows + HTTP API (ADR-022).

Tài liệu: [docs/README.md](docs/README.md).

## Bố cục

- `python/`: project Python (ADR-030). Thư mục này chính là package `shiro` (bố cục phẳng), cùng `pyproject.toml`, `requirements*.txt` và `.venv`.
- `docs/`: tài liệu kiến trúc và kế hoạch phát triển.

## Cài đặt môi trường phát triển

Yêu cầu: Windows, Python 3.15. Chạy các lệnh ở gốc repo.

```powershell
py -3.15 -m venv python\.venv
.\python\.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r python\requirements-dev.txt
python -m pip install --no-deps -e python
```

Lệnh cuối cài package `shiro` ở chế độ editable, nên `import shiro` trỏ vào thư mục `python/`.

## Kiểm tra

```powershell
python -m pytest python
ruff check .
ruff format --check .
```

## Quy ước

- Mọi dependency phải ghim version và hash, kèm một dòng lý do (ADR-019). Xem chú thích đầu `python/requirements.txt`.
- `python/interfaces/cli/` và `python/platforms/posix/` là thư mục dự trù: không thêm code (ADR-022).
- Package con mới phải thêm vào `packages` trong `python/pyproject.toml`; tên không được trùng module chuẩn của Python (ADR-030).
