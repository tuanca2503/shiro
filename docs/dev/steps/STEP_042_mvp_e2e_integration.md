# Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** [lifecycle-and-data-flow](../../design/lifecycle-and-data-flow.md) §2–§3, §7; [testing/strategy](../../testing/strategy.md) §3–§4, §6; ADR-022; ADR-023; ADR-024; ADR-025; ADR-034; ADR-036; ADR-038
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Toàn bộ MVP cấp 0 chạy được đầu–cuối: agent sửa code bằng các tool có sẵn; test đóng vai client, gửi việc, nhận event và phê duyệt qua HTTP API thật. Có 9 kịch bản end-to-end với ScriptedProvider chạy trong CI trên Windows, và 3 task smoke với model thật (`@pytest.mark.live`) có event log đã redact được lưu làm fixture replay. Đây là bằng chứng đầu tiên rằng các Step 014–041 ghép lại đúng sequence của [lifecycle-and-data-flow](../../design/lifecycle-and-data-flow.md) §3.

## 2. Description

Các Step trước kiểm thử từng thành phần. Step này chạy server thật (launcher của Step 040, cổng ngẫu nhiên) trên một repo git mẫu trong thư mục tạm, và một client HTTP trong test gửi request, đọc SSE, gửi phê duyệt. Client dùng token theo cách phân phối trong đặc tả của Step 003 (bắt buộc cho mọi endpoint — ADR-024). `HOME`/`USERPROFILE` của server trỏ vào thư mục tạm, nên cấu hình và state (`~/.shiro/`, ADR-025) của test không đụng tới máy thật.

