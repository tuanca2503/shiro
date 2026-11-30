# Kiến trúc tổng thể

> Draft 0.1 · 2026-11-28 · Liên quan: toàn bộ ADR

## 1. Purpose

Mô tả các thành phần của Shiro, ranh giới trách nhiệm, cách giao tiếp và luồng hoạt động chính. Đây là điểm vào cho mọi tài liệu thành phần.

## 2. Scope

Trong phạm vi: harness của coding agent dùng nội bộ, giao tiếp qua HTTP API, chạy trên Windows, hỗ trợ nhiều provider, mở rộng bằng plugin (tool, team, provider, skill, hook).

Ngoài phạm vi:
- Huấn luyện hoặc fine-tune model `[THỐNG NHẤT]`.
- IDE extension `[THỐNG NHẤT · ADR-002]`.
- CLI và hỗ trợ Linux/macOS/WSL2 ở giai đoạn hiện tại. Cả hai vẫn nằm trong khung dài hạn; chỉ giữ thư mục dự trù (§10) `[THỐNG NHẤT · ADR-022]`.
- Autocomplete, và dùng nền tảng workflow low-code làm runtime `[ĐỀ XUẤT · ADR-021]`.

## 3. Responsibilities — yêu cầu hệ thống

`[THỐNG NHẤT]`:
- Dùng nội bộ (ADR-002).
- Giao diện hiện tại là HTTP API, nền tảng hiện tại là Windows. CLI và đa nền tảng làm sau (ADR-022).
- Tự viết lõi (ADR-001). Dùng Python để dựng khung (ADR-003).
- Hỗ trợ nhiều provider, không phụ thuộc cố định vào Claude hay GPT, đổi model theo từng nhiệm vụ.
- Agent chạy cục bộ. Cấu hình là danh sách provider (`base_url`, `model`, `api_key`); model local chỉ là một provider. Người dùng chọn provider để kiểm soát việc gửi code; Shiro hiển thị provider đang dùng và mặc định bỏ qua file bí mật (ADR-023).
- Tool là plugin phát triển độc lập. Lõi chỉ nạp metadata. Model khám phá tool theo tầng: nhóm → danh sách tool → schema chi tiết (ADR-004).
- Hỗ trợ tool riêng của tổ chức.
- Đa tác nhân phân cấp PM → team → worker. Team là plugin. Người dùng có thể chỉ định team (ADR-009).
- Lõi mở rộng được tối đa, không bó buộc.
- Chạy được tác vụ dài và repo lớn. Dùng terminal và filesystem. Build, test, debug. Theo dõi trạng thái. Tự đánh giá kết quả. Phê duyệt hành động nguy hiểm.
- Không tuyên bố hoàn thành khi chưa có bằng chứng kiểm thử. Không sửa file không liên quan. Không lặp lại cách sửa đã thất bại. Biết dừng và hỏi người.

Nguyên tắc kiến trúc:
1. Lõi nhỏ và ổn định; mọi năng lực nghiệp vụ là plugin. `[ĐỀ XUẤT]`
2. Tách rõ Agent Core, Runtime, Tools, Skills và Model Provider (xem §4.2).
3. Model quyết định *làm gì*; runtime kiểm soát *được phép gì, theo thứ tự nào, khi nào dừng*. `[ĐỀ XUẤT · ADR-014]`
4. Mặc định chọn cách đơn giản nhất là một agent; chỉ nâng lên đa tác nhân khi cần. `[ĐỀ XUẤT · ADR-011]`
5. Hoàn thành nghĩa là có bằng chứng thực thi. `[THỐNG NHẤT về nguyên tắc · cơ chế theo ADR-017]`
6. Giữ phần đầu của prompt ổn định để tận dụng prompt cache. `[ĐỀ XUẤT · ADR-005]`

## 4. Architecture

### 4.1 Sơ đồ khối `[ĐỀ XUẤT]`

