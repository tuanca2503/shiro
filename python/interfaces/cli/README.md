# ⚠️ THƯ MỤC DỰ TRÙ: KHÔNG CAN THIỆP

Thư mục này giữ chỗ cho **CLI** của Shiro. CLI vẫn nằm trong khung dài hạn nhưng **chưa được triển khai**.

- Giai đoạn hiện tại chỉ hỗ trợ **HTTP API** (`python/interfaces/http/`, package `shiro.interfaces.http`).
- **Không** thêm code, file hay dependency vào thư mục này.
- **Không** import từ thư mục này ở bất kỳ đâu.
- Chỉ mở lại phạm vi này khi có ADR mới thay thế ADR-022.

Khi được triển khai, CLI là một client nữa của Runtime API và dùng lại đúng tập thao tác trong `docs/architecture/agent-runtime.md` §5. Không đặt logic nghiệp vụ ở đây.

Tham chiếu: `docs/design/decisions.md` (ADR-022, ADR-030), `docs/planning/roadmap.md` (mục "Dự trù, chưa xếp phase").
