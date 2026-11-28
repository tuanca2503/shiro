# Roadmap

> Draft 0.1 · 2026-11-28
> Cấu trúc 7 phase lấy theo tài liệu gốc của dự án `[THỐNG NHẤT]`. Nội dung và điều kiện chuyển phase là `[ĐỀ XUẤT]`.
> Ngưỡng định lượng sẽ được đặt sau khi có số liệu baseline (P1-09); không đặt trước.
> Kế hoạch thực thi chi tiết theo Step và tiến độ: [docs/dev/](../dev/README.md).

## Nguyên tắc

- Xây một hệ thống nhỏ chạy tốt trước khi mở rộng.
- Agent đơn phải tốt trước khi làm đa tác nhân, vì mỗi worker bản chất là một agent đơn.
- Eval chạy xuyên suốt từ Phase 1, không chỉ ở Phase 7.

```mermaid
flowchart LR
  P1[P1 Research & Architecture] --> P2[P2 Core Runtime]
  P2 --> P3[P3 Tools & Skills]
  P3 --> P4[P4 Coding Workflow]
  P4 --> P5[P5 Testing & Self-Correction]
  P5 --> P6[P6 Multi-Agent]
  P6 --> P7[P7 Benchmark & Optimization]
  E[(Eval nội bộ)] -.-> P2 & P3 & P4 & P5 & P6 & P7
```

## Phase 1 — Research & Architecture (đang thực hiện)

- **Mục tiêu:** chốt kiến trúc và hợp đồng; có số đo baseline.
- **Tính năng / công việc:**
  - Bộ tài liệu này.
  - Trả lời OQ-01..OQ-05; chốt ADR-005 và ADR-010.
  - Nghiên cứu T1, T2, T3, T4, T6, T7.
  - Eval v0 (20–30 task).
  - Chạy baseline.
- **Phụ thuộc:** —
- **Đầu ra:** tài liệu v1, `contracts.md` v1, eval v0, báo cáo baseline.
- **Điều kiện chuyển phase:**
  - OQ-01..05 đã đóng.
  - ADR-005 và ADR-010 có trạng thái cuối.
  - Có số baseline trên eval v0.
  - OQ-08, OQ-09 và OQ-25 đã đóng.

## Phase 2 — Core Runtime (MVP agent đơn, cấp 0)

- **Mục tiêu:** một agent đơn sửa được code thật, có kiểm soát và có bằng chứng.
- **Tính năng:**
  - Event log và resume.
  - Cấu hình nhiều lớp.
  - Định dạng canonical; adapter `openai_compatible`, rồi `anthropic` và `gemini`.
  - Model Registry v0.
  - Agent Core với đầy đủ điều kiện dừng.
  - Context Manager v0 (các tầng, cắt output, đọc `AGENTS.md`).
  - Execution Engine v0 (process, đường dẫn, checkpoint).
  - Tool lõi in-process: `operating_system`, `search`, `shell`, `git` (đọc).
  - Permission Gate với các chế độ `plan` / `ask` / `auto`.
  - Evaluation v0 (gate `command` + `scope`).
  - Budget manager.
  - HTTP API v0. Chưa làm CLI (ADR-022).
  - Chỉ chạy trên Windows.
- **Phụ thuộc:** Phase 1.
- **Đầu ra:** agent cấp 0 chạy được trên eval v0.
- **Điều kiện chuyển phase:**
  - Tỷ lệ thành công không thấp hơn baseline mini-swe-agent khi dùng cùng model.
  - False completion rate = 0 trên eval v0.
  - Không có thao tác ghi ra ngoài phạm vi trong bộ test bảo mật.
  - Resume hoạt động.

## Phase 3 — Tool System & Skills

- **Mục tiêu:** mở rộng được bằng plugin mà không phải sửa lõi.
- **Tính năng:**
  - Plugin loader và validate manifest.
  - Giao thức khám phá (ADR-005).
  - Runtime MCP.
  - Bộ conformance cho plugin và test chọn tool.
  - Skills loader cùng 3–5 skill đầu tiên.
  - Hook Bus.
  - Tool group `build_test`.
