# Task Breakdown

> Draft 0.1 · 2026-11-28 · Chi tiết cho Phase 1–2; Phase 3 ở mức thô. Các phase sau sẽ được phân rã khi tới gần.
> Bản chi tiết hoá thành Step cho mọi phase, kèm ánh xạ task → Step: [docs/dev/](../dev/README.md) (xem DEPENDENCIES.md §6).
> Từ 2026-11-30, thứ tự xây theo giai đoạn A–E (ADR-036, [roadmap](roadmap.md)); các bảng Phase dưới đây chỉ còn dùng để ánh xạ task → Step.

## Phase 1

| ID | Công việc | Phụ thuộc | Đầu ra |
|---|---|---|---|
| P1-01 | Rà soát tính nhất quán của bộ tài liệu; sửa hoặc ghi nhận mâu thuẫn | — | Tài liệu đã sửa; mâu thuẫn còn lại được ghi nhận |
| P1-02 | Chủ dự án trả lời OQ-01..05; chốt ADR-005 và ADR-010 | — | Cập nhật ADR và OQ |
| P1-03 | Nghiên cứu T1: agent loop của Codex core, OpenHands SDK, pi, mini-swe-agent | — | Cập nhật `agent-core.md`, `agent-runtime.md` |
| P1-04 | Nghiên cứu T3: tool interface và định dạng edit | — | Đề xuất cho OQ-06 |
| P1-05 | Nghiên cứu T4: context và repo lớn | — | Đề xuất cho OQ-07 |
| P1-06 | Nghiên cứu T6: bảo mật và sandbox theo OQ-04 | P1-02 | Cập nhật `security.md` |
| P1-07 | Nghiên cứu T7: thử khả năng gọi tool của các model dự kiến (gồm vLLM nếu dùng) | P1-02 | Model Registry v0 (dữ liệu) |
| P1-08 | Xây eval v0: 20–30 task từ repo nội bộ theo stack ở OQ-05, theo format Harbor | P1-02, P1-12 | Bộ task + tài liệu mô tả |
| P1-09 | Chạy baseline: mini-swe-agent với 2 model trên eval v0, mỗi cấu hình ≥3 lần | P1-08 | Báo cáo baseline |
| P1-10 | Review `contracts.md`; chốt OQ-08 và OQ-09 (OQ-09 đã chốt bằng ADR-031) | P1-03 | `contracts.md` v1 |
| P1-11 | Đặt ngưỡng cho điều kiện chuyển phase dựa trên baseline | P1-09 | Cập nhật `roadmap.md` |
| P1-12 | Nghiên cứu T2: cách đo tác động của mỗi thay đổi; format task và cách chạy của Harbor, Terminal-Bench 2.0 | — | Đề xuất format và quy trình chạy cho eval v0 |

## Phase 2

| ID | Công việc | Phụ thuộc | Điều kiện hoàn thành |
|---|---|---|---|
| P2-01 | Khung project Python (cấu trúc package, công cụ test/lint) — dependency chọn theo ADR-019. Giữ nguyên các thư mục dự trù `python/interfaces/cli/`, `python/platforms/posix/` (ADR-022) | P1 hoàn tất | Có ghi chú lý do cho mỗi dependency; thư mục dự trù chỉ chứa README cảnh báo |
| P2-02 | Event log + event schema v1 + replay | P2-01 | Test replay pass |
| P2-03 | Cấu hình nhiều lớp | P2-01 | Unit test thứ tự ưu tiên |
| P2-04 | Định dạng canonical + adapter `openai_compatible` | P2-01 | Test record/replay |
| P2-05 | Adapter `anthropic`, `gemini` | P2-04 | Như trên; test ổn định cache |
| P2-06 | Model Registry v0 | P2-03, P1-07 | Resolve theo selector |
| P2-07 | Agent Core + điều kiện dừng + provider giả | P2-02, P2-04 | Scripted-agent tests |
| P2-08 | Context Manager v0 (các tầng, cắt output, đọc `AGENTS.md`) | P2-07 | Test các tầng, cắt output và nạp `AGENTS.md` |
| P2-09 | Execution Engine v0 (process, đường dẫn, checkpoint) + `platforms/windows/` | P2-01, OQ-04 | Integration test trên Windows |
| P2-10 | Tool cơ bản dạng plugin đi kèm (fs, search, shell, git đọc); lõi không chứa code tool (ADR-037) | P2-09 | Conformance test |
| P2-11 | Permission Gate v0 | P2-10 | Bộ test bảo mật |
| P2-12 | Evaluation v0 (`command`, `scope`) | P2-09 | Không bao giờ ra `pass` khi thiếu evidence |
| P2-13 | Budget manager | P2-07 | Test hết ngân sách |
| P2-14 | HTTP API v0 (submit, stream event, approve, cancel, resume). Không làm CLI (ADR-022) | P2-07, P2-11, OQ-25 | Test tự động cho từng endpoint + smoke test thủ công |
| P2-15 | Chạy eval v0 và so sánh với baseline | Tất cả task trên | Báo cáo M2 |

```mermaid
flowchart LR
  P2-01 --> P2-02 & P2-03 & P2-04 & P2-09
  P2-04 --> P2-05
  P2-03 --> P2-06
  P2-02 --> P2-07
  P2-04 --> P2-07
  P2-07 --> P2-08 & P2-13
  P2-09 --> P2-10 --> P2-11
  P2-09 --> P2-12
  P2-07 --> P2-14
  P2-11 --> P2-14
  P2-05 & P2-06 & P2-08 & P2-12 & P2-13 & P2-14 --> P2-15
```

## Phase 3 (mức thô)

- P3-01: Plugin loader + validate manifest
- P3-02: Meta-tool khám phá + `tool_search`
- P3-03: Runtime MCP (stdio)
- P3-04: Bộ conformance cho plugin
- P3-05: Test chọn tool
- P3-06: Skills loader + 3–5 skill đầu tiên (rút ra từ các lỗi quan sát được ở P2-15)
- P3-07: Hook Bus
- P3-08: Tool group `build_test`
- P3-09: Tool group mẫu viết ngoài repo lõi (ví dụ C# qua MCP) để kiểm chứng tính độc lập
- P3-10: Nghiên cứu T9: ranh giới skills / MCP / hooks / plugin; đề xuất cho OQ-15. Làm trước P3-01, P3-06 và P3-07