```mermaid
flowchart TB
  CL[Client]
  API["HTTP API<br/>(CLI: dự trù)"]
  subgraph Kernel["Kernel (lõi)"]
    RT["Agent Runtime<br/>session · job · event log · scheduler · budget"]
    AC["Agent Core<br/>vòng lặp agent"]
    CTX[Context Manager]
    PLN[Planning & Workflow Engine]
    EVA[Evaluation Engine]
    PERM[Permission Gate]
    EXE["Execution Engine<br/>process · workspace · worktree"]
    PLT["Platform layer<br/>Windows (POSIX: dự trù)"]
    subgraph REG[Registries]
      TR[Tool Registry]
      TMR[Team Registry]
      MR[Model Registry]
      SR[Skill Registry]
      HB[Hook Bus]
    end
  end
  subgraph Plugins["Plugins — phát triển độc lập, kể cả bản đi kèm (python/plugins/)"]
    TG["Tool groups<br/>Python / MCP<br/>gồm cả tool điều khiển"]
    TM[Teams]
    PA[Provider adapters]
    SK[Skills]
    HK[Hooks]
  end
  LLM[("LLM APIs<br/>Anthropic · OpenAI · Gemini · vLLM")]

  CL -->|HTTP| API --> RT
  RT --> AC
  RT --> PLN
  AC --> CTX
  TR --> PERM
  EVA --> PERM
  AC --> TR
  AC --> MR
  TR --> EXE
  EVA --> EXE
  EXE --> PLT
  AC --> EVA
  PLN --> EVA
  TG -. manifest .-> TR
  TM -. manifest .-> TMR
  PA -. adapter .-> MR
  SK -. SKILL.md .-> SR
  HK -. đăng ký .-> HB
  MR --> PA --> LLM
```

### 4.2 Ranh giới thành phần

| Thành phần | Là gì | Không phải là | Tài liệu |
|---|---|---|---|
| HTTP API | Lớp giao diện hiện tại: nhận request, stream event, nhận phê duyệt. CLI là client dự trù dùng cùng tập thao tác | Không chứa logic nghiệp vụ | agent-runtime.md §5 |
| Agent Core | Vòng lặp: lắp context → gọi model → xử lý tool call → quan sát → lặp hoặc dừng | Không biết team, workflow hay provider cụ thể | agent-core.md |
| Agent Runtime | Quản lý session, job, event log, plugin, scheduler, ngân sách, hook | Không gọi model trực tiếp | agent-runtime.md |
| Model Provider | Adapter chuẩn hoá API từng hãng + registry hồ sơ model | Không chứa prompt nghiệp vụ | model-provider.md |
| Context & Memory | Quyết định cái gì vào context mỗi lượt; nén; nhớ lỗi đã thử | Không lưu trạng thái job | context-and-memory.md |
| Planning Engine | Schema kế hoạch, task DAG, workflow engine, tiến độ | Không tự lập kế hoạch: agent lập, engine kiểm tra và thực thi luồng | planning-engine.md |
| Tool System | Hợp đồng plugin tool, registry, khám phá, validate, dispatch | Không tự chạy process | tool-system.md |
| Skills System | Nạp gói tri thức và quy trình khi cần | Không thực thi; không thay thế tool hay runtime | skills-system.md |
| Execution Engine | Chạy process, quản lý workspace và worktree, checkpoint | Không quyết định quyền | execution-engine.md |
| Platform layer | Bọc mọi thao tác phụ thuộc hệ điều hành: shell, kill cây process, đường dẫn, encoding. Hiện chỉ có Windows | Không chứa chính sách; không biết tới tool | execution-engine.md §4.4 |
| Multi-Agent | Cơ chế delegate, team, worker, chạy đồng thời | Không có vòng lặp riêng; dùng lại Agent Core | multi-agent.md |
| Evaluation Engine | Kiểm chứng job bằng bằng chứng; phát hiện không tiến triển | Không phải benchmark sản phẩm | evaluation-engine.md |
| Security | Chính sách quyền, phê duyệt, secrets, sandbox, audit | — | security.md |

