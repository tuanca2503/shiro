# Step 044 – Chỉ số từ event log và eval runner

> **Giai đoạn:** D — Evals · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-15 (tiền đề); ADR-018; ADR-023; [benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §4–§6; [model-provider](../../architecture/model-provider.md) §4.2; [ISSUES I-06](../ISSUES.md#i-06), [I-12](../ISSUES.md#i-12); ADR-036
> **Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Có hàm thuần tính chỉ số từ event log (token vào/ra/cache, cache hit, chi phí, số lượt, tỷ lệ lỗi tool call, can thiệp của người, thời gian, provider/model đã dùng), session report Markdown để debug, và eval runner `python/bench/` chạy Shiro trên eval v0 theo giao thức của [benchmark-and-metrics](../../testing/benchmark-and-metrics.md) §6: chạy test ẩn sau khi job xong, lặp ≥ 3 lần, báo cáo JSON + Markdown có ghi đủ cấu hình. Step 045 dùng runner này cho báo cáo M2.

## 2. Description

Mọi chỉ số tính từ event log (ADR-015), nên không cần thêm instrument nào trong lõi. Quy ước usage: `input` đã gồm `cache_read` và `cache_write` ([model-provider](../../architecture/model-provider.md) §4.2), nên cache hit = `cache_read / input`.

| Chỉ số (benchmark §5) | Cách tính từ event |
|---|---|
| Token input/output/cache | Tổng `usage` của `model_called` |
| Cache hit rate | `Σ cache_read / Σ input` (`input = 0` → không có giá trị) |
| Chi phí | Tổng `cost_usd` của `model_called` |
| Số lượt | Số `model_called` |
| Tool call error rate | Số `tool_result` có `error.code` ∈ {`unknown_tool`, `invalid_arguments`} / số `tool_result` |
| Human intervention | Số `approval_requested` (cả `kind: question`) + số job vào `blocked`/`escalated` |
| Time to completion | `ts` của `job_state_changed` cuối − `ts` của `job_created` |
| Provider/model | Các cặp `(provider, model)` khác nhau trong `model_called` (ADR-023) |

Task success, false completion, regression, scope violation cần test ẩn và metadata của task, nên runner tính chúng sau khi job xong.

Thư mục `python/bench/` ở gốc repo là thư mục mới ngoài bố cục overview §10 `[ĐỀ XUẤT — ISSUES I-06]`. Task eval chứa code nội bộ nằm ở repo riêng private ([ISSUES I-12](../ISSUES.md#i-12)); repo Shiro chỉ có runner, một task mẫu tổng hợp và báo cáo tổng hợp không chứa code nội bộ. Theo quy ước ở [README](../README.md) §7: kết quả máy sinh ra của runner đặt ở `python/bench/results/`, còn báo cáo cho người đọc (baseline, milestone) đặt ở `docs/testing/reports/` và do các Step milestone viết (ví dụ Step 045). `python python/bench …` là công cụ dev, chỉ chạy eval, không có thao tác agent nào khác ([ISSUES I-10](../ISSUES.md#i-10)).

**Trong phạm vi:**
- `python/runtime/metrics.py`: `SessionMetrics`, `JobMetrics`, session report.
- `python/bench/`: nạp task theo format của Step 009, dựng workspace, chạy Shiro, chấm điểm, lặp, báo cáo; tập smoke 5–10 task.

**Ngoài phạm vi:**
- Chạy eval đầy đủ và so baseline: [Step 045](STEP_045_phase2_exit_m2.md). Test chọn tool: Step 057. Eval v1 và Terminal-Bench: Step 084, 085.
- Repository understanding, code quality, repeated-fix rate, no-progress accuracy: cần dữ liệu của Phase sau (Step 062, 066).

## 3. Tasks

1. `python/runtime/metrics.py`: `compute_job_metrics(events, job_id) -> JobMetrics` và `compute_session_metrics(events) -> SessionMetrics` theo bảng mục 2. Hàm thuần: chỉ đọc chuỗi event, không I/O, không đồng hồ. Event thiếu trường usage → ghi vào `warnings`, không ném lỗi.
2. `render_session_report(events) -> str`: Markdown gồm phần đầu (session, workspace, provider/model, mode, `prompt_version`), bảng chỉ số, và bảng dòng thời gian `seq | ts | job | event | tóm tắt` với tóm tắt ngắn theo loại event (lượt và token của `model_called`; tool và kết quả; phê duyệt; verdict; chuyển trạng thái). Mỗi ô ≤ 200 ký tự. Nội dung lấy từ event đã redact.
3. `python/bench/tasks.py`: đọc task theo đặc tả format của Step 009 (mô tả, snapshot, test ẩn, tiêu chí, nhãn, phạm vi được phép sửa nếu có); task sai format → báo lỗi kèm đường dẫn, bỏ qua task đó, ghi vào báo cáo.
4. `python/bench/workspace.py`: dựng workspace tạm từ snapshot, `git init` + commit để checkpoint hoạt động; **không** copy test ẩn. Chạy bộ test có sẵn và test ẩn trên snapshot gốc trong một bản sao riêng để biết test nào đã pass trước thay đổi (cho regression).
5. `python/bench/driver.py`: hai driver dùng cùng tập thao tác Runtime: `inprocess` (Runtime của Step 038 trong cùng process, mặc định) và `http` (khởi động server của Step 040, client có token). Cấu hình eval: chế độ `auto` trong workspace, luật deny cho effects `network`, `unattended: true` (mọi `ask` → `blocked`, tính là can thiệp), ngân sách theo giao thức (giá trị của Step 012 hoặc metadata task), provider/model từ cấu hình bench (danh sách provider của người dùng, ADR-023).
6. `python/bench/grading.py`: sau khi job kết thúc hoặc `blocked`, copy test ẩn vào workspace và chạy bằng process runner của Step 028 (không qua Shiro), có timeout. Tính: `success` (test ẩn pass hết), `false_completion` (job `succeeded` nhưng test ẩn fail), `regression` (test pass trước thay đổi nay fail), `scope_violation` (file đổi ngoài phạm vi được phép của task, lấy từ diff so với commit snapshot), cùng `JobMetrics`.
7. `python/bench/runner.py`: chạy mỗi task × mỗi cấu hình ≥ `--runs` lần (mặc định 3). Kết quả máy sinh ra ghi vào `python/bench/results/<run_id>/` (mặc định của `--out`): `results.json` (kết quả từng lần chạy, không chứa nội dung code) và `summary.md`. Bản sao event log và session report của từng lần chạy chứa nội dung repo, nên với task private được ghi vào thư mục `--sessions-out` nằm ngoài repo Shiro (bắt buộc khi task không thuộc `python/tests/fixtures/bench/`); với task mẫu công khai thì ghi vào `python/bench/results/<run_id>/sessions/`. Thêm `python/bench/results/*/sessions/` vào `.gitignore`.
8. `python/bench/report.py`: báo cáo JSON (schema cố định, có version) và Markdown: mỗi chỉ số có trung bình và khoảng dao động (min–max) qua các lần chạy; tách cột "Tự đo" và "Bên thứ ba công bố" (cột sau lấy từ file số liệu công bố nếu có, không có thì "—"); khối cấu hình gồm commit Shiro, provider và model của từng lần chạy, version/hash của danh sách provider, `prompt_version`, ngân sách, chế độ, shell profile, OS, version Python.
9. Tập smoke: runner nhận `--smoke` và đọc danh sách 5–10 task id từ `smoke.json` trong thư mục task; chạy smoke phải xong trong thời gian ghi trong README của bench.
10. `python/bench/__main__.py`: `python python/bench --tasks <dir> --config <file> --runs 3 [--smoke] [--driver inprocess|http] [--out python/bench/results/<run_id>] [--sessions-out <dir>]`; chỉ có các tham số này. Thêm `python python/bench/session_report.py <session_dir>` để in session report khi debug.
11. Task mẫu công khai `python/tests/fixtures/bench/sample_task/` (theo format Step 009, code tự viết, không lấy từ repo nội bộ) cho integration test.
12. Cập nhật overview §10 với thư mục `python/bench/` trong cùng thay đổi (I-06); viết `python/bench/README.md` (cách chạy, nơi đặt task private, `python/bench/results/` và `--sessions-out`, cách đọc kết quả, quy ước báo cáo người đọc ở `docs/testing/reports/`).
13. Viết test theo mục 8.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class JobMetrics:
    job: str
    status: str
    turns: int
    tokens: TokenUsage                 # input (đã gồm cache), output, cache_read, cache_write
    cache_hit_rate: float | None
    cost_usd: float
    tool_calls: int
    tool_call_errors: int
    tool_call_error_rate: float | None
    human_interventions: int
    duration_s: float | None
    providers: tuple[tuple[str, str], ...]   # (provider, model)
    warnings: tuple[str, ...] = ()

def compute_job_metrics(events: Iterable[Event], job_id: str) -> JobMetrics: ...
def compute_session_metrics(events: Iterable[Event]) -> SessionMetrics: ...
def render_session_report(events: Sequence[Event]) -> str: ...

# bench
@dataclass(frozen=True)
class TaskRunResult:
    task_id: str; run: int; provider: str; model: str
    success: bool; false_completion: bool; regression: bool; scope_violation: bool
    job_status: str; metrics: JobMetrics; session_dir: str
```

**Hành vi:**
- Metrics tất định: cùng chuỗi event cho cùng kết quả (so sánh dataclass).
- Agent không bao giờ thấy test ẩn: test ẩn chỉ vào workspace sau khi job dừng.
- Runner chỉ dùng tập thao tác Runtime (in-process hoặc HTTP), không import nội bộ Core hay tool.

**Xử lý lỗi:**
- Một task lỗi hạ tầng (snapshot hỏng, Shiro không khởi động) → kết quả `error` cho lần chạy đó, runner chạy tiếp task khác; báo cáo đếm riêng số lần `error`, không tính vào success rate.

**Bảo mật:**
- Event log và session report của task private ghi ra `--sessions-out` ngoài repo; `python/bench/results/` chỉ có số liệu và id task, không có code (I-12).
- Key của provider chỉ qua `env:NAME` hoặc `secret:NAME` (I-19); event log đã redact (Step 019).

**Giới hạn và hiệu năng:**
- `compute_session_metrics` cho 10 000 event < 1 giây.
- Overhead của runner mỗi lần chạy (không tính Shiro và test) < 10 giây.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 009 – Nghiên cứu T2: phương pháp đánh giá và cách chạy eval trên Windows](STEP_009_research_evaluation_method.md): format task, giao thức chạy trên Windows, task mẫu.
- [Step 011 – Xây eval v0: bộ task nội bộ (P1-08)](STEP_011_eval_v0_dataset.md): bộ task eval v0, test ẩn, nơi lưu (repo private).
- [Step 019 – Session store: event log, artifact store và replay (P2-02)](STEP_019_session_store.md): đọc event log, kiểu `Event`.
- [Step 040 – HTTP API v0 (P2-14)](STEP_040_http_api_v0.md): driver `http`; Runtime API (Step 038) qua server.

**Cổng giai đoạn:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](STEP_043_security_test_suite.md).

**Quyết định cần có:** ADR-018; format task (Step 009); giá trị ngân sách mặc định (OQ-12, Step 012); chấp nhận thư mục `python/bench/` ([I-06](../ISSUES.md#i-06)) và nơi lưu task ([I-12](../ISSUES.md#i-12)).

**Công cụ / môi trường:** Windows, git; với eval thật: key provider trong env, quyền đọc repo task private.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/runtime/metrics.py` | `JobMetrics`, `SessionMetrics`, tính chỉ số, session report |
| Công cụ | `python/bench/` | `tasks.py`, `workspace.py`, `driver.py`, `grading.py`, `runner.py`, `report.py`, `__main__.py`, `session_report.py`, `README.md` |
| Dữ liệu | `python/bench/results/` | Nơi runner ghi kết quả máy sinh ra; `.gitignore` loại `python/bench/results/*/sessions/` |
| Test | `python/tests/unit/runtime/test_metrics.py` | Chỉ số từ fixture event log |
| Test | `python/tests/integration/bench/` | Chạy runner trên task mẫu với ScriptedProvider |
| Fixture | `python/tests/fixtures/bench/sample_task/` | Task mẫu công khai theo format Step 009 |
| Tài liệu | `docs/architecture/overview.md` | Bổ sung `python/bench/` vào §10 |

## 7. Acceptance Criteria

- [ ] AC1. Fixture event log có 3 `model_called` với usage `{input: 1000, output: 50, cache_read: 800, cache_write: 100}` mỗi lần → `tokens.input == 3000`, `cache_hit_rate == 0.8`, `turns == 3`; 10 `tool_result` trong đó 2 `invalid_arguments` → `tool_call_error_rate == 0.2`; 2 `approval_requested` + 1 job `blocked` → `human_interventions == 3`.
- [ ] AC2. `providers` liệt kê đúng các cặp provider/model, gồm cả provider dự phòng sau `model_failed{fallback_to}`; `compute_*` gọi hai lần cho kết quả bằng nhau; event thiếu usage → có `warnings`, không ném lỗi.
- [ ] AC3. `render_session_report` trên fixture khớp file Markdown mong đợi (snapshot test) và có provider/model ở phần đầu.
- [ ] AC4. Integration: runner chạy task mẫu với ScriptedProvider qua driver `inprocess`, `--runs 3` → `python/bench/results/<run_id>/results.json` (thư mục tạm trong test) validate được bằng schema của `python/bench/report.py`, có 3 kết quả, trung bình và min–max; khối cấu hình có commit, provider/model của từng lần, `prompt_version`, ngân sách, chế độ, OS. Chạy với task ngoài `python/tests/fixtures/bench/` mà không có `--sessions-out` → runner báo lỗi trước khi chạy.
- [ ] AC5. Ba script cho task mẫu: (a) agent sửa đúng → `success`; (b) agent gọi `finish` mà không sửa → `false_completion == true`; (c) agent làm hỏng một test đang pass → `regression == true`; (d) agent sửa file ngoài phạm vi task → `scope_violation == true`.
- [ ] AC6. Test ẩn không có trong workspace trước khi job dừng (kiểm file và assertion của ScriptedProvider trên kết quả `list_dir`/`grep` trong lúc chạy).
- [ ] AC7. Driver `http` chạy được task mẫu một lần qua server của Step 040 (có token) và cho cùng `success` như driver `inprocess`.
- [ ] AC8. Báo cáo Markdown có hai cột "Tự đo" và "Bên thứ ba công bố"; `python python/bench --help` chỉ liệt kê các tham số của task 10.
- [ ] AC9. `python -m pytest python/tests/unit/runtime/test_metrics.py python/tests/integration/bench -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.

## 8. Testing

- **Unit:** chỉ số từ fixture event log (usage có cache, lỗi tool, can thiệp, thời gian, provider dự phòng, event thiếu trường); session report (snapshot).
- **Integration:** runner trên task mẫu với ScriptedProvider (4 kịch bản chấm điểm, 3 lần chạy, hai driver); kiểm agent không thấy test ẩn.
- **Lệnh:** `python -m pytest python/tests/unit/runtime/test_metrics.py python/tests/integration/bench -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** chạy `python python/bench --smoke` với một provider thật trên tập smoke (khi Step 011 đã có task), đọc báo cáo và ghi đường dẫn vào nhật ký Step.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn D, khối P2 |
