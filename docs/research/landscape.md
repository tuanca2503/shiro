# Khảo sát thị trường Coding Agent (11/2026)

> Tổng hợp ngày 2026-11-28. Trạng thái và số liệu có thể đã thay đổi; cần kiểm tra lại trước khi dùng làm căn cứ quyết định.

## 1. Thay đổi đáng chú ý trong 2026

- **Google:** Gemini CLI được chuyển sang Antigravity CLI (`agy`, viết bằng Go, đóng nguồn). Gói cá nhân mất quyền dùng Gemini CLI từ 18/6/2026; bản dùng API key trả phí vẫn được duy trì.
- **Roo Code:** dừng từ 15/5/2026, repo đã archive. Dòng kế thừa: Zoo Code, Cline, Kilo Code.
- **Continue:** repo chính chuyển sang chỉ đọc sau bản 2.0.0. Hướng mới là AI Checks: agent viết bằng markdown, chạy như status check trên PR.
- **Aider:** gần như ngừng phát triển; bản cuối 0.86.2 (2/2026).
- **GitHub:** Copilot coding agent đổi tên thành Copilot cloud agent.
- **Cursor:** Composer 2 dựng trên Kimi K2.5, huấn luyện RL ngay trong harness của Cursor. Theo Latent Space wiki, SpaceX mua Cursor (8/2026) và OpenAI chấm dứt cung cấp model trực tiếp (ngày ngắt đề xuất 12/11/2026). Đây là ví dụ thực tế về rủi ro phụ thuộc vào một provider.
- **Chuẩn mở:**
  - AAIF (Linux Foundation) quản lý MCP, goose và AGENTS.md.
  - Agent Skills (SKILL.md) được nhiều agent hỗ trợ.
  - ACP chuẩn hoá giao tiếp giữa editor và agent.
- **Học thuật:** harness đã trở thành đối tượng nghiên cứu, ví dụ nghiên cứu mã nguồn 11 coding agent production.

## 2. Phân nhóm và mức ưu tiên

P0 = đọc sâu · P1 = đọc theo chủ đề · P2 = chỉ tham khảo ý tưởng

| Hệ thống | Nhóm | Mã nguồn | License | Trạng thái | Ưu tiên | Giá trị tham khảo |
|---|---|---|---|---|---|---|
| Claude Code | Harness của lab | Đóng (docs) | — | Active | P0 | Phân tầng CLAUDE.md/skills/MCP/subagent/hooks; nạp lười |
| OpenAI Codex CLI | Harness của lab | Mở, Rust | Apache-2.0 | Active | P0 | Codex core; App Server JSON-RPC |
| Antigravity CLI | Harness của lab | Đóng, Go | — | Active | P2 | — |
| Gemini CLI | Harness của lab (legacy) | Mở, TS | Apache-2.0 | Duy trì hạn chế | P2 | Đọc source nếu cần |
| Cursor | IDE thương mại | Đóng | — | Active | P2 | Huấn luyện model trong chính harness; chạy song song bằng worktree |
| Copilot cloud agent | Cloud, bất đồng bộ | Đóng | — | Active | P1 | Mô hình bảo mật: Actions, nhánh riêng, duyệt trước khi chạy CI |
| OpenHands Software Agent SDK | SDK mở | Mở, Python | MIT | Active | P0 | Tái kiến trúc V0 → V1; event-sourcing |
| Cline SDK/CLI | SDK mở | Mở, TS | Apache-2.0 | Active | P1 | Agent teams, subagents |
| pi (pi-mono) | Tối giản | Mở, TS | MIT | Active | P0 | Lõi nhỏ; tính năng nằm trong extension |
| mini-swe-agent | Nghiên cứu / baseline | Mở, Python | Cần kiểm tra | Active | P0 | Chỉ dùng bash; chạy được với mọi model |
| SWE-agent | Nghiên cứu | Mở, Python | Cần kiểm tra | Duy trì | P1 | Khái niệm ACI |
| OpenCode | Người dùng cuối | Mở, TS | MIT | Active | P0 | Client/server; hai agent build và plan |
| Goose | Người dùng cuối | Mở | Cần kiểm tra | Thuộc AAIF | P1 | Local-first, MCP |
| Aider | Người dùng cuối | Mở, Python | Apache-2.0 | Gần như dừng | P1 | Repo map |
| Kilo Code | IDE extension | Mở | MIT | Active | P2 | — |
| Kiro | Spec-driven | Đóng | — | Active | P1 | Quy trình requirements → design → tasks; hooks |
| Continue | Quality gate | Mở | Apache-2.0 | Repo chỉ đọc | P1 | AI Checks |
| Jules, Codex Cloud, Devin, Roomote | Cloud, bất đồng bộ | Đóng | — | — | P2 | Luồng issue → PR |

