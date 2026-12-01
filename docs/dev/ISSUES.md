# Vấn đề phát hiện và đề xuất

> Cập nhật 2026-11-28. Ghi những điểm phát hiện khi đối chiếu kiến trúc, mã nguồn và môi trường trong lúc lập kế hoạch. Không mục nào ở đây thay đổi kiến trúc đã thống nhất. Mỗi đề xuất cần chủ dự án chấp nhận, hoặc được chốt bằng ADR ở Step ghi trong cột "Xử lý tại".

## Tóm tắt

| ID | Vấn đề | Mức độ | Xử lý tại | Trạng thái |
|---|---|---|---|---|
| [I-01](#i-01) | Eval theo Harbor/Terminal-Bench cần môi trường Linux, mâu thuẫn ADR-022 | Cao | Step 009, 085 | Mở |
| [I-02](#i-02) | Baseline mini-swe-agent chạy lệnh bash trên Windows | Trung bình | Step 009, 012 | Mở |
| [I-03](#i-03) | Khung project (P2-01) đã làm trước khi Phase 1 đóng | Thấp | Step 014 | Đã ghi nhận |
| [I-04](#i-04) | Thứ tự phụ thuộc khác planning/task-breakdown.md | Thấp | Step 013 | Đề xuất |
| [I-05](#i-05) | Thêm subpackage `python/contracts/` và quy tắc phân lớp import | Trung bình | Step 016 | Đề xuất |
| [I-06](#i-06) | Thư mục mới ngoài bố cục overview §10 | Thấp | Step 015, 016, 044 | Đề xuất |
| [I-07](#i-07) | Máy dev: git 2.17.1, chưa có ripgrep, pip 23.2 | Trung bình | Step 015, 029, 033 | Mở |
| [I-08](#i-08) | MCP SDK chính thức kéo nhiều dependency (ADR-019) | Trung bình | Step 046, 049 | Mở |
| [I-09](#i-09) | Nên dùng một stack HTTP cho cả server và client provider | Thấp | Step 003, 021 | Đề xuất |
| [I-10](#i-10) | Launcher server và công cụ dev có tham số dòng lệnh, dễ trượt thành CLI | Thấp | Step 040, 050 | Đề xuất |
| [I-11](#i-11) | "Chế độ tự động không sửa trực tiếp nhánh chính" chưa rõ với job cấp 0 | Trung bình | Step 063 | Mở |
| [I-12](#i-12) | Task eval chứa code nội bộ — nơi lưu | Trung bình | Step 011 | Đề xuất |
| [I-13](#i-13) | Chưa có ngưỡng định lượng cho điều kiện chuyển phase | Trung bình | Step 012 | Mở |
| [I-14](#i-14) | Chế độ gọi tool `text` chưa có trong roadmap Phase 2 | Thấp | Step 025 | Đề xuất |
| [I-15](#i-15) | Tên hook `session_end` khác tên event `session_ended` | Thấp | Step 010 | Đề xuất |
| [I-16](#i-16) | Ngôn ngữ của prompt vai trò chưa chốt | Thấp | Step 041 | Đề xuất |
| [I-17](#i-17) | `.venv` đang hỏng; phiên bản Python của dự án chưa thống nhất | Cao | Step 015 | Đã chốt (ADR-030) |
| [I-18](#i-18) | JSON Schema 2020-12 cần thư viện ngoài | Thấp | Step 016 | Đề xuất |
| [I-19](#i-19) | `api_key` trong danh sách provider: giá trị hay tham chiếu | Trung bình | Step 010, 018, 026 | Đã chốt (ADR-023, ADR-032) |
| [I-20](#i-20) | Bộ ba `base_url` + `model` + `api_key` chưa nói định dạng API của provider | Thấp | Step 010, 026 | Đã chốt (ADR-023) |
| [I-21](#i-21) | HTTP API không token: process do chính agent chạy có thể tự duyệt | Cao | Step 003, 007, 040, 043, 087 | Đã xử lý: bắt buộc token (ADR-024) |
| [I-22](#i-22) | "Bỏ qua file bí mật" không chặn được lệnh shell đọc file đó | Trung bình | Step 007, 017, 030, 033, 034, 043 | Đã chốt (ADR-023) |
| [I-23](#i-23) | Các bổ sung contract do Step đề xuất, cần chốt ở contracts v1 | Trung bình | Step 010 | Đề xuất |
| [I-24](#i-24) | Thời điểm quyết định OQ-20 lệch giữa open-questions và roadmap | Thấp | Step 089 | Đề xuất |
| [I-25](#i-25) | Tên tool `group.tool` có dấu chấm, có thể không hợp lệ với function calling của provider | Trung bình | Step 010, 020, 031 | Đề xuất |
| [I-26](#i-26) | Cấu hình của dự án (trong repo) không được đặt provider, `http` hay bỏ mẫu file bí mật | Cao | Step 018, 026 | Đã xử lý: bỏ lớp cấu hình trong repo (ADR-025) |
| [I-27](#i-27) | Phase 2 chưa có meta-tool nên model chỉ gọi được tool pinned | Trung bình | Step 031, 041, 048 | Đề xuất |

---

## I-01

**Eval theo Harbor/Terminal-Bench cần môi trường Linux, mâu thuẫn ADR-022**

- **Mô tả:** roadmap (Phase 7) và task-breakdown (P1-08) chọn format task của Harbor; Terminal-Bench 2.0 chạy qua Harbor. Theo hiểu biết hiện tại, các task này chạy trong môi trường container Linux. ADR-022 giới hạn Shiro ở Windows native.
- **Ảnh hưởng:** Step 009, 011, 012, 044, 085.
- **Phương án:** (a) runner riêng trên Windows, format task tương thích Harbor (mô tả, snapshot, test ẩn, metadata) — không chạy được Terminal-Bench; (b) dùng Windows container; (c) ADR mới mở phạm vi Linux chỉ cho mục đích eval.
- **Đề xuất:** Step 009 kiểm chứng giả định trên và chọn (a) cho eval nội bộ. Step 085 giữ `BLOCKED` cho tới khi có ADR chọn (b) hoặc (c).

## I-02

**Baseline mini-swe-agent chạy lệnh bash trên Windows**

- **Mô tả:** mini-swe-agent chỉ dùng bash. Trên Windows cần Git Bash hoặc môi trường khác, có thể làm so sánh với Shiro (PowerShell hoặc Git Bash theo OQ-04) không công bằng.
- **Ảnh hưởng:** Step 009, 012, 045.
- **Đề xuất:** chạy baseline trên cùng máy Windows qua Git Bash, ghi rõ trong báo cáo. Shiro mặc định dùng `powershell.exe` 5.1 (ADR-026), nên khi so sánh, báo cáo cả hai cấu hình của Shiro: profile `powershell` và profile `git_bash`.

## I-03

**Khung project (P2-01) đã làm trước khi Phase 1 đóng**

- **Mô tả:** theo roadmap, Phase 2 bắt đầu sau khi Phase 1 đạt điều kiện chuyển. Ngày 2026-11-28 chủ dự án yêu cầu dựng khung (commit ba6fac9).
- **Ảnh hưởng:** Step 014 (COMPLETED); các Step P2 khác vẫn chờ cổng Step 013.
- **Xử lý:** ghi nhận như ngoại lệ có chủ đích. Step 015 (CI) có thể làm sớm theo cùng cách nếu chủ dự án đồng ý.

## I-04

**Thứ tự phụ thuộc khác planning/task-breakdown.md**

- **Mô tả:** kế hoạch đặt Permission Gate trước Tool Registry (vì từ 2026-11-28 Registry là nơi duy nhất gọi Gate), Budget manager và Evaluation trước Agent Core (Core cần điều kiện dừng ngân sách và `finish` gọi `verify`), HTTP API sau resume.
- **Ảnh hưởng:** Step 027, 030, 035, 037, 040. Chi tiết: [DEPENDENCIES.md](DEPENDENCIES.md) §6.
- **Đề xuất:** cập nhật cột "Phụ thuộc" của task-breakdown P2 ở Step 013 (khi nâng tài liệu lên v1).

## I-05

**Thêm subpackage `python/contracts/` và quy tắc phân lớp import**

- **Mô tả:** contracts.md §12 nói chữ ký Python viết ở Phase 2 nhưng chưa nói đặt ở đâu. Nếu đặt kiểu dữ liệu trong package sở hữu (JobSpec ở runtime, ToolResult ở tools…) thì sẽ có vòng import: runtime gọi core, còn core cần kiểu của runtime; runtime ↔ planning cũng vậy.
- **Ảnh hưởng:** Step 016 và mọi Step viết code sau đó.
- **Đề xuất:** package trung lập `python/contracts/` (chỉ stdlib + thư viện JSON Schema) và quy tắc phân lớp: contracts → platforms, security → execution, providers → tools, context, evaluation, planning, skills → core → multi_agent → runtime → interfaces. Có test AST tự động. Ranh giới thành phần không đổi. Quy tắc "không import chéo giữa package cùng lớp" khiến một số Step đề xuất vị trí module riêng, ví dụ `python/execution/test_reports.py` (parser kết quả test dùng chung cho tools và evaluation), `python/tools/manifest.py`, `python/plugins/tool_group/skills/` (ADR-037), và Protocol `ToolCallInterceptor` trong contracts cho hook. Các vị trí này đều ghi `[ĐỀ XUẤT]` trong Step. Lưu ý: thứ tự lớp tự nó không chặn Core (L4) import Planning (L3), nên Step 016 thêm luật cấm riêng `core → planning` để thực thi agent-core §6. "Runtime không gọi model trực tiếp" không kiểm được bằng import (Runtime cần registry để tính chi phí), nên kiểm bằng review và test. Theo evaluation-engine §6, Evaluation dùng dữ liệu của Planning và Context (cùng lớp): dữ liệu đi qua kiểu trong contracts hoặc do Runtime nối. Quy tắc này còn thực thi ràng buộc đã có trong tài liệu: Agent Core không phụ thuộc Planning Engine hay Team Registry (agent-core §6), Runtime không gọi model trực tiếp (overview §4.2).

## I-06

**Thư mục mới ngoài bố cục overview §10**

- **Mô tả:** kế hoạch cần thêm: `python/bench/` (eval runner, test chọn tool), `python/scripts/` (kiểm tra, script nghiên cứu), `.github/workflows/`, `docs/guides/`, `python/runtime/defaults/` (cấu hình, agent và prompt mặc định), `python/plugins/tool_group/`, `python/plugins/skill/`, `python/plugins/team/`, `python/tests/{unit,integration,e2e,security,fixtures}/`.
- **Ảnh hưởng:** Step 015, 016, 041, 044, 047, 052, 076.
- **Đề xuất:** chấp nhận; mỗi Step tạo thư mục mới cập nhật overview §10 trong cùng thay đổi.

## I-07

**Máy dev: git 2.17.1, chưa có ripgrep, pip 23.2**

- **Mô tả:** kiểm tra ngày 2026-11-28: `git version 2.17.1.windows.2` (năm 2018, thiếu nhiều lệnh và tuỳ chọn mới); `rg` không có trên PATH; pip 23.2.1 đọc file requirements bằng code page Windows nếu không có dòng khai báo encoding. Máy là Windows 10 Home, nên không có Windows Sandbox và Hyper-V (ảnh hưởng Step 087).
- **Ảnh hưởng:** Step 029 (checkpoint), 033 (grep), 073 (worktree); mọi Step thêm dependency.
- **Đề xuất:** Step 029 đặt version git tối thiểu và kiểm lúc khởi động (khuyến nghị nâng Git for Windows trên máy dev); Step 033 có fallback Python cho grep; giữ dòng `# -*- coding: utf-8 -*-` ở đầu các file requirements.

## I-08

**MCP SDK chính thức kéo nhiều dependency**

- **Mô tả:** tool-system.md §6 ghi dùng "MCP Python SDK chính thức". Theo hiểu biết hiện tại, gói này kéo theo nhiều thư viện (pydantic, httpx, starlette, uvicorn…), trái tinh thần dependency tối thiểu của ADR-019. Danh sách cần kiểm chứng lúc làm.
- **Ảnh hưởng:** Step 046, 049.
- **Phương án:** (a) dùng SDK; (b) client JSON-RPC 2.0 qua stdio tự viết, chỉ gồm initialize, tools/list, tools/call.
- **Đề xuất:** Step 046 so sánh theo số gói kéo theo và tính năng cần; quyết định ghi bằng ADR.

## I-09

**Nên dùng một stack HTTP cho cả server và client provider**

- **Mô tả:** HTTP API (ADR-022) cần server async có SSE; adapter provider cần client async có SSE. Hai thư viện khác nhau làm tăng số dependency.
- **Ảnh hưởng:** Step 003, 021, 040.
- **Đề xuất:** Step 003 so sánh cả hai vai trò cùng lúc (ví dụ aiohttp có cả client và server, so với httpx + Starlette/uvicorn, so với stdlib asyncio).

## I-10

**Launcher server và công cụ dev có tham số dòng lệnh, dễ trượt thành CLI**

- **Mô tả:** `python -m shiro.interfaces.http --config …` và runner conformance có tham số dòng lệnh. Nếu thêm dần lệnh thao tác agent vào đây, chúng sẽ thành CLI trái ADR-022.
- **Ảnh hưởng:** Step 040, 050.
- **Đề xuất:** launcher chỉ nhận tham số khởi động server; công cụ dev chỉ phục vụ phát triển. Mọi thao tác agent đi qua HTTP API.

## I-11

**"Chế độ tự động không sửa trực tiếp nhánh chính" chưa rõ với job cấp 0**

- **Mô tả:** execution-engine.md §4.3 có câu "Ở chế độ tự động, không bao giờ sửa trực tiếp nhánh chính của người dùng". Job cấp 0 chạy trong cây làm việc chính, nên ở chế độ `auto` vẫn sửa file trên nhánh hiện tại (dù không commit).
- **Ảnh hưởng:** Step 029, 063, 073.
- **Phương án:** (a) cách hiểu "không commit, không push lên nhánh của người dùng"; (b) chế độ `auto` luôn chạy trong worktree riêng, nên cần đưa phần worktree lên trước Phase 6.
- **Đề xuất:** chốt cùng OQ-22 ở Step 063. Nếu chọn (b) thì thêm Step chèn sau Step 029.

## I-12

**Task eval chứa code nội bộ — nơi lưu**

- **Mô tả:** eval v0/v1 lấy task từ repo nội bộ không công khai (benchmark §4). Repo này có remote GitHub.
- **Ảnh hưởng:** Step 011, 044, 084.
- **Đề xuất:** lưu task ở repo riêng private, giữ tập held-out tách biệt; repo này chỉ chứa runner, format task và báo cáo tổng hợp không chứa code nội bộ.

## I-13

**Chưa có ngưỡng định lượng cho điều kiện chuyển phase**

- **Mô tả:** roadmap cố ý chưa đặt ngưỡng (chờ baseline). Nhiều tiêu chí nghiệm thu vì vậy phải tham chiếu "ngưỡng đặt ở Step 012".
- **Ảnh hưởng:** Step 045, 057, 064, 071, 083.
- **Xử lý:** Step 012 bắt buộc điền ngưỡng cho P2–P3 và dạng tương đối cho P4+; Step 013 kiểm điều này.

## I-14

**Chế độ gọi tool `text` chưa có trong roadmap Phase 2**

- **Mô tả:** model-provider.md §4.3 và §10 coi chế độ `text` là dự phòng cần thiết cho model tự host, nhưng roadmap P2 không liệt kê.
- **Ảnh hưởng:** Step 025.
- **Đề xuất:** đặt ở Phase 2 với phân loại Important. OQ-01 đã đóng (ADR-023): model local chỉ là một provider do người dùng chọn, nên chế độ `text` cần khi người dùng cấu hình provider local gọi tool yếu (theo kết quả T7, Step 008). Có thể ép JSON bằng structured output / guided decoding của vLLM.

## I-15

**Tên hook `session_end` khác tên event `session_ended`**

- **Mô tả:** agent-runtime.md §4.7 dùng hook `session_end`; contracts.md §9 dùng event `session_ended`.
- **Ảnh hưởng:** Step 010, 051.
- **Đề xuất:** thống nhất cách đặt tên ở contracts v1 (Step 010). Hook và event là hai khái niệm khác nhau nên có thể giữ cả hai, nhưng cần ghi rõ.

## I-16

**Ngôn ngữ của prompt vai trò chưa chốt**

- **Mô tả:** tài liệu viết bằng tiếng Việt; prompt cho model (L1) chưa có quy định.
- **Ảnh hưởng:** Step 041, 052, 076.
- **Đề xuất:** prompt viết tiếng Anh (model được tối ưu chủ yếu bằng tiếng Anh); quyết định ở Step 041, đo lại bằng smoke với model thật ở Step 042 và eval v0 ở Step 045 (eval runner là Step 044).

## I-17

**`.venv` đang hỏng; phiên bản Python của dự án chưa thống nhất**

- **Mô tả:** lúc lập kế hoạch (2026-11-28, khoảng 11:03), `.venv` chỉ còn `Scripts/python.exe` (mất `pyvenv.cfg`, `Lib`, `Include`), và `C:\Program Files\Python312` không còn `python.exe`. Có vẻ Python 3.12 vừa bị gỡ. Máy hiện có Python 3.14 và 3.15 (qua `py`). Bằng chứng của Step 014 (18 test pass) được ghi trước thời điểm này.
- **Ảnh hưởng:** mọi Step viết code; Step 015 (CI cần một version Python xác định).
- **Đề xuất:** chủ dự án dựng lại `.venv` bằng version Python sẽ dùng lâu dài, rồi chạy lại `pip install --require-hashes -r python/requirements-dev.txt` và `python -m pytest python`. Step 015 ghim cùng version đó cho CI và cập nhật `requires-python` trong pyproject nếu cần.
- **Kết quả (2026-11-28):** chủ dự án chọn Python 3.15 và dựng `python/.venv` bằng 3.15.2 (ADR-030). `python/pyproject.toml` có `requires-python = ">=3.15"`. Step 015 ghim 3.15 cho CI; dev requirements chưa được cài vào venv mới.

## I-18

**JSON Schema 2020-12 cần thư viện ngoài**

- **Mô tả:** contracts.md dùng JSON Schema 2020-12. Stdlib không có validator. `jsonschema` hỗ trợ 2020-12 nhưng kéo theo attrs, referencing, rpds-py (wheel biên dịch), jsonschema-specifications; `fastjsonschema` không kéo gói nào nhưng (theo hiểu biết hiện tại) không hỗ trợ 2020-12.
- **Ảnh hưởng:** Step 016, 031, 047.
- **Đề xuất:** dùng `jsonschema`, ghi lý do theo ADR-019, ghim hash; kiểm lại khả năng hỗ trợ 2020-12 của các lựa chọn lúc làm.

## I-19

**`api_key` trong danh sách provider: giá trị hay tham chiếu**

- **Mô tả:** ADR-023 (OQ-01) chốt cấu hình là danh sách provider gồm `base_url`, `model`, `api_key`. security.md §4.5 quy định key lấy từ env hoặc keychain, không lưu trong file cấu hình nằm trong repo.
- **Ảnh hưởng:** Step 010, 017, 018, 026.
- **Đề xuất:** trường `api_key` chỉ nhận tham chiếu (`env:NAME`, sau này `keychain:NAME`). Giá trị literal trong config dự án bị từ chối; trong config người dùng (`~/.shiro/`) cũng nên từ chối để tránh lộ qua backup hoặc chia sẻ file. Chốt ở contracts v1 (Step 010).
- **Kết quả (2026-11-28):** chủ dự án giữ nguyên đề xuất: mỗi provider một `api_key` dạng `env:NAME`; giá trị literal bị từ chối ở mọi lớp cấu hình. Đã ghi vào ADR-023. Thêm `keychain:` về sau cần ADR mới.
- **Cập nhật (2026-11-28, ADR-032):** để giao diện thêm và sửa key trong lúc chạy, `api_key` nhận thêm tham chiếu `secret:NAME`, trỏ vào khoá `NAME` trong `~/.shiro/secrets.json`; giao diện đặt key qua HTTP API. Không dùng keychain hay kho bí mật chỉ có trên một hệ điều hành. Giá trị literal vẫn bị từ chối trong file cấu hình.

## I-20

**Bộ ba `base_url` + `model` + `api_key` chưa nói định dạng API của provider**

- **Mô tả:** chỉ từ `base_url` không biết phải nói chuyện theo API nào. ADR-007 dự kiến ba adapter (`openai_compatible`, `anthropic`, `gemini`), mỗi adapter có định dạng tool, cache và usage khác nhau.
- **Ảnh hưởng:** Step 010, 022–024, 026.
- **Đề xuất:** thêm trường `adapter` cho mỗi provider, mặc định `openai_compatible` (phần lớn model local và nhiều cloud có endpoint tương thích); `anthropic`/`gemini` khai báo rõ để dùng được cache và tính năng riêng. Không đổi quyết định của ADR-023, chỉ bổ sung trường.
- **Kết quả (2026-11-28):** chủ dự án giữ nguyên đề xuất. Đã ghi vào ADR-023 và contracts §7.

## I-21

**HTTP API không token: process do chính agent chạy có thể tự duyệt**

- **Mô tả:** đề xuất OQ-25 (không token ở MVP, chỉ kiểm tra `Origin`/`Host`) chặn được trình duyệt và đã ghi nhận "tiến trình khác trên cùng máy vẫn gọi được API". Trong số các tiến trình đó có cả **lệnh do chính agent chạy**: `shell.run`, script test trong repo, MCP server, script cài package. Một chỉ thị prompt injection trong repo có thể khiến agent chạy một lệnh gửi `POST` tới endpoint phê duyệt, tự duyệt hành động `destructive` đang chờ. Như vậy cơ chế phê duyệt bị vô hiệu hoá (security.md §4.4).
- **Ảnh hưởng:** Step 003 (đặc tả), 007 (T6), 040 (hiện thực), 043 (test), 087 (sandbox).
- **Phương án:**
  - (a) Chấp nhận rủi ro ở MVP, ghi rõ trong tài liệu.
  - (b) Chỉ endpoint phê duyệt (approve/deny) yêu cầu một bí mật. Bí mật nằm trong bộ nhớ hoặc env của server và client, không ghi ra file. Process con không đọc được vì env của process con đã lọc theo allowlist (Step 017). Không cần token cho các endpoint còn lại.
  - (c) Chặn process con kết nối loopback (AppContainer hoặc tài khoản riêng — gắn với Step 087).
- **Đề xuất:** (b) ngay từ MVP vì chi phí nhỏ; (c) khi public. Chủ dự án chốt khi đóng OQ-25 ở Step 003.
- **Kết quả (2026-11-28):** chủ dự án chọn quay lại dùng token, bắt buộc cho mọi endpoint (đóng OQ-25 bằng ADR-024). Việc còn lại thuộc Step 003: thiết kế cách sinh và phân phối token để process do agent chạy không đọc được — không truyền qua env của process con (allowlist ở Step 017), không ghi vào workspace; nếu lưu ra file thì file nằm ngoài workspace, chỉ user đọc được và khớp mẫu file bí mật (tool bỏ qua, Gate hỏi lại khi lệnh nhắc tới). Rủi ro còn lại cần ghi rõ: process cùng user cố ý đọc file hoặc bộ nhớ của server; Step 007 đánh giá, Step 087 giảm thêm.

## I-22

**"Bỏ qua file bí mật" không chặn được lệnh shell đọc file đó**

- **Mô tả:** ADR-023 giữ "mặc định bỏ qua file bí mật". Tool đọc và tìm kiếm làm được việc này, nhưng `shell.run` vẫn chạy được `type .env` hay `Get-Content *.pem`.
- **Ảnh hưởng:** Step 017, 030, 033, 034, 043.
- **Đề xuất:** Gate coi lệnh exec nhắc tới tên file khớp mẫu bí mật là cần hỏi (heuristic, ghi rõ giới hạn); output lệnh luôn đi qua Redactor; tài liệu ghi rõ đây không phải bảo đảm tuyệt đối.
- **Kết quả (2026-11-28):** chủ dự án chấp nhận: Gate hỏi lại khi lệnh nhắc tới tên file bí mật, đồng thời output luôn đi qua bước che secret. Đã ghi vào ADR-023 và security.md §4.2 (bước 3, luật allow không ghi đè), §4.5.

## I-23

**Các bổ sung contract do Step đề xuất, cần chốt ở contracts v1**

- **Mô tả:** khi chi tiết hoá Step, một số chỗ cần trường hoặc loại event chưa có trong contracts.md. Mỗi Step ghi đề xuất `[ĐỀ XUẤT]` của mình; tổng hợp ở đây để Step 010 chốt một lần:
  - Event mới (§9): cập nhật task, quyết định cấp điều phối, khôi phục checkpoint, yêu cầu hỏi/phản hồi người, sửa đuôi log event (Step 019, 058, 059, 063, 068).
  - Workflow (§8): `stages[].gates` (evaluation-engine §4.2 cho phép gate theo stage); `on_limit: fail` cần một NextAction tương ứng, đề xuất `done(outcome=failed)` (Step 059).
  - JobResult (§6): trạng thái cho handoff khi tràn context, đề xuất `failed: context_exhausted` kèm `handoff_to` / `continuation_of` (Step 060).
  - Tool điều khiển: `submit_artifact` để agent nộp artifact kế hoạch (Step 058).
  - Manifest (§1): `effects_classifier` cho tool có hiệu ứng phụ thuộc tham số, ví dụ SQL (Step 081).
  - Interface: Protocol `ReviewRunner` để Evaluation chạy reviewer mà không import Core (quy tắc phân lớp, Step 069).
  - Lưu trữ: cache index của code_intel đặt ở `~/.shiro/cache/` theo dự án (ADR-025, Step 062); file dữ liệu eval theo model để hiệu chỉnh registry, vì registry lấy từ danh sách provider của người dùng (Step 086).
  - `git.commit` chạy git hook của repo, tức là thực thi code: đề xuất tắt hook hoặc coi commit là `exec` (Step 063).
  - Event cho hook và process nền: `hook_executed`, `background_started`, `background_stopped` (Step 051, 054). Hook chạy sau Gate và trước khi hỏi phê duyệt (Step 051).
  - Đường dẫn: thư mục skill nằm ngoài `workspace_root`, nên cần "root chỉ đọc bổ sung" cho `operating_system.read` (Step 029, 052).
  - Conformance (testing/strategy §5): đọc theo nghĩa đen thì `shell.run`, `build_test`, `package` sẽ fail. Step 050 đề xuất: effects `exec` bao gồm cả ghi trong workspace và chạy process con; kiểm tra ghi ngoài workspace và network không áp cho process con của tool `exec` và cache của chúng, vì mọi lệnh `exec` đã phải qua Gate. Các tool không có `exec` vẫn bị kiểm đầy đủ.
  - `metadata.shiro-roles` của skill: chuẩn Agent Skills có thể chỉ cho giá trị chuỗi — cần kiểm chứng; đề xuất chấp nhận cả list và chuỗi (Step 052).
  - Provider (§7): `adapter_options` cho tuỳ chọn riêng của từng adapter (Step 016, 018, 022–025); `pricing.cache_write_per_mtok` vì ghi cache có giá riêng (Step 016, 026).
  - Tên trường usage: contracts §6 dùng `input_tokens…`, model-provider §4.2 dùng `input…`; cần một tên thống nhất (Step 016). Event `model_called` cần `cost_usd` trong payload cho Budget manager (Step 027).
  - Khoá cấu hình chọn provider: `session.provider`, `session.fallback_providers`, `session.allowed_providers` (Step 018, 026, 079), vì `providers` giờ là danh sách.
  - Cách định danh dự án cho thiết lập theo dự án ở phía agent (ADR-025): ví dụ đường dẫn gốc repo đã chuẩn hoá, hoặc URL remote của git (Step 018).
  - Đọc artifact: từ ADR-025, artifact nằm ở `~/.shiro/sessions/<id>/artifacts/`, ngoài `workspace_root`, nên chính sách đường dẫn sẽ chặn nếu agent đọc bằng đường dẫn. Đề xuất: `operating_system.read` nhận `artifact` (id) thay cho `path` và đọc qua artifact store; context chỉ chứa id, không chứa đường dẫn tuyệt đối (Step 032, 036).
  - OQ-09 đã chọn JSON (ADR-031), nên có thể dùng `null` để xoá khoá khi gộp lớp; quy tắc cụ thể chốt ở Step 018.
  - ToolResult (§3): mã lỗi `unknown_outcome` cho tool call có hiệu ứng chưa rõ kết quả sau crash (agent-runtime §8, Step 039). Event: `session_resumed`; `approval_resolved` cần kết quả `expired` (Step 038, 039).
  - PermissionRequest/Decision (§11): thêm `targets`, `command`, `shell`, `job_scope`, `rule_id` (Step 030).
  - RuntimeHandle: thêm `job_events()` để Core dựng lại lịch sử từ event log mà không import `shiro.runtime` (Step 037); thao tác Runtime để trả lời `ask_user` khi có người theo dõi, đề xuất dùng lại luồng approve với lý do là câu trả lời (Step 038, 068).
  - Đường dẫn: hardlink trong workspace trỏ tới file ngoài workspace không bị `resolve()` phát hiện; đề xuất từ chối ghi vào file có số link > 1 (Step 029, 043).
  - Chỉ dùng cho test: provider giả cấu hình từ file (Step 042), hook ghi lại mọi thao tác ghi file (Step 043).
  - Theo ADR-034: event header của request model và event lần gọi thất bại (Step 037); cờ `ignorable` trên envelope event và version định dạng event log (Step 019); event đóng `interrupted` khi khôi phục (Step 039); bộ mã lỗi chuẩn của lời gọi model (Step 020); tin `followup`/`steer`/`inject` (Step 038, 040); trường `concurrency_safe` trong manifest tool (Step 031); lỗi `not_read`, `stale_file` của tool file (Step 032); `revision` của TaskGraph và lỗi `revision_conflict` (Step 058); `output_schema` của JobSpec và lỗi `invalid_output` (Step 072); mức `full`/`partial` và lỗi `sandbox_unavailable` (Step 087).
  - Theo ADR-039: `adapter` của provider là tên plugin `provider`, không còn `enum` (Step 010, 016); Model Registry nhận `provider_plugins` từ loader (Step 026).
  - Theo ADR-038: event `model_retry_scheduled` (Step 037) và `resume_attempted` (Step 039); trường `delivery` của lỗi model (Step 021); `message_id` của tin `followup`/`steer`/`inject` và thao tác huỷ tin (Step 003, 038, 040); diff trong `approval_requested`, lý do `sibling_denied` (Step 038); lý do `resume_limit` (Step 039); `tool_choice` trong `CanonicalRequest` (Step 020, 037); khoá `runtime.cancel_grace_s`, `runtime.max_resume_per_turn`, `compaction.precompute_ratio` (Step 038, 039, 060).
  - Theo ADR-035: trường manifest `enabled_by_default`, `depends_on`; khoá cấu hình `plugins.enabled`, `plugins.disabled` (tên dạng `<kind>:<name>`); interface cho các loại plugin `provider`, `context-strategy`, `eval-gate`, `sandbox`; interface `PermissionDecider` dùng chung cho guard tối thiểu và Gate (Step 016, 047, 092).
  - Đã thống nhất trong kế hoạch: tên trong `pinned_extra` không khớp tool nào thì bị bỏ, kèm event cảnh báo; session vẫn chạy (Step 010, 031, 048). Process chạy lâu (MCP server, process nền) dùng chung API `spawn` của Step 028.
- **Ảnh hưởng:** Step 010 và các Step nêu trên.
- **Đề xuất:** Step 010 rà danh sách này cùng contracts v1; mục nào được chấp nhận thì thêm vào contracts trước khi code.

## I-24

**Thời điểm quyết định OQ-20 lệch giữa open-questions và roadmap**

- **Mô tả:** open-questions.md ghi OQ-20 "quyết định sau Phase 3 dựa trên số đo"; roadmap và kế hoạch đặt ở Phase 7 (Step 089).
- **Đề xuất:** hai cách ghi không mâu thuẫn ("sau Phase 3" bao gồm Phase 7), nhưng nếu muốn quyết định sớm thì Step 089 có thể kéo lên ngay sau M3 với số đo có lúc đó. Giữ Phase 7 làm mặc định.

## I-25

**Tên tool `group.tool` có dấu chấm, có thể không hợp lệ với function calling của provider**

- **Mô tả:** tool-system §4.3 đặt tên đầy đủ dạng `group.tool` (ví dụ `operating_system.write`). Theo hiểu biết hiện tại, tên function của OpenAI và Anthropic chỉ nhận chữ, số, `_` và `-` (tối đa 64 ký tự), nên tên có dấu chấm có thể bị từ chối khi gửi dạng native. Cần kiểm chứng với tài liệu provider lúc làm.
- **Ảnh hưởng:** Step 010, 020, 022–024, 031, 048.
- **Đề xuất:** giữ `group.tool` là tên chuẩn trong lõi, event và tài liệu; adapter dùng một bộ mã hoá tên hai chiều khi gửi native (ví dụ `.` → `__`, Step 020 đã đề xuất `ToolNameCodec`), kết hợp với alias ngắn cho tool pinned đã có ở tool-system §4.3. Meta-tool `tool_call` nhận tên chuẩn nên không bị ảnh hưởng.

## I-26

**Cấu hình của dự án (trong repo) không được đặt provider, `http` hay bỏ mẫu file bí mật**

- **Mô tả:** cấu hình có lớp dự án `<repo>/.shiro/` nằm trong repo. ADR-023 để người dùng chọn provider nhằm kiểm soát việc gửi code. Nếu lớp dự án được đặt `providers` hoặc `session.provider`, một repo độc hại có thể chuyển code sang `base_url` của kẻ tấn công. Tương tự, nó có thể mở `http` ra ngoài localhost hoặc bỏ mẫu file bí mật để lộ `.env`.
- **Ảnh hưởng:** Step 018, 026; liên quan security §4.5, §4.7.
- **Đề xuất (Step 018 đã ghi `[ĐỀ XUẤT]`):** lớp dự án không được đặt `providers`, `session.provider`, `session.fallback_providers`, `session.allowed_providers`, nhóm `http`, và chỉ được thêm mẫu file bí mật, không được bỏ. Những khoá này chỉ đến từ cấu hình người dùng (`~/.shiro/`), env hoặc options của request trong allowlist. Lớp dự án chứa khoá bị cấm → lỗi nêu rõ khoá và file.
- **Cần:** chủ dự án duyệt, vì đây là ràng buộc bảo mật trên cấu hình.
- **Kết quả (2026-11-28):** chủ dự án chọn cách gọn hơn: Shiro không đọc cấu hình từ repo đích và chuyển cả state về `~/.shiro/` (ADR-025). Không còn lớp cấu hình trong repo nên không cần danh sách khoá cấm. Thông tin dự án lấy từ `AGENTS.md` như dữ liệu; thiết lập riêng theo dự án đặt ở phía agent.

## I-27

**Phase 2 chưa có meta-tool nên model chỉ gọi được tool pinned**

- **Mô tả:** meta-tool khám phá (`tool_groups`, `tool_call`…) thuộc Step 048 ở Phase 3. Ở Phase 2, L0 chỉ gồm tool pinned và tool điều khiển, nên các tool không pinned của Step 032–033 (`git.*`, `glob`, `move`, `delete`, `find_files`) không gọi được.
- **Ảnh hưởng:** Step 031, 041, 042, 048.
- **Đề xuất:** ở Phase 2, AgentSpec mặc định (Step 041) pin toàn bộ tool builtin đang có (khoảng 15 tool, vẫn cố định trong phiên). Không có cơ chế đặc biệt nào trong Registry. Khi Step 048 thêm meta-tool, danh sách pin mặc định thu về nhóm tool cơ bản của ADR-005 (+ `pinned_extra`), và đo tác động lên success rate và token.
