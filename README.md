# shiro

Harness cho autonomous coding agent dùng nội bộ. Giai đoạn hiện tại: Windows + HTTP API (ADR-022).

Tài liệu: [docs/README.md](docs/README.md).

## Cài đặt môi trường phát triển

Yêu cầu: Python 3.12, Windows.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --require-hashes -r requirements-dev.txt
```

## Kiểm tra

```powershell
python -m pytest
ruff check .
ruff format --check .
```

## Quy ước

- Mọi dependency phải ghim version và hash, kèm một dòng lý do (ADR-019). Xem chú thích đầu `requirements.txt`.
- `shiro/interfaces/cli/` và `shiro/platform/posix/` là thư mục dự trù: không thêm code (ADR-022).
