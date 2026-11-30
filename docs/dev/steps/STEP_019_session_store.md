# Step 019 – Session store: event log, artifact store và replay (P2-02)

> **Giai đoạn:** A — Lõi tối thiểu · **Khối:** P2 — Core Runtime (MVP agent đơn, cấp 0) · **Phân loại:** Core · **Ánh xạ:** P2-02; ADR-015; OQ-08; [contracts](../../design/contracts.md) §3, §9; [agent-runtime](../../architecture/agent-runtime.md) §4.2; ADR-034; ADR-036
> **Cổng giai đoạn:** Không áp dụng (giai đoạn A) · **Cập nhật:** 2026-11-30

## 1. Objective

Mỗi session có một kho trạng thái mà mọi thành phần ghi vào và đọc lại được. Event log append-only là nguồn sự thật duy nhất (ADR-015). Artifact store giữ output lớn để event chỉ chứa tham chiếu. Cơ chế replay dựng lại trạng thái từ chuỗi event. Step 027 (budget), 038 (runtime), 039 (resume) và 044 (metrics) dùng trực tiếp ba phần này.

## 2. Description

[agent-runtime.md](../../architecture/agent-runtime.md) §4.2 quy định: event bất biến, `seq` tăng dần, schema có version; trạng thái session, job và lịch sử agent đều là hàm của chuỗi event; output lớn lưu thành artifact, event chỉ chứa tham chiếu và tóm tắt. Backend lưu trữ (JSONL hay SQLite) do ADR đóng OQ-08 ở [Step 004](STEP_004_research_agent_loop_state.md) quyết định. Interface ở Step này không phụ thuộc backend, nên đổi backend về sau không ảnh hưởng thành phần khác.

Thư mục session nằm ở phía agent, không nằm trong repo đích (ADR-025, ADR-029; [lifecycle](../../design/lifecycle-and-data-flow.md) §6):

```
~/.shiro/sessions/<session_id>/
├── events.jsonl | events.sqlite   # theo ADR của Step 004
├── artifacts/                     # <artifact_id>.<ext>
└── logs/                          # Step 017
```

Siêu dữ liệu của session (thời điểm tạo, workspace, version schema) là event `session_started` đầu tiên, không phải một file riêng. Nhờ vậy chỉ có một nguồn sự thật.

**Trong phạm vi:**
- `EventStore`: append, đọc theo khoảng `seq`, `last_seq`, subscribe (bắt kịp rồi nhận event mới), kiểm tra và sửa đuôi log khi mở.
- `ArtifactStore`: ghi nguyên tử, đọc theo dải dòng hoặc byte, metadata, giới hạn kích thước.
- Cơ chế replay tổng quát (registry reducer theo loại event) và reducer cho siêu dữ liệu session và chỉ mục artifact.
- `SessionStore`: tạo, mở, liệt kê session; quản lý đường dẫn.
- Redaction trước khi ghi xuống đĩa.

**Ngoài phạm vi:**
- Ngữ nghĩa resume (job `running` → `ready`, tool call `unknown`): [Step 039](STEP_039_resume_recovery.md).
- Reducer cho state machine của job: [Step 038](STEP_038_agent_runtime_v0.md) đăng ký vào registry của Step này.
- Tính chỉ số từ event: [Step 044](STEP_044_metrics_eval_runner.md).
- Stream event qua HTTP (SSE): [Step 040](STEP_040_http_api_v0.md) dùng `subscribe` của Step này.

## 3. Tasks

