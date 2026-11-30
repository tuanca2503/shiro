# Step 060 – Nén context và handoff; chốt OQ-24

> **Giai đoạn:** E — Nâng cao · **Khối:** P4 — Coding Workflow · **Phân loại:** Core · **Ánh xạ:** [context-and-memory](../../architecture/context-and-memory.md) §4.3, §8; OQ-12, OQ-24; ADR-016, ADR-023; ADR-034; ADR-036; ADR-038
> **Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md) · **Cập nhật:** 2026-11-30

## 1. Objective

Khi lượng token ước tính của request vượt ngưỡng theo model, runtime tự nén lịch sử một cách tất định: các lượt cũ trong L5 được thay bằng một bản tóm tắt có cấu trúc đặt vào L4, còn L0–L3 giữ nguyên từng byte. Tóm tắt thất bại thì cắt cơ học; nén xong vẫn tràn thì handoff sang job tiếp nối; không handoff được thì `failed: context_exhausted`. Model tóm tắt được chọn bằng thí nghiệm trên eval và chốt bằng ADR đóng OQ-24.

## 2. Description

[context-and-memory.md](../../architecture/context-and-memory.md) §4.3: kích hoạt khi token ước tính vượt ngưỡng (ví dụ 70% context window, giá trị theo OQ-12); giữ L0–L3; tóm tắt gồm việc đã làm, file đã sửa, quyết định, bằng chứng, việc còn lại. ADR-016: nén context là chức năng runtime, không phải skill; model không gọi được và không bỏ qua được. Step 036 đã có cắt cơ học khi gần tràn; Step này thêm tóm tắt có cấu trúc và handoff.

Thiết kế giảm phần việc giao cho model. Các trường suy ra được từ event (file đã sửa, bằng chứng, failure memory) do runtime điền tất định; model chỉ viết các trường cần diễn giải (việc đã làm, quyết định, việc còn lại). Nhờ vậy danh sách file đã sửa luôn đúng, và chất lượng phụ thuộc model chỉ nằm ở phần diễn giải.

Tóm tắt gửi lịch sử (có code) tới một model. Theo ADR-023, người dùng kiểm soát việc gửi code bằng cách chọn provider, nên model tóm tắt không được đưa code tới một provider mà người dùng chưa chọn cho việc này. OQ-24 khuyến nghị model nhỏ cùng provider; Step này đo trước rồi mới chốt (Task 1–4), dùng eval runner của Step 044.

**Trong phạm vi:** thí nghiệm OQ-24 và ADR; `should_compact`, `compact`; schema tóm tắt; fallback cơ học; handoff; event `context_compacted`; dựng lại L4 khi resume; chỉ số nén trong session report.

**Ngoài phạm vi:**
- Nội dung failure memory: [Step 066](STEP_066_failure_memory_no_progress.md). Step này chừa mục và giữ nguyên khi có dữ liệu.
- Memory dài hạn: [Step 088](STEP_088_long_term_memory.md).
- Kiểm tra "không mất mục tiêu sau khi nén" trên toàn eval: [Step 064](STEP_064_phase4_exit_m4.md).

## 3. Tasks

**Thí nghiệm OQ-24** (chạy trên bản hiện thực có cờ cấu hình chọn bộ tóm tắt):

