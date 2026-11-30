# Context & Memory Management

> Draft 0.1 · 2026-11-28 · Liên quan: ADR-005, ADR-015, ADR-016

## 1. Purpose

Quyết định chính xác những gì model nhìn thấy ở mỗi lượt, nhằm:
- Giữ được mục tiêu qua các tác vụ dài.
- Giảm hallucination về codebase.
- Tiết kiệm token và tận dụng cache.

Đồng thời lưu lại những gì cần nhớ.

## 2. Scope

- **Trong:** lắp ráp request, ngân sách context, xử lý output lớn, nén lịch sử, project instructions, failure memory, memory dài hạn.
- **Ngoài:** trạng thái job (event log), artifact kế hoạch (Planning Engine).

## 3. Responsibilities

1. Lắp request theo các tầng, từ ổn định đến biến động.
2. Luôn giữ job brief và tiêu chí hoàn thành trong context ("neo mục tiêu").
3. Cắt output lớn thành artifact; đưa tóm tắt và tham chiếu vào context.
4. Nén lịch sử khi chạm ngưỡng.
5. Duy trì failure memory trong job.
6. Nạp project instructions (`AGENTS.md`).

## 4. Architecture

### 4.1 Các tầng context `[ĐỀ XUẤT]`

| Tầng | Nội dung | Mức thay đổi |
|---|---|---|
| L0 | Tool definitions: meta-tool, tool pinned, tool điều khiển | Cố định trong phiên |
| L1 | Prompt vai trò, quy tắc chung | Cố định theo agent |
| L2 | `AGENTS.md`, danh mục tool group và skill (chỉ tên + mô tả ngắn) | Hiếm khi đổi |
| L3 | Job brief: mục tiêu, tiêu chí, phạm vi, ràng buộc | Cố định trong job |
| L4 | Working state: tóm tắt tiến độ, failure memory, trạng thái task | Cập nhật khi nén |
| L5 | Lịch sử các lượt gần nhất | Mỗi lượt |

Schema tool vừa khám phá và nội dung skill vừa nạp được đưa vào **L5 dưới dạng tool result**, không sửa L0 (ADR-005).

### 4.2 Output lớn `[ĐỀ XUẤT]`

- Toàn bộ output được lưu vào artifact.
- Context chỉ nhận: phần đầu, phần cuối, các dòng lỗi được trích ra, và id của artifact để agent đọc thêm theo dải dòng. Artifact nằm ở `~/.shiro/` ngoài workspace (ADR-025), nên agent đọc bằng id qua artifact store chứ không bằng đường dẫn `[ĐỀ XUẤT]`.

### 4.3 Nén lịch sử `[ĐỀ XUẤT]`

- Kích hoạt khi lượng token ước tính vượt ngưỡng, ví dụ 70% context window (OQ-12).
- Giữ nguyên L0–L3. Thay các lượt cũ trong L5 bằng một bản tóm tắt có cấu trúc đặt vào L4, gồm: việc đã làm, file đã sửa, quyết định, bằng chứng, việc còn lại.
- Do runtime kích hoạt một cách tất định; **không** phải một skill do model tự chọn (ADR-016).
- Model dùng để tóm tắt: OQ-24.
- Phương án thay thế: kết thúc job hiện tại và tạo job tiếp nối với brief mới (handoff).

### 4.4 Hiểu codebase `[CHƯA QUYẾT · OQ-07]`

- MVP `[ĐỀ XUẤT]`: cây thư mục có giới hạn độ sâu, `search.grep`, đọc file theo dải dòng.
- Quy tắc: agent không được giả định nội dung của file chưa đọc.
- Sau MVP: repo map hoặc LSP, tuỳ kết quả nghiên cứu T4.

### 4.5 Memory `[ĐỀ XUẤT]`

| Loại | Nơi lưu | Thời gian sống | Có trong MVP |
|---|---|---|---|
| Lịch sử phiên | Event log | Phiên | Có |
| Failure memory | L4, nguồn từ Evaluation Engine | Job | Không; làm ở Phase 5 cùng chữ ký lỗi và phát hiện không tiến triển |
| Artifact làm việc | `~/.shiro/sessions/<id>/artifacts/` | Phiên | Có |
| Project instructions | `AGENTS.md` (do người viết) | Lâu dài | Có, chỉ đọc |
| Memory dài hạn do agent ghi | `~/.shiro/memory/` (theo dự án, ADR-025) | Lâu dài | `[CHƯA QUYẾT · OQ-10]` |

Mỗi mục failure memory gồm: chữ ký lỗi, cách sửa đã thử, kết quả. Mục đích là để agent không lặp lại cách sửa đã thất bại.

## 5. Interfaces

- `build(agent_spec, job, history, budget) -> CanonicalRequest`
- `compact(job_id, reason) -> CompactionResult` (phát event `context_compacted`)
- `register_large_output(content, source) -> ArtifactRef`
- `load_project_instructions(workspace) -> Instructions`

## 6. Dependencies

Model Registry (context window, ước lượng token), event log, Evaluation Engine (failure memory), Tool Registry và Skill Registry (danh mục ngắn).

## 7. Data Flow

- Event log + JobSpec + metadata của registry → `build` → request.
- ToolResult lớn → artifact + tóm tắt → lịch sử.
- Chạm ngưỡng → `compact` → L4.

## 8. Failure Handling

| Tình huống | Xử lý |
|---|---|
| Tóm tắt thất bại | Cắt cơ học các lượt cũ nhất, vẫn giữ L0–L4 |
| Vẫn tràn context sau khi nén | `failed: context_exhausted`; đề xuất tạo job tiếp nối |

## 9. Security Considerations

- Nội dung file và output tool được đóng khung, ghi rõ nguồn, coi là dữ liệu không tin cậy.
- Chỉ nạp project instructions từ vị trí tin cậy (gốc repo hoặc đường dẫn được cấu hình).
- Lọc secrets trước khi đưa vào context.
- Nội dung file bí mật mặc định không được đưa vào context (ADR-023, `security.md` §4.5).

## 10. Implementation Considerations

- Đo token mỗi lượt và tỷ lệ cache hit ngay từ Phase 2.
- Ngưỡng nén cấu hình riêng theo từng model.
- Ước lượng token bằng tokenizer của provider nếu có; nếu không, dùng heuristic thiên về an toàn.
- Nén không phá dữ liệu: bản tóm tắt thay một đoạn trong phần model nhìn thấy, event gốc vẫn nằm trong log và được tham chiếu; output tool lớn được cắt (đầu, giữa, cuối) trước khi tóm tắt; nén cả khi provider trả `context_window_exceeded`, rồi thử lại đúng một lần `[THỐNG NHẤT · ADR-034]`.
- `AGENTS.md` đổi giữa phiên vào context dạng message delta, L2 giữ nguyên; `AGENTS.md` của thư mục con được nạp dạng delta khi agent đọc file trong thư mục đó. Bản tóm tắt được tính sẵn ở nền khi gần ngưỡng nén; tóm tắt giữ nguyên văn các định danh `[THỐNG NHẤT · ADR-038]`.

## 11. Open Questions

OQ-07, OQ-10, OQ-12, OQ-24.