# So sánh với OpenCode

> Cập nhật 2026-11-30. Nguồn: mã nguồn [anomalyco/opencode](https://github.com/anomalyco/opencode/tree/dev) nhánh `dev`, commit `7badd5f` (2026-11-29): `specs/v2/` và các package `core`, `ai`, `server`, `protocol`, `plugin`, `schema`, `http-recorder`, `simulation`, `process-daemon`. Chỉ đọc code, không chạy. Đường dẫn bên dưới tính từ `packages/`. Quyết định tiếp thu: [ADR-038](../design/decisions.md) (chủ dự án duyệt toàn bộ mục 5 ngày 2026-11-30).

## 1. Tổng quan

| | OpenCode | Shiro Harness |
|---|---|---|
| Ngôn ngữ, quy mô | TypeScript trên Bun (thư viện Effect), khoảng 30 package; daemon PTY viết bằng Rust | Python, đang ở giai đoạn kế hoạch |
| Kiến trúc | Một server nền cho mỗi user; TUI, desktop, web là client. Tool có sẵn là "internal plugin" nằm trong `core` | Lõi nhỏ cố định; mọi tool là plugin trong `python/plugins/` (ADR-035, ADR-037) |
| Lưu trữ | SQLite. Projection là nguồn sự thật; bảng event chỉ được ghi khi bật `persist`, mặc định tắt | Event log JSONL append-only là nguồn sự thật (ADR-015) |
| Giao tiếp | REST/JSON và một SSE `/api/event`; WebSocket cho PTY, MCP | HTTP API và SSE (ADR-022, ADR-024) |
| Provider | Lớp AI riêng, 45 provider, catalog models.dev | Adapter mỏng tự viết, Model Registry theo cấu hình (ADR-007, ADR-008) |
| Quyền | Luật allow/ask/deny theo action và glob; agent mặc định cho phép mọi thứ | Một Permission Gate, chế độ `plan`/`ask`/`auto`, mặc định `ask` (ADR-028) |

## 2. Điểm mạnh của OpenCode

- **Vòng lặp và phục hồi:**
  - Mỗi bước đọc lại lịch sử từ DB, không giữ vòng lặp tool trong bộ nhớ (`core/src/session/runner/llm.ts`).
  - Tool chạy ngay khi tool call stream tới. Lời gọi được ghi bền trước khi chạy (`session/runner/step.ts`).
  - Khi huỷ: dừng hợp tác trước, sau 5 giây mới ngắt cứng.
  - Hết số bước: bước cuối đặt `toolChoice: "none"` nhưng vẫn gửi tool definitions để giữ prefix cache.
  - Phục hồi sau crash có bộ đếm lần thử ghi bền, tối đa 10 lần mỗi lượt, chống vòng lặp crash (`session/execution/restart.ts`).
  - Mỗi lần retry ghi một event bền.
  - Lỗi transport có trường `delivery` (`not-sent`, `ambiguous`…) và gợi ý cách phục hồi (`ai/src/schema/errors.ts`).
- **Hộp thư session bền** (`specs/v2/session.md`, `core/src/session/inbox.ts`):
  - Hai cách giao: `steer` giao ở ranh giới bước an toàn; `queue` chờ session rảnh rồi giao từng mục.
  - Id của mục là idempotent; mục đang chờ huỷ được hoặc đổi loại được.
  - Có mục điều khiển (nén, chuyển session) mà `steer` không vượt qua.
- **Context** (`core/src/session/compaction.ts`, `history.ts`, `tool/plugin/read.ts`):
  - Nén không phá huỷ.
  - Bản tóm tắt được tính sẵn ở nền, khoảng 60k token trước ngưỡng, khi cache còn nóng.
  - Tóm tắt có cấu trúc và giữ nguyên định danh.
  - Thay đổi của `AGENTS.md` được gửi thành message delta theo hash, không viết lại system prompt.
  - Đọc file trong thư mục con thì nạp `AGENTS.md` ở gần đó.
- **Tool:**
  - Bộ tool chọn theo model: `patch` cho GPT-5 trở lên, `edit`/`write` cho model khác (`core/src/tool/model-policy.ts`).
  - Edit so khớp ba tầng: chính xác, rồi bỏ khác biệt dấu nháy, gạch, khoảng trắng kiểu chữ, rồi bỏ khoảng trắng cuối dòng.
  - Edit giữ CRLF theo từng vùng. Không khớp thì gợi ý các dòng gần nhất, chỉ khi agent có quyền đọc file (`tool/plugin/edit.ts`).
  - Yêu cầu phê duyệt ghi file kèm diff.
  - Catalog tool của MCP và Code Mode nằm trong instructions, trong ngân sách khoảng 2000 token; thay đổi gửi bằng delta (`core/src/codemode/catalog.ts`, `instructions.ts`).
- **Shell:**
  - Timeout mặc định 2 phút. Hết giờ thì lệnh chuyển sang chạy nền, không bị kill, và session được báo khi lệnh xong (`core/src/tool/plugin/shell.ts`).
  - Process sống qua restart server nhờ daemon PTY. Trên Windows, daemon dùng named pipe chỉ cho SID chủ (`process-daemon`).
  - Output shell giữ phần cuối.
  - Quyền tính theo lệnh con, parser hiểu cả cú pháp PowerShell. Lệnh không phân tích được thì hỏi và không cho chọn "luôn cho phép" (`core/src/shell/parse.ts`, `shell/permissions.ts`).
- **Phê duyệt** (`core/src/permission.ts`, `permission/policy.ts`):
  - Từ chối kèm lời nhắn thì lời nhắn thành phản hồi cho model.
  - Từ chối một yêu cầu thì các yêu cầu khác cùng lượt bị huỷ.
  - Không có người giám sát thì `ask` thành `deny`.
  - Luật "luôn cho phép" chỉ quyết định thay cho `ask`, không đè `allow` hay `deny`.
- **API cho giao diện:**
  - Hợp đồng HTTP khai bằng schema, từ đó sinh `openapi.json` và client; CI báo lỗi khi file sinh ra lệch với code (`protocol`, `httpapi-codegen`).
  - Mỗi client SSE có một hàng đợi giới hạn (`server/src/event-feed.ts`).
- **Test:**
  - Provider giả `TestLLM` có `failAfter`, `hangAfter` và log request (`ai/src/testing.ts`).
  - Chế độ mô phỏng chạy toàn bộ pipeline SSE và protocol thật với một endpoint OpenAI giả qua loopback (`simulation`).
  - Ghi băng HTTP che header xác thực và từ chối ghi cassette có secret (`http-recorder`).
- **Snapshot:** một repo git "bóng" cho mỗi dự án, nằm ngoài cây làm việc; chụp ở đầu và cuối mỗi bước (`core/src/snapshot.ts`).

## 3. Điểm yếu so với nhu cầu của Shiro

- Event log tắt mặc định (`core/src/bus.ts:228`), nên máy người dùng không có nhật ký đầy đủ để audit hay replay.
- Agent mặc định cho phép mọi thứ (`*:* allow`, `schema/src/agent.ts:55-62`); chỉ hỏi khi đọc `.env`. Agent explore "chỉ đọc" nhờ prompt nhưng vẫn được chạy shell.
- Không có một cổng quyền chung: mỗi tool tự kiểm quyền.
  - Hook `execute.before` sửa được tham số, thậm chí đổi sang tool khác, trước bước validate (`plugin/src/effect/tool.ts:25-35`).
  - Hook `permission.evaluate` đổi được `ask` thành `allow`.
- Không có Redactor cho output, không có sandbox, không có quy tắc đọc trước khi sửa. Tool chạy song song không giới hạn, chỉ có khoá theo file.
- Cấu hình trong repo được dùng mà không hỏi tin cậy. Nó có thể:
  - đặt `baseURL` và header của provider,
  - nạp plugin từ npm,
  - chạy lệnh MCP,
  - đọc file hay biến môi trường qua `{file:}` / `{env:}`.

  SECURITY.md coi cấu hình độc là ngoài phạm vi.
- Xử lý secret và kết nối:
  - `GET /api/credential` trả cả giá trị secret (`protocol/src/groups/credential.ts:14`).
  - Credential lưu dạng rõ trong SQLite.
  - Token được nhận qua query string.
  - CORS mở cho mọi cổng localhost và `*.opencode.ai`.
  - Server cho bind `0.0.0.0`.
- Cắt output chung chỉ giữ phần đầu (`core/src/tool-output.ts:103`), trái với spec. Timeout của stream là 15 phút.
- Hoàn tác ở bước "commit" xoá cứng các message sau mốc. `/goal` để LLM tự đánh giá xong hay chưa, không có gate chạy được.
- Plugin chạy chung process, tự cài từ npm hay git khi nạp, không có bước tin cậy.
- Quy mô lớn (`bus.ts` 927 dòng, `compaction.ts` 1320 dòng). Spec và code lệch nhau ở vài chỗ: số lần retry, cách cắt output, SECURITY.md.

## 4. Điểm Shiro đang mạnh hơn

- **Event log:** là nguồn sự thật; request được ghi trước khi gọi model. SSE nối lại bằng `Last-Event-ID`, đọc lại từ log (Step 040); OpenCode bắt client đồng bộ lại từ đầu.
- **Gate:** một Gate duy nhất, chạy sau validate. Hook không sửa được tham số; plugin chỉ được thêm luật chặt hơn (ADR-034, ADR-035).
- **Mặc định an toàn** (ADR-023, ADR-025, ADR-028):
  - mặc định `ask`, và `plan` do Gate thực thi;
  - bỏ qua file bí mật;
  - Redactor chạy trên mọi output;
  - không đọc cấu hình từ repo đích.
- **Key và kết nối:** key không bao giờ trả qua API; chỉ bind loopback, có kiểm `Host` và `Origin` (ADR-024, ADR-032).
- **Hoàn thành và sửa file:** hoàn thành phải có bằng chứng chạy được (ADR-017); đọc trước khi sửa bật mặc định; chạy song song chỉ khi tool khai `concurrency_safe` (ADR-034).
- **Output và plugin:** output lớn giữ cả phần đầu và phần cuối. Lõi không chứa code tool, và plugin chỉ import `shiro.contracts` (ADR-037).

## 5. Cơ chế tiếp thu `[THỐNG NHẤT · ADR-038]`

Chủ dự án duyệt toàn bộ ngày 2026-11-30; mỗi dòng đã thành task và AC trong Step tương ứng.

| # | Cơ chế | Lấy từ | Step | Giai đoạn |
|---|---|---|---|---|
| 1 | Lệnh shell hết timeout thì chuyển sang chạy nền và báo khi xong, thay vì kill; mô tả tool dặn model không poll | `core/src/tool/plugin/shell.ts` | 054 (Step 034 vẫn kill cho tới khi có process nền) | B |
| 2 | Quyền theo lệnh con của shell, có parser cho PowerShell; lệnh không phân tích được thì hỏi và không cho "luôn cho phép" | `core/src/shell/parse.ts`, `permissions.ts` | 030 | C |
| 3 | Yêu cầu phê duyệt ghi file kèm diff; từ chối một yêu cầu thì huỷ các yêu cầu khác cùng lượt | `core/src/permission.ts`, `tool/plugin/edit.ts` | 038, 040 | A |
| 4 | Edit so khớp ba tầng, giữ CRLF theo vùng, gợi ý dòng gần nhất khi không khớp. Thêm "bộ tool edit theo provider" vào phạm vi thử của OQ-06 | `core/src/tool/plugin/edit.ts`, `model-policy.ts` | 032; 005, 061 | A; D, E |
| 5 | Hộp thư cho `followup` / `steer` / `inject`: id idempotent, huỷ được mục đang chờ, mục điều khiển mà `steer` không vượt qua | `core/src/session/inbox.ts` | 038, 040 | A |
| 6 | Khi huỷ job: dừng tool hợp tác trước, quá thời hạn mới ngắt cứng | `core/src/session/runner/step.ts` | 037, 038 | A |
| 7 | Hết ngân sách lượt: thêm một lượt cuối không cho gọi tool, vẫn gửi tool definitions để giữ cache, để agent tóm tắt trạng thái | `core/src/session/runner/llm.ts` | 037 | A |
| 8 | Lỗi model mang `delivery` (`not_sent` / `ambiguous` / `sent`) để quyết định retry; mỗi lần retry ghi một event | `ai/src/schema/errors.ts`, `core/src/session/runner/retry.ts` | 021 | A |
| 9 | Giới hạn số lần tự resume mỗi lượt, bộ đếm ghi trong event log, để chống vòng lặp crash | `core/src/session/execution/restart.ts` | 039 | C |
| 10 | Thay đổi `AGENTS.md` gửi thành delta thay vì viết lại tầng instructions; nạp `AGENTS.md` của thư mục con khi tool đọc file trong đó | `core/src/session/history.ts`, `tool/plugin/read.ts` | 036 | A |
| 11 | Tính sẵn bản tóm tắt ở nền trước ngưỡng nén, khi cache còn nóng; tóm tắt có cấu trúc, giữ nguyên định danh | `core/src/session/compaction.ts` | 060 | E |
| 12 | Sinh OpenAPI từ định nghĩa HTTP API, CI báo lỗi khi file sinh ra lệch, để giao diện dùng chung một hợp đồng | `protocol`, `httpapi-codegen` | 003, 040 | A |
| 13 | Test mô phỏng: chạy adapter `openai_compatible` thật với một server OpenAI giả trên loopback, bổ sung cho ScriptedProvider | `simulation` | 022, 042 | A |

## 6. Không tiếp thu

- **Projection làm nguồn sự thật, event log tắt mặc định:** trái ADR-015.
- **Agent mặc định cho phép mọi thứ; kiểm quyền trong từng tool; hook sửa được tham số hay đổi `ask` thành `allow`:** trái ADR-028, ADR-034.
- **Dùng cấu hình trong repo, trả key qua API, token trong query string, CORS rộng, bind `0.0.0.0`:** trái ADR-024, ADR-025, ADR-032.
- **Plugin tự cài từ npm hay git khi nạp, không có bước tin cậy:** chờ OQ-15 (Step 046).
- **Hoàn tác xoá cứng message; LLM tự đánh giá hoàn thành:** trái ADR-015, ADR-017.
- **Tool chạy song song không giới hạn trong lúc stream:** trái ADR-034.

## 7. Hoãn, xem lại khi tới Step liên quan

- **Catalog tool trong instructions, cập nhật bằng delta, thay cho 5 meta-tool:** cần số đo của Step 048 trước khi đổi ADR-005.
- **Code Mode** (trình thông dịch chạy chương trình gọi tool): lớn và nhiều rủi ro; xem lại ở giai đoạn E.
- **Daemon giữ process sống qua restart server:** xem ở Step 054 hoặc giai đoạn E.
- **Snapshot bằng repo git bóng ngoài repo đích, chụp mỗi bước:** so với ref checkpoint trong `.git` của Step 029 khi làm Step 063. Repo bóng hợp với ADR-025 hơn vì không ghi gì vào repo đích.
- **Formatter chạy sau khi ghi:** có thể làm thành plugin `hook`. Nếu làm thì phải báo nội dung sau khi format cho model; OpenCode không báo.
- **Nhiều credential cho một provider, OAuth cho MCP:** ngoài phạm vi hiện tại.
- **Ghép cặp thiết bị bằng mã dùng một lần và token phiên:** chỉ cần khi có truy cập từ xa; ADR-024 hiện chỉ cho loopback.

## 8. Kết luận

OpenCode mạnh ở trải nghiệm chạy thật. Shell chuyển nền khi hết giờ, hộp thư session bền và nén context tính trước khi cache còn nóng đều hướng tới việc ít mất thời gian và ít mất cache. Hợp đồng API sinh client cho nhiều giao diện cũng là một điểm mạnh.

Về an toàn, OpenCode chọn mặc định thoáng: cho phép mọi thứ, dùng cấu hình trong repo, trả secret qua API, không có Redactor. Các chỗ này Shiro giữ nguyên lựa chọn chặt hơn. Mục 5 (ADR-038) chỉ lấy các cơ chế không làm yếu Gate, Redactor hay nguyên tắc event log là nguồn sự thật.