## 3. Kế hoạch nghiên cứu theo chủ đề

| # | Chủ đề | Câu hỏi then chốt | Đối tượng chính | OQ liên quan | Cần trước |
|---|---|---|---|---|---|
| T1 | Agent loop và state | Cấu trúc vòng lặp, điều kiện dừng, lưu trạng thái, resume | Codex core, OpenHands SDK, pi, mini-swe-agent | OQ-08 | P2 |
| T2 | Đánh giá | Đo tác động của mỗi thay đổi | Harbor, Terminal-Bench 2.0 | OQ-05 | P2 |
| T3 | Tool interface và cách sửa code | Bash-only hay tool có cấu trúc; định dạng edit | Codex, OpenHands, Aider, SWE-agent | OQ-06 | P2 |
| T4 | Context và repo lớn | Repo map, LSP, index; cách nén | Aider, Claude Code, Codex, OpenHands, OpenCode | OQ-07 | P4 |
| T5 | Verification | Bằng chứng; chống lặp; khi nào dừng | Terminal-Bench (phân loại lỗi), Continue, Copilot | OQ-12 | P5 |
| T6 | Bảo mật và sandbox | Quyền, phê duyệt, cô lập | Codex, Copilot, Claude Code, OpenHands | OQ-04 | P2 |
| T7 | Provider và routing | Trừu tượng hoá; open-weight; routing | OpenCode, pi-ai, mini-swe-agent | OQ-01, OQ-16 | P2 |
| T8 | Planning và tác vụ dài | Spec, plan mode, task tracker | Kiro, OpenCode, OpenHands | — | P4 |
| T9 | Extension | Ranh giới skills/MCP/hooks/plugin | Claude Code, Agent Skills, Goose, Cline SDK | OQ-15 | P3 |
| T10 | Multi-agent | Khi nào lợi ích lớn hơn chi phí | Claude Code, Cline, Cursor | OQ-14, OQ-23 | P6 |

## 4. Nguồn

- Claude Code — features: https://code.claude.com/docs/en/features-overview · hooks: https://code.claude.com/docs/en/hooks-guide
- Codex — agent loop: https://openai.com/index/unrolling-the-codex-agent-loop · App Server: https://openai.com/index/unlocking-the-codex-harness/
- Gemini CLI → Antigravity CLI: https://developers.googleblog.com/en/an-important-update-transitioning-gemini-cli-to-antigravity-cli/
- Copilot cloud agent: https://docs.github.com/en/copilot/concepts/agents/cloud-agent/about-cloud-agent
- Cursor — Composer 2: https://arxiv.org/html/2603.24477 · wiki: https://latent.space/wiki/cursor/
- OpenHands SDK: https://arxiv.org/abs/2511.03690 · https://github.com/OpenHands/software-agent-sdk
- Cline SDK: https://testingcatalog.com/cline-releases-open-source-agent-runtime-sdk-for-coding-agents/
- pi: https://github.com/badlogic/pi-mono · https://lucumr.pocoo.org/2026/1/31/pi.md
- mini-swe-agent: https://github.com/SWE-agent/mini-swe-agent · https://swebench.com/bash-only.html
- OpenCode và Aider: https://www.morphllm.com/comparisons/aider-vs-opencode · https://aider.chat/docs/repomap.html
- Roo Code: https://www.morphllm.com/roo-code
- Continue: https://blog.continue.dev/from-extension-to-mission-control · https://github.com/continuedev/continue
- Kiro: https://kiro.dev/blog/introducing-kiro/
- AAIF: https://www.linuxfoundation.org/press/linux-foundation-announces-the-formation-of-the-agentic-ai-foundation
- Agent Skills: https://agentskills.io/ · ACP: https://agentclientprotocol.com/
- Harness engineering (11 hệ thống): https://arxiv.org/abs/2609.00006