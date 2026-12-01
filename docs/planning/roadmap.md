# Roadmap

> Draft 0.2 · 2026-11-30
> Thứ tự xây theo 5 giai đoạn A–E `[THỐNG NHẤT · ADR-036]`. Kiến trúc plugin theo ADR-035. Nội dung và điều kiện kết thúc giai đoạn là `[ĐỀ XUẤT]`.
> Ngưỡng định lượng đặt sau khi có số liệu baseline (Step 012, giai đoạn D); không đặt trước.
> Kế hoạch thực thi chi tiết theo Step và tiến độ: [docs/dev/](../dev/README.md).

## Nguyên tắc

- Xây một hệ thống nhỏ chạy được trước, rồi mở rộng: bắt đầu từ vòng lặp agent, vài tool cơ bản và quản lý context.
- Gần như mọi thứ là plugin; lõi nhỏ cố định, gồm cả Permission Gate (ADR-035).
- An toàn tối thiểu có từ giai đoạn đầu; quyền đầy đủ, sandbox và eval thêm khi cần độ tin cậy cao hơn.
- Agent đơn phải tốt trước khi làm đa tác nhân, vì mỗi worker bản chất là một agent đơn.
- Có số đo từ sớm: smoke eval cuối giai đoạn A, eval đầy đủ ở giai đoạn D.

```mermaid
flowchart LR
  A[A Lõi tối thiểu] --> B[B Plugin hoá và nhóm công việc]
  B --> C[C Độ tin cậy]
  C --> D[D Evals]
  D --> E[E Nâng cao]
  R[(Nghiên cứu theo nhu cầu)] -.-> A & B & C & D & E
```

Phase P1–P7 của bản 0.1 được giữ làm "khối" chức năng để nhóm Step; khối P3–P7 phần lớn nằm trong giai đoạn E.

## Giai đoạn A — Lõi tối thiểu

- **Mục tiêu:** một agent đơn sửa được code thật trên Windows bằng các tool có sẵn, với an toàn tối thiểu. Tool có sẵn vẫn là plugin tool; lõi không chứa code của tool nào (ADR-037). HTTP API chỉ là lớp kết nối giữa backend và giao diện.
- **Tính năng:**
  - Vòng lặp agent với điều kiện dừng và ngân sách tối thiểu (số lượt, token).
  - Event log JSONL; cấu hình `~/.shiro/config.json`, key trong `secrets.json`.
  - Plugin provider làm trước (ADR-039): Claude (`anthropic`) và `openai_compatible`, mỗi provider một key; provider giả để test; Model Registry v0. Mốc: gọi được Claude thật qua plugin trước khi làm Agent Core.
  - Plugin loader v0: nạp plugin đi kèm từ `python/plugins/` theo manifest, bật, tắt bằng cấu hình (Step 095).
  - Tool cơ bản dạng plugin: file (đọc, ghi, sửa), tìm kiếm, git đọc, `shell.run` (PowerShell 5.1); `finish` và `ask_user` cũng là plugin (`tool-group:agent`).
  - Context Manager v0: các tầng, cắt output lớn, đọc `AGENTS.md`.
  - An toàn tối thiểu: chỉ trong workspace, hỏi trước khi chạy lệnh hay ghi file, bỏ qua file bí mật, che secret, HTTP API có token.
  - HTTP API rút gọn để giao diện kết nối với backend: gửi việc, stream event, phê duyệt, gửi tin cho job đang chạy.
- **Điều kiện kết thúc (Step 042):**
  - Agent dùng tool sửa được một bug trong repo Python mẫu bằng model thật; người dùng gửi việc, theo dõi và phê duyệt từ giao diện.
  - Smoke eval 5–10 task có kết quả ghi lại.
  - Không có thao tác ghi nào ra ngoài workspace trong test e2e.
  - Lõi không chứa code tool: mọi tool nạp từ `python/plugins/` qua loader; test phân lớp của Step 095 pass.

## Giai đoạn B — Plugin hoá và nhóm công việc

- **Mục tiêu:** mở rộng bằng plugin mà không sửa lõi; nhóm công việc bật, tắt được.
- **Tính năng:**
  - Plugin loader đầy đủ (manifest, `shiro_api`, tin cậy thư mục, bật/tắt), bộ conformance.
  - Provider `gemini` dạng plugin; giao thức khám phá tool.
  - Hook Bus; skills loader.
  - Team `code`, `test`, `analysis` dạng plugin; `delegate` một cấp, chạy tuần tự.
  - Tool group `build_test`; process nền.