1. Đọc ADR đóng OQ-08 (Step 004) và mục Event của contracts v1 (Step 010). Ghi backend được chọn, chính sách fsync và chiến lược sửa đuôi log vào docstring đầu `python/runtime/events.py`.
2. Trong `python/runtime/events.py`, hiện thực lớp `EventStore` với interface ở mục 4. Mỗi session có đúng một instance. Ghi tuần tự bằng một `asyncio.Lock`.
3. Hiện thực envelope theo contracts §9: `{seq, ts, session, job, type, schema, payload}`. `seq` bắt đầu từ 1, liên tục, không có khoảng trống. `ts` lấy từ `Clock` được inject (Step 016), định dạng ISO-8601 có múi giờ. `schema` = hằng `EVENT_SCHEMA_VERSION`.
4. Kiểm tra `type` thuộc tập loại event đã đăng ký trong `python/contracts`. Loại lạ → `ValueError`, không ghi gì.
5. Trước khi ghi, chạy `Redactor.redact_obj(payload)` (Step 017). Không có đường ghi nào bỏ qua bước này.
6. Giới hạn kích thước payload sau khi serialize (mặc định 64 KiB, lấy từ cấu hình). Vượt giới hạn → `EventTooLargeError` với thông báo yêu cầu dùng artifact.
7. Hiện thực backend theo ADR:
   - **JSONL:** mỗi event một dòng JSON serialize tất định (Step 016), mở file với `encoding="utf-8", newline="\n"` (không để Windows ghi CRLF), flush + `os.fsync` theo chính sách (`always` | `interval`).
   - **SQLite:** bảng `events(seq INTEGER PRIMARY KEY, ts TEXT, job TEXT, type TEXT, schema INTEGER, payload TEXT)`, index `(job)` và `(type)`, `journal_mode=WAL`, mức `synchronous` theo ADR, mỗi append một transaction.
8. Khi mở store: kiểm tra đuôi log. JSONL: dòng cuối không trọn hoặc JSON lỗi → cắt về dòng hợp lệ cuối cùng. SQLite: dựa vào transaction. Trả về `OpenReport{repaired, dropped_bytes, last_seq}` để Runtime phát event cảnh báo. Nếu contracts v1 chưa có loại event phù hợp, đề xuất bổ sung contracts (tăng `schema`) trước khi code, không tự thêm loại event.
9. Lỗi ghi (hết đĩa, mất quyền, file bị khoá) → ném `EventStoreError`. Đây là lỗi nghiêm trọng: Runtime dừng session an toàn ([agent-runtime](../../architecture/agent-runtime.md) §8). Không ghi lại một phần event.
10. Hiện thực `subscribe(from_seq)`: đọc từ đĩa tới `last_seq`, sau đó nhận event mới qua hàng đợi nội bộ. Không mất và không lặp event khi có event mới được ghi trong lúc đang bắt kịp.
11. Trong `python/runtime/artifacts.py`, hiện thực `ArtifactStore` theo Protocol của Step 016:
    - `put(...)` sinh id theo định dạng contracts v1 (ví dụ `art_0001`, tăng dần trong session), ghi vào file tạm rồi `os.replace` sang tên chính thức, tính `sha256` và `bytes`, chạy redaction với nội dung văn bản, phát event `artifact_created` (chỉ chứa ref và metadata, không chứa nội dung).
    - `read_text(ref, start_line, end_line)`, `read_bytes(ref, offset, length)`, `stat(ref)`.
    - Id được kiểm bằng regex. Đường dẫn file chỉ do store tạo ra, không bao giờ lấy từ tham số của caller.
    - Giới hạn kích thước mỗi artifact và tổng mỗi session (cấu hình). Vượt → `ArtifactLimitError`.
12. Trong `python/runtime/session_store.py`, hiện thực:
    - `replay(events, reducers) -> State`: fold theo thứ tự `seq`.
    - Registry reducer theo loại event.
    - Event có `schema` lớn hơn version đang hỗ trợ → `UnsupportedSchemaError` (không đoán).
    - Reducer cho siêu dữ liệu session và chỉ mục artifact.
    - Facade `SessionStore`: `create(workspace) -> SessionHandle` (tạo thư mục, ghi `session_started`), `open(session_id)`, `list()`.
13. Nếu tên file hoặc bố cục thư mục khác với [lifecycle](../../design/lifecycle-and-data-flow.md) §6 hoặc agent-runtime §4.1–§4.2, cập nhật hai tài liệu đó trong cùng thay đổi.
14. Viết test theo mục 8.
15. Theo ADR-034: (a) envelope event có cờ `ignorable` (mặc định `false`); reader gặp loại event không biết mà không có `ignorable: true` thì từ chối đọc với lỗi riêng, khác lỗi hỏng file; có cờ thì bỏ qua. (b) File event log ghi version định dạng; thay đổi không tương thích tạo file thế hệ mới bên cạnh và chuyển đổi một lần, không sửa file cũ. (c) Không có thao tác nào xoá event đầy đủ khỏi log; chỉ dòng cuối bị cắt dở mới được bỏ theo chính sách của Step 004.