## 5. Interfaces

- **Client ↔ Runtime:** HTTP API (ADR-022). `[THỐNG NHẤT · ADR-024]`: bind `127.0.0.1`; SSE cho event; phê duyệt bằng `POST` riêng; bắt buộc token cho mọi endpoint (process do agent chạy không đọc được token); bắt buộc kiểm tra `Origin`/`Host`.
- **Trong lõi:** lời gọi Python qua interface tường minh (`design/contracts.md`).
- **Lõi ↔ plugin:** manifest + JSON Schema. Plugin chạy trong process (Python) hoặc ngoài process qua MCP `[ĐỀ XUẤT · ADR-006]`. Định dạng manifest: JSON `[THỐNG NHẤT · ADR-031]`.
- **Agent ↔ agent:** chỉ qua Job (delegate) và artifact `[ĐỀ XUẤT · ADR-012]`.
- **Quan sát:** mọi thay đổi trạng thái được ghi thành event; hook đăng ký trên Hook Bus `[ĐỀ XUẤT · ADR-015]`.

## 6. Dependencies

- Bên ngoài: API của các provider, git, ripgrep (đề xuất), các MCP server do người dùng cấu hình.
- Nguyên tắc: dependency tối thiểu, ghim version (ADR-019); không dùng thư viện gộp provider (ADR-007).

## 7. Data Flow

```mermaid
flowchart LR
  U[Yêu cầu] --> S[Session]
  S --> J0[Job gốc]
  J0 -->|cấp 0| A[Agent đơn]
  J0 -->|cấp 1–2| W[Workflow + delegate]
  W --> J1[Job con] --> A2[Agent con trong worktree]
  A --> E[Evaluation]
  A2 --> E
  E -->|pass| R[Kết quả + bằng chứng]
  E -->|fail| L{Còn ngân sách<br/>và có tiến triển?}
  L -->|có| A
  L -->|không| H[Dừng, báo người]
```

Sequence chi tiết: `design/lifecycle-and-data-flow.md`.

## 8. Failure Handling

Lỗi được phân thành bốn loại:

| Loại lỗi | Cách xử lý |
|---|---|
| Lỗi provider | Thử lại có kiểm soát |
| Lỗi tool | Trả về cho model dưới dạng kết quả có cấu trúc |
| Lỗi chính sách | Từ chối hoặc hỏi người |
| Lỗi hệ thống | Dừng job, giữ event log để resume |

Không có vòng lặp vô hạn: mọi job đều có giới hạn lượt, ngân sách và cơ chế phát hiện không tiến triển.

## 9. Security Considerations

Chi tiết trong `security.md`. Tóm tắt:
- Quyền cấp theo hiệu ứng (effects) của tool.
- Giới hạn phạm vi đường dẫn.
- Phê duyệt hành động rủi ro.
- Cô lập secrets.
- Nội dung repo và output của tool là dữ liệu, không phải chỉ thị.
- Job con không có quyền vượt job cha.

## 10. Implementation Considerations

- Xây theo thứ tự: agent đơn → tool plugin → delegate một tầng → team/PM (`planning/roadmap.md`).
- Mọi thành phần phải kiểm thử được với provider giả.
- Lõi không gọi API riêng của hệ điều hành; mọi thao tác phụ thuộc OS đi qua lớp `platforms/` (package `shiro.platforms`). Hiện chỉ hiện thực Windows, shell mặc định `powershell.exe` 5.1 (ADR-022, ADR-026).
- Bố cục khung code, gồm các thư mục dự trù `[THỐNG NHẤT · ADR-022, ADR-030]`. Thư mục `python/` chính là package `shiro` (bố cục phẳng, ADR-030):