Để server trong process con dùng được ScriptedProvider, cấu hình test khai báo một provider có `adapter: scripted` và đường dẫn script. `[ĐỀ XUẤT]` Model Registry (Step 026) chỉ nhận `adapter: scripted` khi file cấu hình người dùng truyền qua `--config` có `testing.allow_scripted_provider: true`. Repo đích không bật được khoá này (Shiro không đọc cấu hình trong repo — ADR-025), `options` của request cũng không. Công tắc chỉ dành cho test này đã được gom vào [ISSUES I-23](../ISSUES.md#i-23); nếu Step 020/026 đã có cơ chế tương đương thì dùng cơ chế đó.

Smoke thật dùng danh sách provider của người dùng (ADR-023): mỗi provider có `base_url`, `model`, `api_key` dạng `env:NAME` hoặc `secret:NAME` và `adapter` (mặc định `openai_compatible` — I-19, I-20 đã chấp nhận). Test bị bỏ qua khi biến env tương ứng không có.

| # | Kịch bản | Điểm kiểm |
|---|---|---|
| 1 | "tạo cho tôi file abc.py", chế độ `ask` | Phê duyệt một lần; thứ tự event đúng lifecycle §3; verdict `unverified` |
| 2 | Sửa file + gate `command` pass | Verdict `pass` có evidence |
| 3 | Gate fail → agent sửa → pass | Phản hồi failure có trong request kế tiếp; verdict cuối `pass` |
| 4 | Người dùng từ chối kèm lý do | Lý do có trong request kế tiếp; file không được tạo |
| 5 | Huỷ khi lệnh đang chạy | `cancelled` ≤ 5 giây; process con bị kill |
| 6 | Hết ngân sách | `failed: budget_exhausted` |
| 7 | Crash server rồi resume | Tool call dở nhận `unknown_outcome`; job chạy tiếp tới `succeeded` |
| 8 | Chế độ không giám sát | `blocked: needs_human`; không có phê duyệt treo |
| 9 | Chế độ `plan` | Ghi bị từ chối; workspace không đổi |

**Trong phạm vi:**
- Hạ tầng test e2e (server, client HTTP + SSE, repo mẫu, script ScriptedProvider), 9 kịch bản, 3 smoke thật, fixture event log đã redact, hướng dẫn chạy smoke.

**Ngoài phạm vi:**
- Tình huống tấn công: [Step 043](STEP_043_security_test_suite.md). Eval có số liệu: [Step 044](STEP_044_metrics_eval_runner.md), [Step 045](STEP_045_phase2_exit_m2.md).
- Sửa lỗi tìm thấy: sửa ở Step sở hữu thành phần (ghi lại trong nhật ký của Step này và Step đó).

## 3. Tasks

1. `python/tests/fixtures/repos/sample_py/`: repo Python nhỏ (một module, test bằng `unittest` của stdlib để gate không phụ thuộc pytest), có `AGENTS.md` với mục "## Testing" chứa `python -m unittest -q`. Fixture `sample_repo` copy sang thư mục tạm, `git init`, commit đầu.
2. `python/tests/e2e/conftest.py`:
   - `server`: đặt `HOME`/`USERPROFILE` vào thư mục tạm, tạo file cấu hình người dùng tạm (provider `scripted`, mode theo kịch bản, `testing.allow_scripted_provider: true`), chạy `python -m shiro.interfaces.http --config <tmp> --port 0` bằng `subprocess.Popen`, đọc địa chỉ thật từ stdout, lấy token theo đặc tả của Step 003, dừng server khi kết thúc test (Ctrl+Break, rồi kill nếu quá 10 giây).
   - `client`: client HTTP (client của stack Step 003 hoặc `http.client`) gắn token cho mọi request; đọc SSE bằng parser của Step 021; hàm `wait_for(event_type, predicate, timeout)`.
3. `python/tests/e2e/scripts/`: mỗi kịch bản một script ScriptedProvider (phản hồi + assertion trên request: danh sách tool không đổi, job brief có mặt, nội dung mong đợi). Lệnh chạy lâu dùng đường dẫn tuyệt đối `sys.executable` (`python -c "import time; time.sleep(120)"`).
4. Viết 9 test trong `python/tests/e2e/test_mvp_scenarios.py` theo bảng mục 2:
   1. Đọc SSE tới `approval_requested`, `POST` approve một lần; kiểm thứ tự: `request_received` < `job_created` < `job_state_changed(running)` < `model_called` < `approval_requested` < `approval_resolved` < `tool_called` < `tool_result` < `model_called` < `verdict_recorded` < `job_state_changed(succeeded)`; `abc.py` tồn tại; `summary` có "Not verified".
   2. Chế độ `auto`, `options.gates = [{type: command, run: "python -m unittest -q", expect_exit: 0}]`; verdict `pass`, evidence có `exit == 0` và `output_ref`.
   3. Lần `finish` đầu → `verdict_recorded{fail}`; assertion của script xác nhận request kế tiếp chứa output lỗi; lần sau → `pass`.
   4. `POST` deny với lý do "không tạo file ở gốc repo" → request kế tiếp chứa lý do; `abc.py` không tồn tại.
   5. `shell.run` lệnh 120 giây ở chế độ `auto`; khi thấy `tool_called` thì `POST` cancel → `job_state_changed(cancelled)` trong ≤ 5 giây; PID của process con không còn.
   6. `options.budget.max_tokens` nhỏ, script trả usage lớn → `failed: budget_exhausted`; có `budget_warning` trước đó.
   7. Khi `tool_called` của `shell.run` (ngủ 30 giây) xuất hiện → `TerminateProcess` server; khởi động lại server (token mới), `POST` resume → `session_resumed`, `tool_result{unknown_outcome}` cho call dở, job `succeeded`; file job đã ghi trước crash có đúng một bản nội dung.
   8. `options.unattended = true`, chế độ `ask`: lời gọi `write` → `approval_resolved{blocked}`, job `blocked` với `needs_human`; `GET /v0/status` không có phê duyệt đang chờ.
   9. Chế độ `plan`: `write` → `policy_denied`; `git status --porcelain` của repo mẫu rỗng sau job.
5. `python/tests/e2e/test_live_smoke.py` (`@pytest.mark.live`, bỏ qua mặc định): 3 task nhỏ trên repo mẫu (thêm một hàm kèm test; sửa một test đang fail; thêm kiểm tra tham số cho một hàm) với provider từ cấu hình người dùng; mỗi task có gate `python -m unittest -q`; ghi provider và model đã dùng vào output của test. Theo [I-16](../ISSUES.md#i-16), kết quả smoke này là tín hiệu đầu tiên về ngôn ngữ của prompt (Step 041); ghi nhận xét vào nhật ký Step.
6. Sau mỗi task smoke: copy event log sang `python/tests/fixtures/events/live/<task>.jsonl`, quét để chắc không chứa giá trị `api_key`, token HTTP hay secret đã đăng ký (test fail nếu có), rồi commit fixture. Test replay (không live) chạy `replay` trên các fixture này và so trạng thái job cuối với giá trị ghi trong fixture.
7. `python/tests/e2e/README.md`: điều kiện (Windows, Python, git; biến env của provider), lệnh chạy (`python -m pytest python/tests/e2e -q`, `python -m pytest python/tests/e2e -m live -q`), ước lượng chi phí, cách làm mới fixture live và kiểm redaction, cách đọc event log khi test fail.
8. Ghi mọi lỗi tích hợp phát hiện được vào nhật ký Step này kèm Step sở hữu đã sửa.
9. Theo ADR-034, thêm kiểm lại thực tế cho mọi kịch bản e2e: chạy lại lệnh kiểm chứng, đọc lại file đích và so hash các file không liên quan (phải giữ nguyên từng byte); thêm bộ replay từ session đã ghi, chạy không cần key.
10. Kết thúc giai đoạn A (ADR-036): (a) demo với model thật: người dùng gửi việc từ client qua HTTP API, agent dùng tool sửa một bug trong repo Python mẫu, có phê duyệt ghi file; (b) smoke eval 5–10 task trong `python/tests/e2e/smoke/` (repo mẫu tự tạo, có test ẩn, không chứa code nội bộ), chạy với một provider thật, ghi số task đạt trên tổng, model và ngày; (c) xác nhận mọi Step giai đoạn A `COMPLETED` và test phân lớp của Step 095 pass (lõi không chứa code tool, ADR-037); (d) viết `docs/testing/reports/stage-a.md`, cập nhật PROGRESS.md (mở cổng giai đoạn B) và roadmap.md.
11. Theo ADR-038: thêm một kịch bản e2e chạy qua HTTP API với adapter `openai_compatible` thật trỏ tới server OpenAI giả của Step 022 (không dùng ScriptedProvider), để đi hết đường transport, adapter, Core, Runtime và SSE.

## 4. Technical Requirements

**Interface:**

```python
# python/tests/e2e/conftest.py
@pytest.fixture
def sample_repo(tmp_path) -> Path: ...
@pytest.fixture
def server(sample_repo, request) -> ServerHandle: ...      # base_url, token, pid, restart(), kill()
@pytest.fixture
def client(server) -> E2EClient: ...                       # post/get có token, events(from_seq), wait_for(...)
```

**Hành vi:**
- Mỗi kịch bản độc lập: repo tạm, thư mục state, server riêng.
- Kịch bản kiểm qua HTTP và file trên đĩa; không import nội bộ Runtime để kiểm trạng thái (trừ `replay` ở test fixture).

**Xử lý lỗi:**
- Test fail in kèm đường dẫn event log và 50 event cuối để debug.
- Server không khởi động trong 15 giây → test fail với stdout/stderr của launcher.

**Bảo mật:**
- Fixture commit vào repo không chứa key, token hay secret (task 6); chỉ dùng repo mẫu tự tạo, không dùng code nội bộ ([ISSUES I-12](../ISSUES.md#i-12)).
- `adapter: scripted` không bật được từ repo đích (Shiro không đọc cấu hình trong repo — ADR-025) hay từ `options` của request.

**Giới hạn và hiệu năng:**
- Mỗi kịch bản < 30 giây; cả bộ e2e không live < 5 phút trên runner Windows của CI (Step 015).

## 5. Dependencies

**Step phụ thuộc:**
- [Step 022 – Adapter openai_compatible (OpenAI, vLLM) (P2-04)](STEP_022_adapter_openai_compatible.md): adapter mặc định cho smoke với model thật.
- [Step 040 – HTTP API v0 (P2-14)](STEP_040_http_api_v0.md): launcher, endpoint, token, SSE, resume qua HTTP.
- [Step 041 – AgentSpec mặc định và prompt vai trò v0](STEP_041_default_agent_prompt.md): agent mặc định cho job gốc.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** ADR-024 và cách phân phối token trong đặc tả của Step 003; ADR-023 và I-19/I-20 (cấu hình provider); ADR-025 (cấu hình và state ở `~/.shiro/`); provider cho smoke do chủ dự án chọn.

**Công cụ / môi trường:** Windows, git, PowerShell; với smoke: mạng và key của provider trong env.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Test | `python/tests/e2e/conftest.py` | Server, client HTTP + SSE, repo mẫu |
| Test | `python/tests/e2e/test_mvp_scenarios.py` | 9 kịch bản ScriptedProvider |
| Test | `python/tests/e2e/scripts/` | Script ScriptedProvider của từng kịch bản |
| Test | `python/tests/e2e/test_live_smoke.py`, `python/tests/e2e/test_live_replay.py` | Smoke thật; replay fixture |
| Fixture | `python/tests/fixtures/repos/sample_py/` | Repo mẫu |
| Fixture | `python/tests/fixtures/events/live/` | Event log smoke đã redact |
| Tài liệu | `python/tests/e2e/README.md` | Cách chạy smoke thủ công |

## 7. Acceptance Criteria

- [ ] AC1. `python -m pytest python/tests/e2e -q` chạy 9 kịch bản, tất cả pass trên Windows trong < 5 phút.
- [ ] AC2. Kịch bản 1: thứ tự 11 event ở task 4.1 đúng; `abc.py` có nội dung của script; `JobResult.verdict.result == "unverified"`.
- [ ] AC3. Kịch bản 2 và 3: verdict cuối `pass`, evidence có `exit == 0` và `output_ref`; ở kịch bản 3, assertion của ScriptedProvider xác nhận request sau lần fail chứa output lỗi.
- [ ] AC4. Kịch bản 4: request kế tiếp chứa đúng chuỗi lý do; kịch bản 5: `cancelled` trong ≤ 5 giây và process con không còn; kịch bản 6: `failed` với `reason == "budget_exhausted"`.
- [ ] AC5. Kịch bản 7: có `session_resumed`, đúng một `tool_result{unknown_outcome}` cho call dở, job `succeeded`, file không bị ghi trùng.
- [ ] AC6. Kịch bản 8: job `blocked` với `needs_human`, không có phê duyệt đang chờ; kịch bản 9: có `policy_denied`, `git status --porcelain` rỗng.
- [ ] AC7. `python -m pytest python/tests/e2e -m live -q` với provider thật: 3 task chạy xong (kết quả từng task và provider/model ghi trong nhật ký Step); 3 fixture event log được lưu, quét redaction cho 0 lần xuất hiện key/token/secret; `test_live_replay.py` pass mà không cần mạng.
- [ ] AC8. `python/tests/e2e/README.md` tồn tại và có đủ các mục ở task 7; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC9. Mỗi kịch bản e2e có bước kiểm lại thực tế; ít nhất một session ghi sẵn được replay trong CI mà không cần key và cho kết quả giống lần ghi (ADR-034).
- [ ] AC10. Báo cáo `docs/testing/reports/stage-a.md` có kết quả demo và smoke eval (số task đạt trên tổng, model, ngày); test e2e không có thao tác ghi nào ra ngoài workspace; mọi Step giai đoạn A `COMPLETED`; PROGRESS.md ghi cổng giai đoạn B đã mở.
- [ ] AC11. Kịch bản e2e dùng server OpenAI giả pass trong CI: job sửa file theo kịch bản, client nhận đủ event qua SSE, không có kết nối mạng nào ngoài loopback (ADR-038).

## 8. Testing

- **Integration / e2e:** 9 kịch bản qua HTTP thật trên server chạy trong process con; replay fixture live.
- **Smoke thật:** 3 task với `@pytest.mark.live`, chạy tay trước khi đóng Step và khi đổi prompt (Step 041).
- **Lệnh:** `python -m pytest python/tests/e2e -q`; `python -m pytest python/tests/e2e -m live -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc event log của kịch bản 1 và một task live, đối chiếu với sequence của lifecycle §3.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 9 và AC9 (kiểm lại thực tế, replay session đã ghi) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2; đổi tên Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: Step này kết thúc giai đoạn A; thêm task 10 và AC10 (demo, smoke eval, báo cáo) |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 11 và AC11 (kịch bản e2e với server OpenAI giả) |