- **Phụ thuộc:** Phase 2.
- **Đầu ra:** ít nhất một tool group phát triển bên ngoài repo lõi (ví dụ viết bằng C# qua MCP) được nạp mà không sửa lõi.
- **Điều kiện chuyển phase:**
  - Độ chính xác chọn tool đạt ngưỡng được đặt sau baseline.
  - Tỷ lệ cache hit không giảm khi bật khám phá tool.

## Phase 4 — Coding Workflow

- **Mục tiêu:** làm tốt các tác vụ nhiều file và kéo dài.
- **Tính năng:**
  - Artifact Requirements, Plan và TaskGraph.
  - Workflow `small_task` (một agent, cấp 0).
  - Chốt định dạng `edit` (OQ-06).
  - Hiểu repo lớn (OQ-07, `code_intel`).
  - Nén context.
  - Hoàn tác qua checkpoint.
- **Phụ thuộc:** Phase 3.
- **Đầu ra:** cải thiện đo được trên nhóm task nhiều file và task dài.
- **Điều kiện chuyển phase:**
  - Không mất mục tiêu sau khi nén context, kiểm tra bằng các task dài trong eval.

## Phase 5 — Testing & Self-Correction

- **Mục tiêu:** tự sửa lỗi hiệu quả và biết lúc dừng.
- **Tính năng:**
  - Baseline gate và regression gate.
  - Failure memory.
  - Phát hiện không tiến triển.
  - Chọn test liên quan.
  - Xử lý test flaky.
  - Luồng escalate rõ ràng.
- **Phụ thuộc:** Phase 4.
- **Điều kiện chuyển phase:**
  - Regression rate và tỷ lệ "lặp lại cách sửa đã thất bại" giảm so với Phase 4.

## Phase 6 — Multi-Agent & Advanced Capabilities

- **6a:**
  - `delegate` + `await_jobs`.
  - Worktree.
  - Hợp đồng job.
  - Chạy song song có tập file sở hữu.
- **6b:**
  - Team plugin (`analysis`, `code`, `test`, `review`).
  - PM và quyết định cấp điều phối.
  - Workflow `large_project`.
  - Model routing dựa trên registry.
- **Phụ thuộc:** Phase 5.
- **Điều kiện chuyển phase:**
  - Trên nhóm task song song hoá được, cấp 1 hoặc 2 thắng cấp 0 về tỷ lệ thành công hoặc thời gian, với chi phí chấp nhận được.
  - Không có conflict nào không được xử lý.

## Phase 7 — Benchmark & Optimization

- Chạy Terminal-Bench 2.0 qua Harbor (tham khảo).
- Mở rộng eval nội bộ lên v1.
- Tối ưu cache và chi phí.
- Hiệu chỉnh Model Registry.
- Quyết định OQ-20.

## Dự trù, chưa xếp phase `[THỐNG NHẤT · ADR-022]`

- CLI: một client nữa của Runtime API, dùng lại tập thao tác ở `agent-runtime.md` §5.
- Hỗ trợ đa nền tảng: Linux, macOS, WSL2, hiện thực trong `platforms/posix/`.
- Hiện chỉ giữ thư mục dự trù có README cảnh báo. Muốn đưa vào phase nào thì cần một ADR mới.

## Milestones

| Mã | Nội dung | Kết thúc phase |
|---|---|---|
| M1 | Kiến trúc v1 và baseline | P1 |
| M2 | Agent đơn MVP | P2 |
| M3 | Hệ sinh thái plugin | P3 |
| M4 | Tác vụ dài và nhiều file | P4 |
| M5 | Tự sửa lỗi có kiểm soát | P5 |
| M6 | Đa tác nhân | P6 |
| M7 | Báo cáo benchmark và tối ưu | P7 |