1. Ứng viên: (a) provider có `tier: small` cùng `base_url` với provider đang chạy job (khuyến nghị của OQ-24, code vẫn đi tới đúng nơi người dùng đã chọn); (b) chính provider đang chạy job; (c) đối chứng không dùng model: chỉ các trường tất định cộng cắt cơ học. Model chạy job: ≥2 provider trong cấu hình, ưu tiên hai model đã dùng ở baseline Step 012. Ứng viên (a) không có trong cấu hình của một model thì ghi "không áp dụng".
2. Tập task: các task nhãn "tác vụ dài" của eval v0. Để mỗi lần chạy có ít nhất một lần nén, đặt ngưỡng thí nghiệm thấp hơn mặc định (ví dụ 40% context window) và ghi rõ trong báo cáo. Nếu nhóm này có ít task hơn số tối thiểu đặt ở Step 012, bổ sung task ở repo eval trước ([ISSUES I-12](../ISSUES.md#i-12), [I-13](../ISSUES.md#i-13)).
3. Giao thức (benchmark §6): mỗi tổ hợp (model chạy job × ứng viên) chạy ≥3 lần, cùng commit, cùng ngân sách, cùng cấu hình khác. Đo: task success rate (chỉ số chính), false completion rate, số lần nén, tỷ lệ `context_exhausted`, token và chi phí của riêng bước tóm tắt, thời gian tóm tắt, cache hit rate của lượt ngay sau nén, và tỷ lệ trường tóm tắt sai so với dữ liệu tính từ event.
4. Luật quyết định (ghi vào báo cáo trước khi chạy): loại ứng viên có false completion > 0. Trong số còn lại, chọn ứng viên có success rate cao nhất; nếu chênh lệch không vượt khoảng dao động quan sát được giữa các lần chạy, chọn ứng viên có chi phí tóm tắt thấp nhất. Ghi báo cáo `docs/research/oq24-compaction-summarizer.md` (cấu hình, bảng trung bình và khoảng dao động, id các lần chạy) và ADR mới (số kế tiếp trong decisions.md) đóng OQ-24; cập nhật open-questions.md và context-and-memory.md §4.3.

**Hiện thực:**

5. Trong `python/context/compaction.py`, hiện thực `should_compact(estimate, profile, config)`: ngưỡng là tỷ lệ của `context_window` theo từng model (cấu hình; mặc định theo ADR đóng OQ-12). Ước lượng token bằng `tokens.py` của Step 036 (tokenizer của provider nếu có, nếu không thì heuristic thiên về an toàn).
6. Điểm kích hoạt chỉ có hai: Context Manager kiểm tra trong `build` trước mỗi lượt gọi model, và khi adapter báo `context_overflow` (model-provider §8: nén rồi thử lại một lần). Không có tool nào để model gọi, tắt hay hoãn việc nén.
7. Hiện thực `compact(job_id, reason) -> CompactionResult`:
   - Chọn các lượt cũ nhất của L5 để thay; giữ K lượt gần nhất (cấu hình); không tách cặp `tool_call` / `tool_result`.
   - Điền tất định từ event: `files_modified` (từ `tool_result` của tool ghi, sửa, xoá, di chuyển file), `evidence` (`verdict_recorded`, gate đã chạy, exit code, tham chiếu artifact), `failure_memory` (khi đã có `attempt_recorded` của Step 066).
   - Gọi model tóm tắt theo ADR đóng OQ-24 cho các trường `done`, `decisions`, `remaining`. Đầu vào là các lượt bị thay, đóng khung là dữ liệu không tin cậy (Step 036), kèm job brief để tham chiếu. Đầu ra phải khớp schema JSON; prompt đặt ở `python/runtime/defaults/prompts/compaction.md`.
   - L4 mới = tóm tắt có cấu trúc (5 mục bắt buộc: việc đã làm, file đã sửa, quyết định, bằng chứng, việc còn lại; thêm mục failure memory khi có) cộng trạng thái task (Progress của Step 058). Tóm tắt được lưu thành artifact; L5 chỉ còn K lượt giữ lại.
   - Phát `context_compacted{job, reason, replaced_seq_range, tokens_before, tokens_after, summarizer, summary_ref, fallback}`; `summarizer` ghi id provider và model đã dùng.
8. Chỉ dùng provider có trong cấu hình của người dùng. Bộ tóm tắt ở `base_url` khác provider của job chỉ được dùng khi người dùng khai báo tường minh trong cấu hình; không bao giờ tự chọn (ADR-023). Provider và model tóm tắt hiện trong `status()` và trong event `model_called`, như provider chính.
9. Tóm tắt thất bại (lỗi provider sau khi hết retry, timeout, JSON sai schema sau một lần yêu cầu sửa) → cắt cơ học các lượt cũ nhất bằng cơ chế của Step 036, vẫn giữ L0–L4; `fallback = "mechanical"`; job chạy tiếp.
10. Nén xong mà ước lượng vẫn vượt giới hạn cứng (`context_window` trừ `max_output`) → handoff: Runtime kết thúc job hiện tại và tạo job tiếp nối có cùng `goal`, `acceptance`, `scope`, `gates` (L3 không đổi), L4 làm `context_refs`, ngân sách bằng phần còn lại của job cũ (không cấp mới), và trường `continuation_of`. Job cũ kết thúc `failed`, `reason = context_exhausted`, kèm `handoff_to` `[ĐỀ XUẤT · ISSUES I-23]`; chỉ số của Step 044 tính cả chuỗi là một task. Không handoff được (đã đạt số handoff tối đa theo cấu hình, hết ngân sách, hoặc riêng L0–L4 đã vượt ngưỡng) → `failed: context_exhausted`, không tạo job mới.
11. Resume (Step 039): L4 dựng lại từ `context_compacted` và artifact tóm tắt; không gọi lại model tóm tắt.
12. Lời gọi model tóm tắt phát `model_called` có `purpose: compaction` và tính vào ngân sách của job (Step 027). Bổ sung vào session report của Step 044: số lần nén, token trước/sau, chi phí tóm tắt, số lần fallback, số handoff.
13. Viết test theo mục 8.
14. Theo ADR-034, nén không phá dữ liệu: bản tóm tắt thay một đoạn trong phần model nhìn thấy, event gốc vẫn nằm trong log và được tham chiếu; trước khi tóm tắt, cắt output tool lớn theo đầu, giữa, cuối; nén khi gần đầy context và khi provider trả `context_window_exceeded` (nén rồi thử lại đúng một lần); ghi event bắt đầu và kết thúc nén để crash giữa chừng phát hiện được khi resume.
15. Theo ADR-038: khi token ước tính vượt `compaction.precompute_ratio` của ngưỡng (mặc định 0,85 `[ĐỀ XUẤT]`), chạy tóm tắt ở nền cho đoạn sẽ bị nén, không chặn lượt hiện tại. Tới ngưỡng thì dùng bản đã tính nếu nó vẫn phủ đúng đoạn cần nén, không thì tóm tắt lại. Schema tóm tắt có mục định danh giữ nguyên văn (đường dẫn, tên hàm, id job, lệnh); prompt tóm tắt cấm diễn đạt lại các định danh này.

## 4. Technical Requirements

**Interface:**

```python
@dataclass(frozen=True)
class CompactionSummary:
    done: tuple[str, ...]
    files_modified: tuple[str, ...]      # tất định, từ event
    decisions: tuple[str, ...]
    evidence: tuple[EvidenceRef, ...]    # tất định, từ event
    remaining: tuple[str, ...]
    failure_memory: tuple[FailureMemoryEntry, ...] = ()

@dataclass(frozen=True)
class CompactionResult:
    reason: Literal["threshold", "context_overflow"]
    fallback: Literal["none", "mechanical"]
    tokens_before: int
    tokens_after: int
    summary_ref: ArtifactRef | None
    handoff_required: bool

def should_compact(estimate: int, profile: ModelProfile, config: CompactionConfig) -> bool: ...

class ContextManager:  # mở rộng Step 036
    def compact(self, job_id: str, reason: str) -> CompactionResult: ...
```

**Hành vi:**
- Bất biến: phần L0–L3 của request (sau serialize tất định) trước và sau nén giống nhau từng byte; danh sách tool không đổi (ADR-005).
- Kích hoạt tất định: cùng chuỗi event và cùng ước lượng cho cùng thời điểm nén.
- Mỗi lượt nén tối đa một lần. Nén mà không giảm token (`tokens_after ≥ tokens_before`) được coi là thất bại và chuyển sang bước handoff.

**Xử lý lỗi:** như Task 9 và 10. Không ghi được artifact tóm tắt → giữ nguyên L4/L5 và để lỗi của Step 019 lan lên.

**Bảo mật:**
- Đầu vào của model tóm tắt đã qua redaction; file bí mật vốn đã bị tool đọc bỏ qua (ADR-023), còn output lệnh luôn đi qua Redactor ([ISSUES I-22](../ISSUES.md#i-22)).
- Tóm tắt là dữ liệu do model sinh: đặt trong L4 có đóng khung, không được nâng thành chỉ thị.

**Giới hạn và hiệu năng:**
- Tóm tắt có giới hạn token đầu ra (cấu hình); `files_modified` quá dài thì rút gọn kèm tham chiếu artifact.
- Một lần nén, không tính thời gian gọi model, < 200 ms với lịch sử 2000 lượt.

## 5. Dependencies

**Step phụ thuộc:**
- [Step 006 – Nghiên cứu T4: context và repo lớn](STEP_006_research_context_large_repo.md): đề xuất cách nén và đầu vào cho OQ-24.
- [Step 026 – Model Registry v0 (P2-06)](STEP_026_model_registry.md): phân giải provider tóm tắt theo tier và `base_url` trong danh sách provider của người dùng, `context_window`, `max_output`, giá, `active()` để hiển thị provider đang dùng.
- [Step 036 – Context Manager v0 (P2-08)](STEP_036_context_manager_v0.md): tầng L0–L5, ước lượng token, đóng khung dữ liệu, cắt cơ học.
- [Step 044 – Chỉ số từ event log và eval runner](STEP_044_metrics_eval_runner.md): eval runner cho thí nghiệm, chỉ số và session report.

**Cổng giai đoạn:** [Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](STEP_057_phase3_exit_m3.md).

**Quyết định cần có:** OQ-12 (ngưỡng nén, số handoff tối đa, Step 012); OQ-24 (chốt trong Step này); trường `handoff_to` và `continuation_of` ([ISSUES I-23](../ISSUES.md#i-23), Step 010 chốt trước khi code).

**Công cụ / môi trường:** Windows; model thật cho thí nghiệm (qua eval runner, hoặc test `@pytest.mark.live`); ScriptedProvider cho unit test.

## 6. Expected Deliverables

| Loại | Đường dẫn | Mô tả |
|---|---|---|
| Module | `python/context/compaction.py` | `should_compact`, `compact`, trường tất định, fallback |
| Module | `python/runtime/` (cập nhật) | Handoff, `continuation_of`, chỉ số nén trong session report |
| Prompt | `python/runtime/defaults/prompts/compaction.md` | Prompt của model tóm tắt |
| Schema | Schema JSON của `CompactionSummary` (vị trí theo quy ước Step 016) | Kiểm đầu ra của model tóm tắt |
| Test | `python/tests/unit/context/test_compaction.py`, `python/tests/integration/context/test_handoff.py` | Unit và integration test |
| Báo cáo | `docs/research/oq24-compaction-summarizer.md` | Kết quả thí nghiệm OQ-24 |
| Tài liệu | `docs/design/decisions.md` (ADR mới), `docs/open-questions.md`, `docs/architecture/context-and-memory.md` | Đóng OQ-24 |

## 7. Acceptance Criteria

- [ ] AC1. Báo cáo OQ-24 có bảng (≥2 model chạy job × 3 ứng viên × ≥3 lần) với trung bình và khoảng dao động của mọi chỉ số ở Task 3, và kết luận đúng luật ở Task 4 (kiểm lại được từ bảng). ADR đóng OQ-24 tồn tại; dòng OQ-24 trong open-questions.md trỏ tới ADR đó.
- [ ] AC2. Kịch bản scripted vượt ngưỡng lần đầu ở lượt k → đúng một `context_compacted` (`reason = threshold`) ở lượt k, không có ở các lượt trước; kịch bản luôn dưới ngưỡng → 0 event.
- [ ] AC3. Assertion của ScriptedProvider: phần L0–L3 serialize ở lượt k+1 giống từng byte lượt k−1; danh sách tool giống hệt.
- [ ] AC4. L4 sau nén có đủ 5 mục bắt buộc, cộng mục failure memory khi fixture có `attempt_recorded`; `files_modified` bằng đúng tập tính độc lập từ event của fixture.
- [ ] AC5. Ba kiểu lỗi tóm tắt (exception provider, timeout, JSON sai schema) đều cho `fallback = "mechanical"`; L0–L4 còn nguyên; job chạy tiếp tới `finish`.
- [ ] AC6. Kịch bản vẫn tràn sau nén: job cũ kết thúc `failed` / `context_exhausted` có `handoff_to`; job tiếp nối có `goal`, `acceptance`, `scope`, `gates` giống job cũ và ngân sách bằng đúng phần còn lại. Đạt số handoff tối đa → `failed: context_exhausted`, không có job mới.
- [ ] AC7. Adapter giả trả `context_overflow` một lần → nén rồi thử lại đúng một lần; trả hai lần liên tiếp → đi nhánh handoff.
- [ ] AC8. Kill process sau `context_compacted` rồi resume: request lượt kế tiếp giống từng byte request của lần chạy không bị kill; model tóm tắt không bị gọi lại (đếm lời gọi).
- [ ] AC9. Cấu hình chỉ có provider tóm tắt ở `base_url` khác mà người dùng không khai báo cho việc tóm tắt → không gọi provider đó; dùng ứng viên (b) hoặc fallback cơ học theo ADR. `status()` và `model_called` ghi đúng provider tóm tắt đã dùng.
- [ ] AC10. Registry không có tool nào liên quan tới nén; model giả gọi `compact` nhận `unknown_tool`, và việc nén vẫn diễn ra đúng lượt k.
- [ ] AC11. Session report của fixture có số lần nén, token trước/sau, chi phí tóm tắt; chi phí này có trong usage của job.
- [ ] AC12. `python -m pytest python/tests/unit/context python/tests/integration/context -q` pass; `ruff check .` và `ruff format --check .` sạch; test phân lớp của Step 016 pass.
- [ ] AC13. Sau nén, event gốc vẫn đọc được trong log và request kế tiếp dùng bản tóm tắt; lỗi `context_window_exceeded` giả lập dẫn tới đúng một lần nén và một lần thử lại; crash giữa lúc nén để lại dấu phát hiện được khi resume (ADR-034).
- [ ] AC14. Với ngưỡng thấp trong test: bản tóm tắt nền xong trước ngưỡng → lượt nén không gọi model tóm tắt thêm; lịch sử đổi khiến bản tính sẵn không còn phủ đúng → tóm tắt lại; mọi định danh trong danh sách kiểm có mặt nguyên văn trong tóm tắt (ADR-038).

## 8. Testing

- **Unit:** `should_compact` theo bảng model × ngưỡng; chọn lượt (không tách cặp tool call); trường tất định; ba kiểu lỗi tóm tắt; chọn provider tóm tắt theo cấu hình; resume; assertion của ScriptedProvider theo testing/strategy §4 (L0–L3 không mất sau khi nén, job brief luôn có mặt).
- **Integration:** handoff với Runtime thật và ScriptedProvider; ngân sách của chuỗi job.
- **Live:** thí nghiệm OQ-24 qua eval runner (Step 044), không chạy trong CI; một test smoke `@pytest.mark.live` cho model tóm tắt đã chọn.
- **Lệnh:** `python -m pytest python/tests/unit/context python/tests/integration/context -q`; `ruff check .`; `ruff format --check .`.
- **Kiểm tra thủ công:** đọc artifact tóm tắt của 3 lần chạy thí nghiệm; xác nhận không có secret, mục tiêu và tiêu chí không bị diễn giải sai.

## 9. Status

**Trạng thái:** NOT_STARTED

**Bằng chứng:** —

| Ngày | Trạng thái | Ghi chú / bằng chứng |
|---|---|---|
| 2026-11-28 | NOT_STARTED | Tạo Step |
| 2026-11-30 | NOT_STARTED | Theo ADR-034: thêm task 14 và AC13 (nén không phá dữ liệu, nén khi tràn context) |
| 2026-11-30 | NOT_STARTED | Theo ADR-036: giai đoạn E, khối P4 |
| 2026-11-30 | NOT_STARTED | Theo ADR-038: thêm task 15 và AC14 (tóm tắt tính sẵn ở nền, giữ định danh) |