## 4. Technical Requirements

**Interface** (đặt tên có thể điều chỉnh theo contracts v1, nhưng giữ đủ thao tác):

```python
class EventStore:
    def open(self) -> OpenReport: ...
    def append(self, type: str, payload: Mapping[str, Any], *, job: str | None = None) -> Event: ...
    def read(self, from_seq: int = 1, to_seq: int | None = None) -> Iterator[Event]: ...
    def last_seq(self) -> int: ...
    def subscribe(self, from_seq: int = 1) -> AsyncIterator[Event]: ...
    def close(self) -> None: ...

class ArtifactStore:  # hiện thực Protocol ArtifactStore của shiro.contracts
    def put(self, content: bytes | str, *, kind: str, source: str,
            job: str | None = None, ext: str = "txt") -> ArtifactRef: ...
    def read_text(self, ref: ArtifactRef, start_line: int = 1,
                  end_line: int | None = None) -> str: ...
    def read_bytes(self, ref: ArtifactRef, offset: int = 0, length: int | None = None) -> bytes: ...
    def stat(self, ref: ArtifactRef) -> ArtifactRef: ...

def replay(events: Iterable[Event], reducers: ReducerRegistry, initial: State | None = None) -> State: ...
```

**Hành vi:**
- `append` chỉ trả về sau khi event đã được ghi theo chính sách bền vững của ADR. Event đã trả về cho caller thì không được mất sau crash nếu chính sách là `always`.
- Event là bất biến: không có API sửa hoặc xoá event.
- Serialize tất định (Step 016): cùng payload cho cùng byte trên đĩa.
- Store không giữ trạng thái toàn cục. Nhiều session trong cùng process không chia sẻ gì với nhau.
- `ts` và id lấy từ `Clock` và `IdGenerator` được inject, để test tất định.

**Xử lý lỗi:**
- Loại event lạ: `ValueError`. Payload quá lớn: `EventTooLargeError`. Không ghi được: `EventStoreError`. Schema mới hơn bản đang hỗ trợ: `UnsupportedSchemaError`. Vượt giới hạn artifact: `ArtifactLimitError`.
- Mọi lỗi phải xảy ra trước khi có dữ liệu được ghi. Không để lại event dở hoặc file tạm.

**Bảo mật:**
- Redaction bắt buộc cho payload event và nội dung artifact dạng văn bản.
- Không chấp nhận đường dẫn từ caller. Thư mục session nằm dưới `~/.shiro/sessions/` của người dùng, ngoài repo đích, nên Shiro không ghi gì vào repo và không cần sửa `.gitignore` của repo (ADR-025). Thư mục này chứa dữ liệu nhạy cảm (code, output lệnh), nên được tạo với quyền chỉ user hiện tại đọc được.

**Giới hạn và hiệu năng:**
- Ngưỡng hiệu năng lấy từ số đo của Step 004 (append p95 và replay 10k event). Test hiệu năng chỉ fail khi chậm hơn số đo đó quá 2 lần trên máy chạy test.
- Giới hạn mặc định (cấu hình được): payload event 64 KiB, mỗi artifact 50 MiB, tổng mỗi session 2 GiB.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 004 – Nghiên cứu T1 và chốt OQ-08](STEP_004_research_agent_loop_state.md): backend, chính sách fsync, chiến lược sửa đuôi log.
- [Step 016 – Contracts as code](STEP_016_contracts_as_code.md): kiểu `Event`, `ArtifactRef`, Protocol `ArtifactStore`/`EventSink`/`Clock`/`IdGenerator`, serialize tất định, tập loại event.
- [Step 017 – Secrets, redaction và logging](STEP_017_secrets_redaction_logging.md): `Redactor`.

**Cổng giai đoạn:** Không áp dụng (giai đoạn A).

**Quyết định cần có:** OQ-08 (Step 004); contracts v1 gồm danh sách loại event và payload (Step 010); vị trí và tên thư mục state đã chốt: `~/.shiro/` (ADR-025, ADR-029).

