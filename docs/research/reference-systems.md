# Ghi chú hệ thống tham chiếu và bằng chứng

> 2026-11-28. Mỗi mục chỉ ghi những gì liên quan tới quyết định của Shiro. Không sao chép kiến trúc một cách máy móc.

## 1. Từng hệ thống

### Claude Code (docs)

- **Học:** mỗi cơ chế mở rộng có một vai trò riêng:
  - CLAUDE.md: context luôn có mặt.
  - Skills: nạp theo nhu cầu.
  - MCP: kết nối ra ngoài.
  - Subagent: cô lập context.
  - Hooks: tự động hoá.
- **Học:** chỉ nạp mô tả của skill lúc khởi động; schema MCP được hoãn tới khi dùng.
- **Học:** phân biệt subagent (ngắn hạn, cô lập, trả về bản tóm tắt) với agent teams (nhiều phiên dùng chung danh sách task).
- **Dùng cho:** ADR-005, ADR-016.

### OpenAI Codex (source, Apache-2.0)

- **Học:** "Codex core" vừa là thư viện vừa là runtime của một thread. Mọi bề mặt dùng chung harness qua App Server (JSON-RPC hai chiều).
- **Mượn:** tách lõi khỏi giao diện, để mở đường cho ACP/IDE (OQ-17).
- **Đọc ở T1, T3, T6:** vòng lặp, cách quản lý context window, sandbox, định dạng patch.

### OpenHands Software Agent SDK (MIT)

- **Học:**
  - Bản V0 nguyên khối, bắt buộc sandbox, gây ra nhiều vấn đề.
  - Bản V1 tách thành 4 package; lõi agent dùng được như một thư viện.
  - Báo cáo event-sourcing giúp giảm lỗi hệ thống với chi phí không đáng kể.
- **Dùng cho:** ADR-015.

### mini-swe-agent

- **Học:**
  - Chỉ dùng bash, không dùng giao diện tool-calling, nên chạy được với mọi model.
  - Bản thân tác giả SWE-agent nhận xét rằng phần lớn tool và giao diện đặc biệt không còn cần thiết khi model đủ mạnh.
- **Dùng cho:** baseline (ADR-018); chế độ `text` khi gọi tool.

### pi (MIT)

- **Học:** lõi nhỏ với bốn tool. Subagent, plan mode, permission gate, sandbox và MCP đều là extension.
- **Dùng cho:** nguyên tắc "lõi nhỏ, mọi thứ là plugin".

### OpenCode (MIT)

- **Học:** kiến trúc client/server; không gắn với provider nào. Bản v2 (nhánh `dev`, 2026-11): `plan` là một agent cấm sửa file ngoài thư mục plan của nó, không phải chế độ do một cổng quyền thực thi; agent mặc định cho phép mọi thứ.
- **Dùng cho:** chế độ `plan` trong `security.md`. So sánh chi tiết và đề xuất tiếp thu: [opencode-comparison.md](opencode-comparison.md).

### Aider (Apache-2.0, gần như dừng)

- **Học:** repo map dùng tree-sitter kết hợp xếp hạng mức liên quan.
- **Dùng cho:** ứng viên cho OQ-07.

### Cline SDK (Apache-2.0)

- **Học:** viết lại harness thành SDK độc lập; agent teams và subagents có sẵn trong SDK.
- **Lưu ý:** Cline tự công bố số liệu so sánh harness trên cùng model (55.1% so với 37.1% của OpenCode khi dùng kimi-k2.6). Đây là số chưa được kiểm chứng độc lập, nhưng cho thấy harness ảnh hưởng lớn tới kết quả.

### Kiro

- **Học:** quy trình spec gồm requirements.md → design.md → tasks.md; hook kích hoạt theo sự kiện file.
- **Dùng cho:** artifact trong `planning-engine.md`.

### Copilot cloud agent

- **Học:**
  - Chạy trong môi trường tạm thời trên GitHub Actions.
  - Chỉ push lên nhánh do agent tạo.
  - CI không chạy trên PR của agent khi chưa có người duyệt.
- **Dùng cho:** OQ-22.

### Continue AI Checks

- **Học:** mỗi check là một agent đơn mục đích viết bằng markdown, chạy như một status check.
- **Dùng cho:** ý tưởng gate `review` và các check tuỳ chỉnh.

## 2. Bằng chứng xuyên suốt

| Chủ đề | Bằng chứng | Dùng cho | Nguồn |
|---|---|---|---|
| Chi phí multi-agent | Agent dùng khoảng 4×, multi-agent khoảng 15× token so với chat. Tác vụ coding ít phần song song hoá được hơn research | ADR-011 | https://www.anthropic.com/engineering/multi-agent-research-system |
| Chỉ dẫn cho agent con | Chỉ dẫn ngắn, mơ hồ khiến agent con hiểu sai hoặc làm trùng việc. Mỗi agent con cần mục tiêu, định dạng đầu ra, hướng dẫn dùng tool, ranh giới | ADR-012 | như trên |
| Mâu thuẫn giữa các agent | Các agent con chạy song song đưa ra quyết định ngầm mâu thuẫn | ADR-013 | https://cognition.ai/blog/dont-build-multi-agents |
| Coordinator–worker | 7/11 hệ thống production dùng mô hình này cho coding | ADR-009/010 | https://arxiv.org/abs/2609.00006 |
| Tìm tool theo nhu cầu | Định nghĩa tool từng chiếm tới 134K token; tìm theo nhu cầu giảm khoảng 85%; độ chính xác chọn tool tăng (Opus 4: 49% → 74%). Lợi ích thấp khi có dưới 10 tool; mỗi lần tìm thêm độ trễ | ADR-005 | https://www.anthropic.com/engineering/advanced-tool-use |
| Prompt cache | Thứ tự cache là tools → system → messages; sửa tool definition làm mất toàn bộ cache | ADR-005 | https://docs.claude.com/en/docs/build-with-claude/prompt-caching |
| Supply chain | LiteLLM 1.82.7/1.82.8 trên PyPI bị chèn mã đánh cắp credential (24/3/2026) | ADR-007, ADR-019 | https://github.com/BerriAI/litellm/issues/24518 |
| Benchmark | OpenAI ngừng báo cáo SWE-bench Verified vì nhiễm dữ liệu. Epoch AI đánh giá SWE-bench Pro là "Flawed" (audit ước tính ~30% task hỏng). Terminal-Bench 2.0 có 89 task, chạy bằng Harbor | ADR-018 | https://openai.com/index/why-we-no-longer-evaluate-swe-bench-verified/ · https://epoch.ai/benchmarks/swe-bench-pro/review · https://arxiv.org/abs/2601.11868 |

## 3. Cần đọc thêm

- https://arxiv.org/abs/2609.20804 — nghiên cứu thực nghiệm về thiết kế harness: thay đổi planning, action space và context management trên một vòng lặp cố định. Liên quan T1, T3, T4.
- https://arxiv.org/abs/2604.03515 — phân loại kiến trúc của 13 scaffold ở mức mã nguồn.