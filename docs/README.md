# Shiro Harness — Tài liệu Planning Phase

> Phiên bản 0.1 (draft) · Cập nhật 2026-11-30 · Giai đoạn hiện tại: A — Lõi tối thiểu (ADR-036)

Shiro Harness (gọi tắt là Shiro, ADR-033) là một Autonomous Coding Agent dùng nội bộ, dùng được nhiều model provider (Claude, GPT, Gemini, model tự host qua vLLM…). Giai đoạn hiện tại chạy trên Windows và giao tiếp qua HTTP API; CLI và hỗ trợ đa nền tảng có trong khung dài hạn nhưng chưa triển khai (ADR-022). Trọng tâm của dự án là **harness**: vòng lặp agent, tool, context, điều phối, kiểm chứng và bảo mật. Dự án không huấn luyện model.

## Quy ước trạng thái

| Nhãn | Ý nghĩa |
|---|---|
| `[THỐNG NHẤT]` | Chủ dự án đã xác nhận. Chỉ thay đổi bằng một ADR mới. |
| `[ĐỀ XUẤT]` | Khuyến nghị kiến trúc, đang chờ xác nhận. Không được coi là đã chốt. |
| `[CHƯA QUYẾT]` | Còn bỏ ngỏ, có ID trong `open-questions.md`. |

- Quyết định nằm ở `design/decisions.md` (ADR-xxx).
- Câu hỏi mở nằm ở `open-questions.md` (OQ-xx).
- Tài liệu thành phần chỉ tham chiếu ID, không chép lại nội dung.

## Cấu trúc

```
docs/
├── README.md                       # Chỉ mục, quy ước, thuật ngữ
├── open-questions.md               # Sổ đăng ký vấn đề chưa quyết định
├── architecture/
│   ├── overview.md                 # Kiến trúc tổng thể, ranh giới thành phần
│   ├── agent-core.md               # AgentSpec, vòng lặp, điều kiện dừng
│   ├── agent-runtime.md            # Session, job, event log, plugin loader, scheduler
│   ├── model-provider.md           # Adapter, model registry, routing, caching
│   ├── context-and-memory.md       # Lắp ráp context, nén, memory
│   ├── planning-engine.md          # Artifact kế hoạch, task DAG, workflow engine
│   ├── tool-system.md              # Tool plugin, giao thức khám phá, danh mục tool
│   ├── skills-system.md            # Phân tầng năng lực, danh mục skill
│   ├── execution-engine.md         # Process, workspace, worktree, checkpoint
│   ├── multi-agent.md              # PM, team, worker, delegate
│   ├── evaluation-engine.md        # Kiểm chứng khi chạy, bằng chứng, dừng
│   └── security.md                 # Quyền, phê duyệt, secrets, sandbox
├── design/
│   ├── decisions.md                # ADR log
│   ├── contracts.md                # Schema và interface
│   └── lifecycle-and-data-flow.md  # State machine, sequence, luồng dữ liệu
├── dev/                            # Kế hoạch phát triển chi tiết theo Step
│   ├── README.md                   # Cách dùng, quy ước trạng thái và phân loại
│   ├── DEVELOPMENT_PLAN.md         # Hiện trạng dự án + toàn bộ Step theo thứ tự
│   ├── PHASES.md                   # 7 phase, điều kiện chuyển phase, milestone
│   ├── DEPENDENCIES.md             # Phụ thuộc, OQ ↔ Step, đường găng, sơ đồ
│   ├── PROGRESS.md                 # Trạng thái từng Step
│   ├── ISSUES.md                   # Vấn đề phát hiện và đề xuất
│   └── steps/                      # Một file cho mỗi Step
├── planning/
│   ├── roadmap.md                  # Phase, milestone, điều kiện chuyển phase
│   └── task-breakdown.md           # Phân rã công việc Phase 1–3
├── research/
│   ├── landscape.md                # Thị trường 11/2026, kế hoạch nghiên cứu T1–T10
│   ├── reference-systems.md        # Ghi chú từng hệ thống, bằng chứng tham khảo
│   ├── dsh-comparison.md           # So sánh với DeepSeek Harness (ADR-034)
│   └── opencode-comparison.md      # So sánh với OpenCode (ADR-038)
└── testing/
    ├── strategy.md                 # Kiểm thử chính codebase Shiro
    └── benchmark-and-metrics.md    # Benchmark, eval nội bộ, chỉ số
```

## Thứ tự đọc

1. `architecture/overview.md`
2. `design/decisions.md`
3. `design/contracts.md`
4. `design/lifecycle-and-data-flow.md`
5. Tài liệu thành phần, theo nhu cầu
6. `planning/roadmap.md`
7. `open-questions.md`
8. `dev/README.md` — khi bắt đầu triển khai

## Thuật ngữ

| Thuật ngữ | Định nghĩa trong dự án |
|---|---|
| Harness | Toàn bộ phần mềm bao quanh model: vòng lặp, tool, context, quyền, điều phối. |
| Kernel (lõi) | Phần nhỏ và ổn định: Agent Core, Runtime, Execution Engine, Permission Gate và các registry. Không chứa logic nghiệp vụ của tool hay team. |
| Agent | Một vòng lặp model + tool chạy theo một `AgentSpec`. |
| Team | Plugin định nghĩa các vai trò (manager, worker) và cách làm việc. |
| Job | Đơn vị công việc giao cho đúng một agent, có hợp đồng vào/ra. |
| Tool group | Plugin chứa nhiều tool liên quan, ví dụ `operating_system`. |
| Tool | Một hành động thực thi được, có schema tham số và khai báo hiệu ứng (effects). |
| Skill | Gói tri thức/quy trình (Markdown + tài nguyên), nạp khi cần. Skill không tự thực thi. |
| Workflow | Định nghĩa khai báo gồm các stage, team phụ trách và điều kiện chuyển stage. |
| Artifact | File do agent tạo để chia sẻ trạng thái: requirements, plan, task graph, log. |
| Evidence | Bằng chứng thực thi (lệnh, exit code, output) dùng để kết luận hoàn thành. |

## Quy tắc cập nhật

- Khi thay đổi quyết định: cập nhật ADR trước, rồi mới sửa tài liệu thành phần.
- Khi một câu hỏi được trả lời: đóng OQ và tạo ADR tương ứng.
- Không chép nội dung giữa các file; dùng liên kết.