**Công cụ / môi trường:** Windows (test crash dùng `TerminateProcess` qua `subprocess`); không cần mạng.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/runtime/events.py` | `EventStore`, `OpenReport`, các lỗi |
| Module | `python/runtime/artifacts.py` | `ArtifactStore` |
| Module | `python/runtime/session_store.py` | `replay`, registry reducer, `SessionStore`, reducer session và artifact |
| Test | `python/tests/unit/runtime/test_events.py`, `test_artifacts.py`, `test_replay.py` | Unit test |
| Test | `python/tests/integration/runtime/test_event_crash.py` | Kill process thật khi đang ghi |
| Fixture | `python/tests/fixtures/events/` | Chuỗi event mẫu và state mong đợi |
| Tài liệu | `docs/architecture/agent-runtime.md`, `docs/design/lifecycle-and-data-flow.md` | Chỉ khi bố cục khác tài liệu |

## 7. Acceptance Criteria

- [ ] AC1. Append 1000 event rồi `read()` trả `seq` 1..1000 liên tục; payload sau khi đọc bằng payload đã ghi (so sánh dict).
- [ ] AC2. Một secret đã đăng ký với Redactor, đặt trong payload (kể cả lồng trong dict/list hoặc nằm giữa chuỗi), không xuất hiện ở bất kỳ byte nào của file event và file artifact (test đọc file thô).
- [ ] AC3. Test crash: process con append liên tục, bị kill khi đang ghi. Mở lại thì: mọi event đã được `append` trả về trước lúc kill vẫn còn (chính sách `always`); đuôi hỏng bị cắt; `OpenReport.repaired` đúng với thực tế; append tiếp theo có `seq = last_seq + 1`.
- [ ] AC4. Payload vượt giới hạn → `EventTooLargeError`, `last_seq()` không đổi, file không đổi kích thước.
- [ ] AC5. Artifact 10 MiB: `stat().bytes` đúng; `sha256` khớp với tính độc lập; `read_text(ref, 500, 510)` trả đúng 11 dòng 500..510.
- [ ] AC6. Id artifact có ký tự đường dẫn (`..\\x`, `C:\\x`, `/x`) bị từ chối. Không có file tạm nào còn lại sau `put` thành công hoặc thất bại (liệt kê thư mục).
- [ ] AC7. `replay` chuỗi event fixture ra state bằng state mong đợi trong fixture. Event có `schema` lớn hơn bản hỗ trợ → `UnsupportedSchemaError`.
- [ ] AC8. `subscribe(from_seq=k)` có producer ghi đồng thời: consumer nhận đúng chuỗi `seq` từ k tới cuối, không lặp, không thiếu (so sánh với `read()`).
- [ ] AC9. File JSONL (nếu backend là JSONL) chỉ dùng `\n`, không có `\r\n` (kiểm byte).
- [ ] AC10. `python -m pytest python/tests/unit/runtime python/tests/integration/runtime -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass (module trong `python/runtime` không bị lớp thấp hơn import).
- [ ] AC11. Event loại lạ có `ignorable: true` bị bỏ qua khi đọc; loại lạ không có cờ → từ chối đọc với lỗi riêng; mở file có version cũ hơn tạo file thế hệ mới, file cũ giữ nguyên từng byte (ADR-034).

## 8. Testing

- **Unit:** append/read/last_seq; envelope và `seq`; loại event lạ; payload quá lớn; redaction (secret ở nhiều vị trí); serialize tất định (ghi cùng payload hai lần cho cùng byte); artifact put/read/stat/giới hạn/id độc hại; replay với fixture; schema không hỗ trợ; `subscribe` với producer đồng thời (asyncio).
- **Integration:** test crash dùng process con thật (`subprocess.Popen` + `kill()`), lặp 20 lần với thời điểm kill ngẫu nhiên có seed cố định; test hiệu năng so với số đo Step 004 (đánh dấu `@pytest.mark.slow` nếu > 5 giây).
- **Lệnh:** `python -m pytest python/tests/unit/runtime python/tests/integration/runtime -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** mở file event của một session mẫu bằng trình soạn thảo, xác nhận đọc được, không có secret và không có CRLF.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 15 và AC11 (cờ ignorable, version định dạng event log, không xoá event) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn A, khối P2 |
