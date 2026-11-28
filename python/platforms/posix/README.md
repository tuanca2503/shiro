# ⚠️ THƯ MỤC DỰ TRÙ: KHÔNG CAN THIỆP

Thư mục này giữ chỗ cho phần hỗ trợ **đa nền tảng** (Linux, macOS, WSL2). Phần này vẫn nằm trong khung dài hạn nhưng **chưa được triển khai**.

- Giai đoạn hiện tại chỉ hỗ trợ **Windows native** (`python/platforms/windows/`, package `shiro.platforms.windows`).
- **Không** thêm code, file hay dependency vào thư mục này.
- **Không** import từ thư mục này ở bất kỳ đâu.
- Chỉ mở lại phạm vi này khi có ADR mới thay thế ADR-022.

Khi được triển khai, thư mục này hiện thực cùng interface với `platforms/windows/`: shell profile, spawn và kill cây process, đường dẫn, encoding. Lõi không gọi API riêng của hệ điều hành.

Tham chiếu: `docs/design/decisions.md` (ADR-022, ADR-030), `docs/architecture/execution-engine.md` §4.4.