- **Điều kiện kết thúc (Step 094):**
  - Tắt một team hay một tool group bằng cấu hình, không sửa code.
  - Một tool group viết ở thư mục riêng được nạp mà không sửa lõi.
  - Bộ conformance pass cho mọi plugin đi kèm.

## Giai đoạn C — Độ tin cậy: quyền và resume

- **Mục tiêu:** chạy được ở chế độ tự chủ có kiểm soát.
- **Tính năng:**
  - Permission Gate đầy đủ: chế độ `plan` / `ask` / `auto`, luật, phân loại `destructive`, hỏi lại khi lệnh nhắc tới file bí mật.
  - Resume sau crash; sandbox giai đoạn 1 (xin phép + Job Object, ADR-026).
  - Bộ test bảo mật.
- **Điều kiện kết thúc (Step 043):**
  - Không có thao tác ghi ra ngoài phạm vi trong bộ test bảo mật.
  - Chế độ `plan` không ghi được gì.
  - Resume hoạt động.

## Giai đoạn D — Evals

- **Mục tiêu:** đo được chất lượng và so được với baseline.
- **Tính năng:**
  - Phương pháp eval, bộ task eval v0 (20–30 task), baseline mini-swe-agent, ngưỡng.
  - Eval runner, chỉ số; Evaluation Engine (gate `command`, `scope`).
  - Nghiên cứu cần số đo: định dạng `edit` (OQ-06), gọi tool theo provider; chế độ gọi tool bằng văn bản.
  - contracts v1 đối chiếu với code đã có; tài liệu v1.
- **Điều kiện kết thúc (Step 045, M2):**
  - Tỷ lệ thành công không thấp hơn baseline mini-swe-agent khi dùng cùng model.
  - False completion rate = 0 trên eval v0.

## Giai đoạn E — Nâng cao

Các khối của bản 0.1, mỗi khối kết thúc bằng một mốc:

- **Khối P3 (Step 057, M3):** runtime MCP, tool group mẫu ngoài repo qua MCP, tool `package`, test chọn tool. Điều kiện: độ chính xác chọn tool đạt ngưỡng; cache hit không giảm khi bật khám phá tool.
- **Khối P4 (Step 064, M4):** artifact Requirements, Plan, TaskGraph; workflow `small_task`; chốt định dạng `edit`; `code_intel`; nén context; hoàn tác qua checkpoint. Điều kiện: không mất mục tiêu sau khi nén context.
- **Khối P5 (Step 071, M5):** baseline gate, regression gate, failure memory, phát hiện không tiến triển, chọn test, escalate. Điều kiện: regression rate và tỷ lệ lặp lại cách sửa đã thất bại giảm so với M4.
- **Khối P6 (Step 083, M6):** `delegate` đầy đủ, worktree, chạy song song, merge, PM, workflow `large_project`, model routing, plugin provider nhiều key (ADR-039), tool web, database, browser. Điều kiện: cấp 1 hoặc 2 thắng cấp 0 trên nhóm task song song hoá được, với chi phí chấp nhận được; không có conflict nào không được xử lý.
- **Khối P7 (Step 091, M7):** eval v1, Terminal-Bench 2.0 (tham khảo), tối ưu cache và chi phí, sandbox nâng cấp, memory dài hạn, quyết định OQ-20, tài liệu và phát hành v1.0.

## Dự trù, chưa xếp giai đoạn `[THỐNG NHẤT · ADR-022]`

- CLI: một client nữa của Runtime API, dùng lại tập thao tác ở `agent-runtime.md` §5.
- Hỗ trợ đa nền tảng: Linux, macOS, WSL2, hiện thực trong `platforms/posix/`.
- Hiện chỉ giữ thư mục dự trù có README cảnh báo. Muốn đưa vào giai đoạn nào thì cần một ADR mới.

## Milestones

| Mã | Nội dung | Step |
|---|---|---|
| A | Lõi tối thiểu chạy được, smoke eval | 042 |
| B | Plugin và nhóm công việc bật/tắt được | 094 |
| C | Quyền đầy đủ, resume, bộ test bảo mật | 043 |
| M1 | Tài liệu và contracts v1 sau nghiên cứu | 013 |
| M2 | Agent đơn đạt baseline | 045 |
| M3 | Hệ sinh thái plugin (MCP, chọn tool) | 057 |
| M4 | Tác vụ dài và nhiều file | 064 |
| M5 | Tự sửa lỗi có kiểm soát | 071 |
| M6 | Đa tác nhân | 083 |
| M7 | Báo cáo benchmark, tối ưu, phát hành | 091 |