```
python/                     # package `shiro` (tên theo ADR-029, bố cục theo ADR-030)
├── pyproject.toml          # khai package-dir: shiro → python/; danh sách package con
├── requirements.txt        # dependency lúc chạy (ADR-019)
├── requirements-dev.txt    # test, lint (ADR-019)
├── README.md, .gitignore   # hướng dẫn dev; ignore của project Python
├── bench/                  # eval runner, test chọn tool; không thuộc package
├── scripts/                # check.ps1, check_docs.py, script nghiên cứu; không thuộc package
├── core/                   # Agent Core
├── runtime/                # Agent Runtime
├── providers/              # Model Provider
├── context/                # Context & Memory
├── planning/               # Planning & Workflow Engine
├── tools/                  # Tool System
├── skills/                 # Skills System
├── execution/              # Execution Engine
├── evaluation/             # Evaluation Engine
├── security/               # Permission Gate, redaction
├── multi_agent/            # Multi-Agent (Phase 6)
├── plugins/                # plugin đi kèm, KHÔNG thuộc lõi: <kind>/<name>/ có manifest.json (ADR-037)
│   ├── tool_group/         # operating_system, search, git, shell, agent, discovery…
│   ├── provider/           # openai_compatible, anthropic, gemini
│   ├── team/               # code, test, analysis
│   └── skill/, context_strategy/, sandbox/, eval_gate/, hook/, workflow/
├── interfaces/
│   ├── http/               # giao diện hiện tại (P2-14)
│   └── cli/                # DỰ TRÙ — chỉ có README cảnh báo, không can thiệp
├── platforms/              # không đặt tên `platform`: trùng module chuẩn của Python
│   ├── windows/            # nền tảng hiện tại (P2-09)
│   └── posix/              # DỰ TRÙ (Linux, macOS, WSL2) — chỉ có README cảnh báo, không can thiệp
└── tests/                  # pytest; không phải package con, không vào wheel
```

- Mỗi subpackage ứng với một tài liệu thành phần; docstring của `__init__.py` trỏ tới tài liệu đó.
- `cli/` và `posix/` không có `__init__.py` và không nằm trong danh sách package của `pyproject.toml`.
- Package con mới phải thêm vào danh sách `packages` trong `python/pyproject.toml`; tên không được trùng module chuẩn của Python (ADR-030).
- Dependency: `python/requirements.txt` (lúc chạy) và `python/requirements-dev.txt` (test, lint), ghim version và hash theo ADR-019.
- Gần như mọi thứ là plugin `[THỐNG NHẤT · ADR-035]`. Lõi cố định gồm vòng lặp agent, event log, plugin loader và registry, cấu hình, HTTP API, Permission Gate, Redactor và xử lý secret; plugin chỉ thêm luật chặt hơn, không nới. Các loại plugin: `tool-group`, `team`, `skill`, `hook`, `workflow`, `provider`, `context-strategy`, `eval-gate`, `sandbox`.
- Lõi không chứa code của tool hay plugin đi kèm nào `[THỐNG NHẤT · ADR-037]`. Plugin đi kèm nằm ở `python/plugins/<kind>/<name>/`, chỉ import `shiro.contracts`; lõi không import gì từ `python/plugins/` (test phân lớp). `plugins/` không nằm trong danh sách package của lõi; loader nạp theo đường dẫn, và bản đóng gói mang thư mục này theo dạng dữ liệu của package (Step 095).
- Thứ tự xây theo giai đoạn A–E: lõi tối thiểu, plugin hoá và nhóm công việc, độ tin cậy, evals, nâng cao `[THỐNG NHẤT · ADR-036]` (`planning/roadmap.md`).

## 11. Open Questions

OQ-17, OQ-20. (Đã đóng: OQ-01, OQ-02, OQ-03, OQ-25, OQ-04, OQ-09 bằng ADR-023, ADR-005, ADR-010, ADR-024, ADR-026, ADR-031.)