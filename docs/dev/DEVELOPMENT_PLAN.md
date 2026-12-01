# Kế hoạch phát triển Shiro Harness

> Cập nhật 2026-11-30 · 95 Step · Nguồn: toàn bộ `docs/` (bản 0.1, commit f9d5576 và ce3a41c) và khung code (commit ba6fac9).
> Trạng thái thật của từng Step nằm trong file Step và [PROGRESS.md](PROGRESS.md). Quy ước: [README.md](README.md).

## 1. Cách đọc

- Step được sắp theo thứ tự triển khai (ADR-036): theo giai đoạn A–E, trong mỗi giai đoạn theo phụ thuộc. Đọc bảng §4 từ trên xuống là một thứ tự làm hợp lệ. Số Step chỉ là mã, không phải thứ tự.
- Mỗi giai đoạn kết thúc bằng một Step kiểm điều kiện kèm demo: A — 042, B — 094, C — 043, D — 045, E — 091. Phase P1–P7 của bản 0.1 giữ làm "khối" chức năng. Chi tiết: [PHASES.md](PHASES.md), [roadmap](../planning/roadmap.md).
- Phụ thuộc kỹ thuật, cổng giai đoạn và quyết định (OQ) cần có: [DEPENDENCIES.md](DEPENDENCIES.md).
- Vấn đề phát hiện khi lập kế hoạch và đề xuất xử lý: [ISSUES.md](ISSUES.md). Các điểm `[ĐỀ XUẤT]` trong Step chưa phải quyết định đã chốt.
- Phân loại: **Core** (bắt buộc để agent hoạt động hoặc để đáp ứng yêu cầu đã thống nhất ở mức tối thiểu), **Important** (nâng năng lực rõ rệt), **Advanced** (năng lực nâng cao; một số vẫn là yêu cầu đã thống nhất, ví dụ đa tác nhân — ADR-009).

## 2. Hiện trạng dự án

### Đã có

| Hạng mục | Hiện trạng | Bằng chứng |
|---|---|---|
| Tài liệu kiến trúc | 24 file planning bản 0.1: overview, 11 tài liệu thành phần, ADR-001..036, contracts (Proposed), lifecycle, roadmap, task breakdown, nghiên cứu, testing | commit f9d5576, ce3a41c |
| Quyết định đã chốt | ADR-001, 002 (phần nội bộ), 003 (Python), 004, 005 (khám phá tool, phương án A), 009, 010 (agent là đơn vị duy nhất), 017 (nguyên tắc), 022 (Windows + HTTP API; CLI và đa nền tảng dự trù), 023 (danh sách provider do người dùng chọn; bỏ `data_policy`), 024 (HTTP API: token bắt buộc, bind localhost), 025 (cấu hình và state chỉ ở `~/.shiro/`), 026 (shell `powershell.exe` 5.1, sandbox giai đoạn đầu), 027 (stack MVP: C#/.NET, PL/SQL Oracle, Python), 028 (chế độ mặc định `ask`), 029 (tên `shiro`, `~/.shiro/`), 030 (bố cục `python/`), 031 (JSON), 032 (`~/.shiro/`, `secrets.json`), 033 (tên Shiro Harness), 034 (cơ chế học từ DeepSeek Harness), 035 (gần như mọi thứ là plugin), 036 (giai đoạn A–E) | [decisions.md](../design/decisions.md) |
| Khung code | Project Python trong `python/`, bố cục phẳng (ADR-030): thư mục `python/` là package `shiro`, một subpackage cho mỗi thành phần, chỉ có docstring; thư mục dự trù `python/interfaces/cli/`, `python/platforms/posix/` | commit ba6fac9; bố cục đổi ngày 2026-11-28 (ADR-030) |
| Công cụ dev | pytest 9.2.0, ruff 0.17.6 ghim version + hash trong `python/requirements-dev.txt`; test khung đã bỏ (ADR-030), chưa có test nào | [Step 014](steps/STEP_014_project_skeleton.md) |
| Môi trường | Windows 10; Python 3.15 (ADR-030), venv `python/.venv` dùng 3.15.2, chưa cài dev requirements; remote GitHub `tuanca2503/shiro-harness` | kiểm tra ngày 2026-11-30 |

### Chưa có

- Mọi chức năng runtime: chưa có dòng code nghiệp vụ nào (Agent Core, Runtime, provider, tool, context, execution, evaluation, security, HTTP API).
- CI, script kiểm tra tài liệu.
- Dependency lúc chạy: `python/requirements.txt` cố ý để trống, chờ OQ-08 và ADR chọn stack HTTP (Step 003).
- Eval nội bộ, baseline, ngưỡng định lượng cho điều kiện kết thúc giai đoạn (giai đoạn D).
- Quyết định còn thiếu: OQ-08 (Step 004, cần cho giai đoạn A), OQ-12 (Step 012, giai đoạn D). OQ-09 đã đóng bằng ADR-031 (JSON). Mọi câu hỏi chủ dự án phải trả lời (OQ-01..05, 11, 18, 25) đã đóng ngày 2026-11-28.

### Cần cải tiến hoặc lưu ý

- Contracts và nhiều ADR vẫn ở trạng thái Proposed. Theo ADR-036, code giai đoạn A–C dựa trên contracts.md bản hiện tại và các ADR; Step 010 nâng contracts lên v1 ở giai đoạn D. ADR-023 bỏ `data_policy` và đổi hồ sơ model thành danh sách provider (contracts §7 đã sửa).
- Bố cục code đổi theo ADR-030: project Python trong `python/` (bố cục phẳng), tên import vẫn là `shiro` nhờ cài editable, `platform/` đổi thành `platforms/`, Python 3.15 ([ISSUES I-17](ISSUES.md#i-17) đã đóng). `python/.venv` chưa cài dev requirements; bước cài editable cần setuptools, Step 015 ghim version và hash.
- Máy dev dùng git 2.17.1 (2018) và chưa có ripgrep; pip 23.2 trên Windows cần dòng khai báo encoding trong requirements ([ISSUES I-07](ISSUES.md#i-07)).
- Khung code (P2-01) đã làm trước khi Phase 1 đóng theo yêu cầu chủ dự án ([ISSUES I-03](ISSUES.md#i-03)).
- Eval theo format Harbor có thể cần môi trường Linux, mâu thuẫn ADR-022 ([ISSUES I-01](ISSUES.md#i-01)).

## 3. Nguyên tắc phân rã

- Mỗi Step tạo ra một module hoặc kết quả kiểm thử được độc lập (thường là một hoặc vài PR).
- Nền tảng trước, nâng cao sau: không Step nào dựa vào thành phần chưa có trong các Step trước nó.
- Testing, xử lý lỗi và bảo mật nằm trong chính từng Step (mục 4, 7, 8), cộng thêm các Step tích hợp riêng: 042 (end-to-end), 043 (bảo mật), và mỗi Step kết thúc giai đoạn.
- Quyết định còn mở được biến thành Step (nghiên cứu hoặc chốt ADR) đặt trước Step cần nó; không có quyết định nào chỉ nằm trong ghi chú.
- Không đổi kiến trúc đã thống nhất. Chỗ cần bổ sung được ghi `[ĐỀ XUẤT]` và liệt kê trong ISSUES.md.

## 4. Danh sách Step

| Step | Tên | Giai đoạn | Khối | Phân loại | Phụ thuộc | Cổng | Trạng thái |
|---|---|---|---|---|---|---|---|
| [001](steps/STEP_001_docs_reconciliation.md) | Rà soát nhất quán bộ tài liệu planning (P1-01) | A | P1 | Core | — | — | COMPLETED |
| [002](steps/STEP_002_owner_decisions.md) | Chủ dự án chốt các quyết định trước Phase 2 (P1-02) | A | P1 | Core | — | — | COMPLETED |
| [003](steps/STEP_003_http_api_design.md) | Thiết kế HTTP API v0 và chọn stack HTTP | A | P1 | Core | [002](steps/STEP_002_owner_decisions.md) | — | NOT_STARTED |
| [004](steps/STEP_004_research_agent_loop_state.md) | Nghiên cứu T1: vòng lặp agent và state; chốt OQ-08 | A | P1 | Core | — | — | NOT_STARTED |
| [014](steps/STEP_014_project_skeleton.md) | Khung project và công cụ phát triển (P2-01) | A | P2 | Core | — | — | COMPLETED |
| [015](steps/STEP_015_ci_and_checks.md) | CI trên Windows, script kiểm tra và kiểm tra tài liệu | A | P2 | Core | [014](steps/STEP_014_project_skeleton.md) | — | NOT_STARTED |
| [016](steps/STEP_016_contracts_as_code.md) | Contracts as code và quy tắc phân lớp package | A | P2 | Core | [014](steps/STEP_014_project_skeleton.md), [015](steps/STEP_015_ci_and_checks.md) | — | NOT_STARTED |
| [020](steps/STEP_020_canonical_format_scripted_provider.md) | Định dạng canonical, ProviderAdapter và provider giả | A | P2 | Core | [016](steps/STEP_016_contracts_as_code.md) | — | NOT_STARTED |
| [017](steps/STEP_017_secrets_redaction_logging.md) | Secrets, redaction và logging có cấu trúc | A | P2 | Core | [014](steps/STEP_014_project_skeleton.md), [016](steps/STEP_016_contracts_as_code.md) | — | NOT_STARTED |
| [021](steps/STEP_021_provider_transport.md) | Provider transport: HTTP client, retry, lỗi chuẩn hoá, SSE, record/replay | A | P2 | Core | [003](steps/STEP_003_http_api_design.md), [017](steps/STEP_017_secrets_redaction_logging.md), [020](steps/STEP_020_canonical_format_scripted_provider.md) | — | NOT_STARTED |
| [018](steps/STEP_018_layered_config.md) | Cấu hình nhiều lớp (P2-03) | A | P2 | Core | [016](steps/STEP_016_contracts_as_code.md), [017](steps/STEP_017_secrets_redaction_logging.md) | — | NOT_STARTED |
| [095](steps/STEP_095_plugin_loader_v0.md) | Plugin loader v0: nạp plugin đi kèm từ manifest | A | P2 | Core | [016](steps/STEP_016_contracts_as_code.md), [018](steps/STEP_018_layered_config.md) | — | NOT_STARTED |
| [022](steps/STEP_022_adapter_openai_compatible.md) | Adapter openai_compatible (OpenAI, vLLM) (P2-04) | A | P2 | Core | [002](steps/STEP_002_owner_decisions.md), [021](steps/STEP_021_provider_transport.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | NOT_STARTED |
| [023](steps/STEP_023_adapter_anthropic.md) | Adapter anthropic (P2-05) | A | P2 | Core | [021](steps/STEP_021_provider_transport.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | NOT_STARTED |
| [026](steps/STEP_026_model_registry.md) | Model Registry v0 (P2-06) | A | P2 | Core | [018](steps/STEP_018_layered_config.md), [020](steps/STEP_020_canonical_format_scripted_provider.md), [023](steps/STEP_023_adapter_anthropic.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | NOT_STARTED |
| [019](steps/STEP_019_session_store.md) | Session store: event log, artifact store và replay (P2-02) | A | P2 | Core | [004](steps/STEP_004_research_agent_loop_state.md), [016](steps/STEP_016_contracts_as_code.md), [017](steps/STEP_017_secrets_redaction_logging.md) | — | NOT_STARTED |
| [027](steps/STEP_027_budget_manager.md) | Budget manager và kế toán usage (P2-13) | A | P2 | Core | [019](steps/STEP_019_session_store.md), [026](steps/STEP_026_model_registry.md) | — | NOT_STARTED |
| [028](steps/STEP_028_process_runner_windows.md) | Process runner trên Windows (P2-09 phần 1) | A | P2 | Core | [002](steps/STEP_002_owner_decisions.md), [016](steps/STEP_016_contracts_as_code.md), [017](steps/STEP_017_secrets_redaction_logging.md), [019](steps/STEP_019_session_store.md) | — | NOT_STARTED |
| [029](steps/STEP_029_workspace_path_checkpoint.md) | Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2) | A | P2 | Core | [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [028](steps/STEP_028_process_runner_windows.md) | — | NOT_STARTED |
| [092](steps/STEP_092_guard_minimal.md) | Guard tối thiểu cho giai đoạn A | A | P2 | Core | [016](steps/STEP_016_contracts_as_code.md), [017](steps/STEP_017_secrets_redaction_logging.md), [018](steps/STEP_018_layered_config.md), [029](steps/STEP_029_workspace_path_checkpoint.md) | — | NOT_STARTED |
| [031](steps/STEP_031_tool_registry.md) | Tool Registry v0 và tool điều khiển cơ bản | A | P2 | Core | [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [092](steps/STEP_092_guard_minimal.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | NOT_STARTED |
| [032](steps/STEP_032_tools_operating_system.md) | Tool group operating_system (P2-10 phần) | A | P2 | Core | [029](steps/STEP_029_workspace_path_checkpoint.md), [031](steps/STEP_031_tool_registry.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | NOT_STARTED |
| [033](steps/STEP_033_tools_search_git_read.md) | Tool group search và git chỉ đọc (P2-10 phần) | A | P2 | Core | [028](steps/STEP_028_process_runner_windows.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [031](steps/STEP_031_tool_registry.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | NOT_STARTED |
| [034](steps/STEP_034_tools_shell_run.md) | Tool shell.run (P2-10 phần) | A | P2 | Core | [028](steps/STEP_028_process_runner_windows.md), [031](steps/STEP_031_tool_registry.md), [092](steps/STEP_092_guard_minimal.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | NOT_STARTED |
| [036](steps/STEP_036_context_manager_v0.md) | Context Manager v0 (P2-08) | A | P2 | Core | [018](steps/STEP_018_layered_config.md), [019](steps/STEP_019_session_store.md), [020](steps/STEP_020_canonical_format_scripted_provider.md), [026](steps/STEP_026_model_registry.md), [031](steps/STEP_031_tool_registry.md) | — | NOT_STARTED |
| [037](steps/STEP_037_agent_core_v0.md) | Agent Core v0 (P2-07) | A | P2 | Core | [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [020](steps/STEP_020_canonical_format_scripted_provider.md), [027](steps/STEP_027_budget_manager.md), [031](steps/STEP_031_tool_registry.md), [036](steps/STEP_036_context_manager_v0.md) | — | NOT_STARTED |
| [038](steps/STEP_038_agent_runtime_v0.md) | Agent Runtime v0: session, job và phê duyệt | A | P2 | Core | [018](steps/STEP_018_layered_config.md), [019](steps/STEP_019_session_store.md), [027](steps/STEP_027_budget_manager.md), [037](steps/STEP_037_agent_core_v0.md), [092](steps/STEP_092_guard_minimal.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | NOT_STARTED |
| [040](steps/STEP_040_http_api_v0.md) | HTTP API v0 (P2-14) | A | P2 | Core | [003](steps/STEP_003_http_api_design.md), [038](steps/STEP_038_agent_runtime_v0.md) | — | NOT_STARTED |
| [041](steps/STEP_041_default_agent_prompt.md) | AgentSpec mặc định và prompt vai trò v0 | A | P2 | Core | [018](steps/STEP_018_layered_config.md), [031](steps/STEP_031_tool_registry.md), [032](steps/STEP_032_tools_operating_system.md), [033](steps/STEP_033_tools_search_git_read.md), [034](steps/STEP_034_tools_shell_run.md) | — | NOT_STARTED |
| [042](steps/STEP_042_mvp_e2e_integration.md) | Kết thúc giai đoạn A: demo end-to-end và smoke eval | A | P2 | Core | [022](steps/STEP_022_adapter_openai_compatible.md), [040](steps/STEP_040_http_api_v0.md), [041](steps/STEP_041_default_agent_prompt.md) | — | NOT_STARTED |
| [024](steps/STEP_024_adapter_gemini.md) | Adapter gemini (P2-05) | B | P2 | Important | [021](steps/STEP_021_provider_transport.md), [095](steps/STEP_095_plugin_loader_v0.md) | Step 042 | NOT_STARTED |
| [046](steps/STEP_046_research_extension_trust.md) | Nghiên cứu T9: ranh giới mở rộng và tin cậy plugin; chốt OQ-15 | B | P3 | Core | — | — | NOT_STARTED |
| [047](steps/STEP_047_plugin_loader.md) | Plugin loader và validate manifest (P3-01) | B | P3 | Core | [018](steps/STEP_018_layered_config.md), [031](steps/STEP_031_tool_registry.md), [046](steps/STEP_046_research_extension_trust.md), [095](steps/STEP_095_plugin_loader_v0.md) | Step 042 | NOT_STARTED |
| [048](steps/STEP_048_tool_discovery.md) | Giao thức khám phá tool: meta-tool và tool_search (P3-02) | B | P3 | Core | [002](steps/STEP_002_owner_decisions.md), [036](steps/STEP_036_context_manager_v0.md), [047](steps/STEP_047_plugin_loader.md) | Step 042 | NOT_STARTED |
| [050](steps/STEP_050_plugin_conformance.md) | Bộ conformance cho plugin (P3-04) | B | P3 | Core | [047](steps/STEP_047_plugin_loader.md) | Step 042 | NOT_STARTED |
| [051](steps/STEP_051_hook_bus.md) | Hook Bus (P3-07) | B | P3 | Important | [038](steps/STEP_038_agent_runtime_v0.md), [047](steps/STEP_047_plugin_loader.md) | Step 042 | NOT_STARTED |
| [052](steps/STEP_052_skills_system.md) | Skills loader và bộ skill đầu tiên (P3-06) | B | P3 | Important | [036](steps/STEP_036_context_manager_v0.md), [047](steps/STEP_047_plugin_loader.md) | Step 042 | NOT_STARTED |
| [053](steps/STEP_053_tools_build_test.md) | Tool group build_test (P3-08) | B | P3 | Important | [034](steps/STEP_034_tools_shell_run.md), [047](steps/STEP_047_plugin_loader.md) | Step 042 | NOT_STARTED |
| [054](steps/STEP_054_background_processes.md) | Quản lý process nền | B | P3 | Important | [028](steps/STEP_028_process_runner_windows.md), [034](steps/STEP_034_tools_shell_run.md), [038](steps/STEP_038_agent_runtime_v0.md), [047](steps/STEP_047_plugin_loader.md) | Step 042 | NOT_STARTED |
| [093](steps/STEP_093_delegate_single_level.md) | Delegate một cấp, chạy tuần tự | B | P6 | Core | [037](steps/STEP_037_agent_core_v0.md), [038](steps/STEP_038_agent_runtime_v0.md), [047](steps/STEP_047_plugin_loader.md) | Step 042 | NOT_STARTED |
| [076](steps/STEP_076_team_registry_plugins.md) | Team Registry và team plugin (P6b) | B | P6 | Advanced | [047](steps/STEP_047_plugin_loader.md), [052](steps/STEP_052_skills_system.md), [093](steps/STEP_093_delegate_single_level.md) | Step 042 | NOT_STARTED |
| [094](steps/STEP_094_stage_b_exit.md) | Kết thúc giai đoạn B: demo plugin và nhóm công việc | B | P3 | Core | [023](steps/STEP_023_adapter_anthropic.md), [024](steps/STEP_024_adapter_gemini.md), [046](steps/STEP_046_research_extension_trust.md), [047](steps/STEP_047_plugin_loader.md), [048](steps/STEP_048_tool_discovery.md), [050](steps/STEP_050_plugin_conformance.md), [051](steps/STEP_051_hook_bus.md), [052](steps/STEP_052_skills_system.md), [053](steps/STEP_053_tools_build_test.md), [054](steps/STEP_054_background_processes.md), [076](steps/STEP_076_team_registry_plugins.md), [093](steps/STEP_093_delegate_single_level.md) | Step 042 | NOT_STARTED |
| [007](steps/STEP_007_research_security_windows.md) | Nghiên cứu T6: bảo mật và sandbox trên Windows | C | P1 | Core | [002](steps/STEP_002_owner_decisions.md) | — | NOT_STARTED |
| [030](steps/STEP_030_permission_gate.md) | Permission Gate v0 (P2-11) | C | P2 | Core | [002](steps/STEP_002_owner_decisions.md), [007](steps/STEP_007_research_security_windows.md), [016](steps/STEP_016_contracts_as_code.md), [018](steps/STEP_018_layered_config.md), [092](steps/STEP_092_guard_minimal.md) | Step 094 | NOT_STARTED |
| [039](steps/STEP_039_resume_recovery.md) | Resume và phục hồi sau crash (P2-02 phần) | C | P2 | Core | [019](steps/STEP_019_session_store.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [038](steps/STEP_038_agent_runtime_v0.md), [040](steps/STEP_040_http_api_v0.md) | Step 094 | NOT_STARTED |
| [043](steps/STEP_043_security_test_suite.md) | Kết thúc giai đoạn C: bộ test bảo mật | C | P2 | Core | [007](steps/STEP_007_research_security_windows.md), [030](steps/STEP_030_permission_gate.md), [039](steps/STEP_039_resume_recovery.md), [042](steps/STEP_042_mvp_e2e_integration.md) | Step 094 | NOT_STARTED |
| [005](steps/STEP_005_research_tool_interface_edit.md) | Nghiên cứu T3: giao diện tool và định dạng edit | D | P1 | Core | — | — | NOT_STARTED |
| [008](steps/STEP_008_research_provider_tool_calling.md) | Nghiên cứu T7: khả năng gọi tool của các model dự kiến | D | P1 | Core | [002](steps/STEP_002_owner_decisions.md) | — | NOT_STARTED |
| [009](steps/STEP_009_research_evaluation_method.md) | Nghiên cứu T2: phương pháp đánh giá và cách chạy eval trên Windows | D | P1 | Core | — | — | NOT_STARTED |
| [010](steps/STEP_010_contracts_v1_config_format.md) | Contracts v1 và schema cấu hình (P1-10) | D | P1 | Core | [002](steps/STEP_002_owner_decisions.md), [003](steps/STEP_003_http_api_design.md), [004](steps/STEP_004_research_agent_loop_state.md), [005](steps/STEP_005_research_tool_interface_edit.md) | Step 043 | NOT_STARTED |
| [011](steps/STEP_011_eval_v0_dataset.md) | Xây eval v0: bộ task nội bộ (P1-08) | D | P1 | Core | [002](steps/STEP_002_owner_decisions.md), [009](steps/STEP_009_research_evaluation_method.md) | Step 043 | NOT_STARTED |
| [012](steps/STEP_012_baseline_and_thresholds.md) | Baseline mini-swe-agent, ngưỡng chuyển phase và giá trị mặc định (P1-09, P1-11) | D | P1 | Core | [002](steps/STEP_002_owner_decisions.md), [008](steps/STEP_008_research_provider_tool_calling.md), [009](steps/STEP_009_research_evaluation_method.md), [011](steps/STEP_011_eval_v0_dataset.md) | Step 043 | NOT_STARTED |
| [013](steps/STEP_013_phase1_exit_review.md) | Rà soát điều kiện M1 và nâng tài liệu lên v1 | D | P1 | Core | [001](steps/STEP_001_docs_reconciliation.md), [002](steps/STEP_002_owner_decisions.md), [003](steps/STEP_003_http_api_design.md), [004](steps/STEP_004_research_agent_loop_state.md), [005](steps/STEP_005_research_tool_interface_edit.md), [007](steps/STEP_007_research_security_windows.md), [008](steps/STEP_008_research_provider_tool_calling.md), [009](steps/STEP_009_research_evaluation_method.md), [010](steps/STEP_010_contracts_v1_config_format.md), [011](steps/STEP_011_eval_v0_dataset.md), [012](steps/STEP_012_baseline_and_thresholds.md) | Step 043 | NOT_STARTED |
| [025](steps/STEP_025_text_tool_calling.md) | Chế độ gọi tool `text` cho model gọi tool yếu | D | P2 | Important | [005](steps/STEP_005_research_tool_interface_edit.md), [008](steps/STEP_008_research_provider_tool_calling.md), [022](steps/STEP_022_adapter_openai_compatible.md) | Step 043 | NOT_STARTED |
| [035](steps/STEP_035_evaluation_engine_v0.md) | Evaluation Engine v0: gate command và scope (P2-12) | D | P2 | Core | [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [028](steps/STEP_028_process_runner_windows.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [030](steps/STEP_030_permission_gate.md), [037](steps/STEP_037_agent_core_v0.md) | Step 043 | NOT_STARTED |
| [044](steps/STEP_044_metrics_eval_runner.md) | Chỉ số từ event log và eval runner | D | P2 | Core | [009](steps/STEP_009_research_evaluation_method.md), [011](steps/STEP_011_eval_v0_dataset.md), [019](steps/STEP_019_session_store.md), [040](steps/STEP_040_http_api_v0.md) | Step 043 | NOT_STARTED |
| [045](steps/STEP_045_phase2_exit_m2.md) | Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2) | D | P2 | Core | [012](steps/STEP_012_baseline_and_thresholds.md), [013](steps/STEP_013_phase1_exit_review.md), [015](steps/STEP_015_ci_and_checks.md), [023](steps/STEP_023_adapter_anthropic.md), [024](steps/STEP_024_adapter_gemini.md), [025](steps/STEP_025_text_tool_calling.md), [035](steps/STEP_035_evaluation_engine_v0.md), [039](steps/STEP_039_resume_recovery.md), [042](steps/STEP_042_mvp_e2e_integration.md), [043](steps/STEP_043_security_test_suite.md), [044](steps/STEP_044_metrics_eval_runner.md) | Step 043 | NOT_STARTED |
| [006](steps/STEP_006_research_context_large_repo.md) | Nghiên cứu T4: context và repo lớn | E | P1 | Core | [002](steps/STEP_002_owner_decisions.md) | — | NOT_STARTED |
| [049](steps/STEP_049_mcp_runtime.md) | Runtime MCP qua stdio (P3-03) | E | P3 | Core | [017](steps/STEP_017_secrets_redaction_logging.md), [028](steps/STEP_028_process_runner_windows.md), [047](steps/STEP_047_plugin_loader.md) | Step 045 | NOT_STARTED |
| [055](steps/STEP_055_tools_package.md) | Tool group package | E | P3 | Important | [030](steps/STEP_030_permission_gate.md), [034](steps/STEP_034_tools_shell_run.md), [047](steps/STEP_047_plugin_loader.md) | Step 045 | NOT_STARTED |
| [056](steps/STEP_056_external_plugin_sample_guide.md) | Tool group mẫu ngoài repo lõi (C# qua MCP) và hướng dẫn viết plugin (P3-09) | E | P3 | Core | [049](steps/STEP_049_mcp_runtime.md), [050](steps/STEP_050_plugin_conformance.md) | Step 045 | NOT_STARTED |
| [057](steps/STEP_057_phase3_exit_m3.md) | Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3) | E | P3 | Core | [044](steps/STEP_044_metrics_eval_runner.md), [048](steps/STEP_048_tool_discovery.md), [050](steps/STEP_050_plugin_conformance.md), [051](steps/STEP_051_hook_bus.md), [052](steps/STEP_052_skills_system.md), [053](steps/STEP_053_tools_build_test.md), [054](steps/STEP_054_background_processes.md), [055](steps/STEP_055_tools_package.md), [056](steps/STEP_056_external_plugin_sample_guide.md) | Step 045 | NOT_STARTED |
| [058](steps/STEP_058_planning_artifacts.md) | Planning Engine v0: artifact kế hoạch và validate | E | P4 | Core | [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [031](steps/STEP_031_tool_registry.md) | Step 057 | NOT_STARTED |
| [059](steps/STEP_059_workflow_engine_small_task.md) | Workflow engine và workflow small_task | E | P4 | Core | [035](steps/STEP_035_evaluation_engine_v0.md), [038](steps/STEP_038_agent_runtime_v0.md), [058](steps/STEP_058_planning_artifacts.md) | Step 057 | NOT_STARTED |
| [060](steps/STEP_060_context_compaction.md) | Nén context và handoff; chốt OQ-24 | E | P4 | Core | [006](steps/STEP_006_research_context_large_repo.md), [026](steps/STEP_026_model_registry.md), [036](steps/STEP_036_context_manager_v0.md), [044](steps/STEP_044_metrics_eval_runner.md) | Step 057 | NOT_STARTED |
| [061](steps/STEP_061_edit_format_final.md) | Thử nghiệm và chốt định dạng edit (OQ-06) | E | P4 | Core | [005](steps/STEP_005_research_tool_interface_edit.md), [032](steps/STEP_032_tools_operating_system.md), [044](steps/STEP_044_metrics_eval_runner.md) | Step 057 | NOT_STARTED |
| [062](steps/STEP_062_code_intel.md) | Tool group code_intel (OQ-07) | E | P4 | Important | [006](steps/STEP_006_research_context_large_repo.md), [031](steps/STEP_031_tool_registry.md), [047](steps/STEP_047_plugin_loader.md) | Step 057 | NOT_STARTED |
| [063](steps/STEP_063_undo_and_commit_policy.md) | Hoàn tác qua checkpoint và chính sách commit/push (OQ-22) | E | P4 | Important | [029](steps/STEP_029_workspace_path_checkpoint.md), [030](steps/STEP_030_permission_gate.md), [033](steps/STEP_033_tools_search_git_read.md), [040](steps/STEP_040_http_api_v0.md) | Step 057 | NOT_STARTED |
| [064](steps/STEP_064_phase4_exit_m4.md) | Kết thúc khối P4: task nhiều file và task dài (M4) | E | P4 | Core | [044](steps/STEP_044_metrics_eval_runner.md), [059](steps/STEP_059_workflow_engine_small_task.md), [060](steps/STEP_060_context_compaction.md), [061](steps/STEP_061_edit_format_final.md), [062](steps/STEP_062_code_intel.md), [063](steps/STEP_063_undo_and_commit_policy.md) | Step 057 | NOT_STARTED |
| [065](steps/STEP_065_baseline_regression_gates.md) | Baseline gate, regression gate và test flaky | E | P5 | Core | [035](steps/STEP_035_evaluation_engine_v0.md), [053](steps/STEP_053_tools_build_test.md) | Step 064 | NOT_STARTED |
| [066](steps/STEP_066_failure_memory_no_progress.md) | Chữ ký lỗi, failure memory và phát hiện không tiến triển | E | P5 | Core | [035](steps/STEP_035_evaluation_engine_v0.md), [036](steps/STEP_036_context_manager_v0.md), [037](steps/STEP_037_agent_core_v0.md), [065](steps/STEP_065_baseline_regression_gates.md) | Step 064 | NOT_STARTED |
| [067](steps/STEP_067_test_selection.md) | Gate tests_selected: chọn test liên quan | E | P5 | Important | [053](steps/STEP_053_tools_build_test.md), [062](steps/STEP_062_code_intel.md), [065](steps/STEP_065_baseline_regression_gates.md) | Step 064 | NOT_STARTED |
| [068](steps/STEP_068_escalation_flow.md) | Luồng escalate và phản hồi của người | E | P5 | Core | [038](steps/STEP_038_agent_runtime_v0.md), [040](steps/STEP_040_http_api_v0.md), [059](steps/STEP_059_workflow_engine_small_task.md), [066](steps/STEP_066_failure_memory_no_progress.md) | Step 064 | NOT_STARTED |
| [069](steps/STEP_069_review_gate.md) | Gate review tư vấn (needs_attention) | E | P5 | Important | [026](steps/STEP_026_model_registry.md), [035](steps/STEP_035_evaluation_engine_v0.md), [037](steps/STEP_037_agent_core_v0.md) | Step 064 | NOT_STARTED |
| [070](steps/STEP_070_skill_library_v1.md) | Thư viện skill v1 theo lỗi eval | E | P5 | Important | [044](steps/STEP_044_metrics_eval_runner.md), [052](steps/STEP_052_skills_system.md) | Step 064 | NOT_STARTED |
| [071](steps/STEP_071_phase5_exit_m5.md) | Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5) | E | P5 | Core | [044](steps/STEP_044_metrics_eval_runner.md), [065](steps/STEP_065_baseline_regression_gates.md), [066](steps/STEP_066_failure_memory_no_progress.md), [067](steps/STEP_067_test_selection.md), [068](steps/STEP_068_escalation_flow.md), [069](steps/STEP_069_review_gate.md), [070](steps/STEP_070_skill_library_v1.md) | Step 064 | NOT_STARTED |
| [072](steps/STEP_072_delegate_subjobs.md) | delegate, await_jobs và job con (P6a) | E | P6 | Advanced | [016](steps/STEP_016_contracts_as_code.md), [027](steps/STEP_027_budget_manager.md), [030](steps/STEP_030_permission_gate.md), [037](steps/STEP_037_agent_core_v0.md), [038](steps/STEP_038_agent_runtime_v0.md), [039](steps/STEP_039_resume_recovery.md), [093](steps/STEP_093_delegate_single_level.md) | Step 071 | NOT_STARTED |
| [073](steps/STEP_073_worktree_lifecycle.md) | Worktree cho job ghi (P6a) | E | P6 | Advanced | [029](steps/STEP_029_workspace_path_checkpoint.md), [039](steps/STEP_039_resume_recovery.md), [072](steps/STEP_072_delegate_subjobs.md) | Step 071 | NOT_STARTED |
| [074](steps/STEP_074_parallel_scheduler.md) | Scheduler song song theo DAG và tập file sở hữu (P6a) | E | P6 | Advanced | [058](steps/STEP_058_planning_artifacts.md), [072](steps/STEP_072_delegate_subjobs.md), [073](steps/STEP_073_worktree_lifecycle.md) | Step 071 | NOT_STARTED |
| [075](steps/STEP_075_merge_integration_gate.md) | Merge kết quả worker và integration gate; chốt OQ-21 (P6a) | E | P6 | Advanced | [035](steps/STEP_035_evaluation_engine_v0.md), [073](steps/STEP_073_worktree_lifecycle.md), [074](steps/STEP_074_parallel_scheduler.md) | Step 071 | NOT_STARTED |
| [077](steps/STEP_077_pm_agent_orchestration.md) | PM agent và quyết định cấp điều phối (P6b) | E | P6 | Advanced | [026](steps/STEP_026_model_registry.md), [059](steps/STEP_059_workflow_engine_small_task.md), [076](steps/STEP_076_team_registry_plugins.md) | Step 071 | NOT_STARTED |
| [078](steps/STEP_078_workflow_large_project.md) | Workflow large_project và workflow plugin (P6b) | E | P6 | Advanced | [059](steps/STEP_059_workflow_engine_small_task.md), [066](steps/STEP_066_failure_memory_no_progress.md), [068](steps/STEP_068_escalation_flow.md), [075](steps/STEP_075_merge_integration_gate.md), [076](steps/STEP_076_team_registry_plugins.md), [077](steps/STEP_077_pm_agent_orchestration.md) | Step 071 | NOT_STARTED |
| [079](steps/STEP_079_model_routing.md) | Chọn model theo vai trò từ registry; chốt OQ-16 (P6b) | E | P6 | Advanced | [026](steps/STEP_026_model_registry.md), [076](steps/STEP_076_team_registry_plugins.md), [077](steps/STEP_077_pm_agent_orchestration.md) | Step 071 | NOT_STARTED |
| [080](steps/STEP_080_tools_web_fetch.md) | Tool group web (fetch) | E | P6 | Advanced | [030](steps/STEP_030_permission_gate.md), [036](steps/STEP_036_context_manager_v0.md), [047](steps/STEP_047_plugin_loader.md), [050](steps/STEP_050_plugin_conformance.md) | Step 071 | NOT_STARTED |
| [081](steps/STEP_081_tools_database_mcp.md) | Tool group database qua MCP | E | P6 | Advanced | [030](steps/STEP_030_permission_gate.md), [049](steps/STEP_049_mcp_runtime.md), [050](steps/STEP_050_plugin_conformance.md) | Step 071 | NOT_STARTED |
| [082](steps/STEP_082_tools_browser.md) | Tool group browser cho kiểm thử UI | E | P6 | Advanced | [030](steps/STEP_030_permission_gate.md), [049](steps/STEP_049_mcp_runtime.md), [050](steps/STEP_050_plugin_conformance.md), [054](steps/STEP_054_background_processes.md) | Step 071 | NOT_STARTED |
| [083](steps/STEP_083_phase6_exit_m6.md) | Kết thúc khối P6: so sánh các cấp điều phối (M6) | E | P6 | Advanced | [044](steps/STEP_044_metrics_eval_runner.md), [075](steps/STEP_075_merge_integration_gate.md), [078](steps/STEP_078_workflow_large_project.md), [079](steps/STEP_079_model_routing.md) | Step 071 | NOT_STARTED |
| [084](steps/STEP_084_eval_v1.md) | Eval nội bộ v1 | E | P7 | Important | [011](steps/STEP_011_eval_v0_dataset.md), [044](steps/STEP_044_metrics_eval_runner.md) | Step 083 | NOT_STARTED |
| [085](steps/STEP_085_terminal_bench.md) | Chạy Terminal-Bench 2.0 qua Harbor (tham khảo) | E | P7 | Advanced | [009](steps/STEP_009_research_evaluation_method.md), [084](steps/STEP_084_eval_v1.md) | Step 083 | BLOCKED |
| [086](steps/STEP_086_cost_cache_registry_calibration.md) | Tối ưu cache, chi phí và hiệu chỉnh Model Registry | E | P7 | Important | [023](steps/STEP_023_adapter_anthropic.md), [026](steps/STEP_026_model_registry.md), [048](steps/STEP_048_tool_discovery.md), [084](steps/STEP_084_eval_v1.md) | Step 083 | NOT_STARTED |
| [087](steps/STEP_087_sandbox_windows.md) | Nâng cấp cô lập (sandbox) trên Windows | E | P7 | Advanced | [007](steps/STEP_007_research_security_windows.md), [028](steps/STEP_028_process_runner_windows.md), [043](steps/STEP_043_security_test_suite.md) | Step 083 | NOT_STARTED |
| [088](steps/STEP_088_long_term_memory.md) | Memory dài hạn do agent ghi (OQ-10) | E | P7 | Advanced | [036](steps/STEP_036_context_manager_v0.md), [066](steps/STEP_066_failure_memory_no_progress.md), [084](steps/STEP_084_eval_v1.md) | Step 083 | NOT_STARTED |
| [089](steps/STEP_089_core_language_decision.md) | Quyết định ngôn ngữ dài hạn của lõi (OQ-20) | E | P7 | Important | [084](steps/STEP_084_eval_v1.md), [086](steps/STEP_086_cost_cache_registry_calibration.md) | Step 083 | NOT_STARTED |
| [090](steps/STEP_090_documentation.md) | Tài liệu người dùng, vận hành và phát triển plugin | E | P7 | Important | [015](steps/STEP_015_ci_and_checks.md), [040](steps/STEP_040_http_api_v0.md), [056](steps/STEP_056_external_plugin_sample_guide.md), [078](steps/STEP_078_workflow_large_project.md) | Step 083 | NOT_STARTED |
| [091](steps/STEP_091_release_v1_m7.md) | Báo cáo M7 và phát hành v1.0 | E | P7 | Important | [084](steps/STEP_084_eval_v1.md), [086](steps/STEP_086_cost_cache_registry_calibration.md), [089](steps/STEP_089_core_language_decision.md), [090](steps/STEP_090_documentation.md) | Step 083 | NOT_STARTED |

## 5. Tóm tắt theo giai đoạn

### A — Lõi tối thiểu (30 Step, kết thúc ở Step 042)

- **[Step 001 – Rà soát nhất quán bộ tài liệu planning (P1-01)](steps/STEP_001_docs_reconciliation.md)** · Core · khối P1 · phụ thuộc: —  
  Rà soát chéo toàn bộ tài liệu planning, sửa mâu thuẫn giữa các tài liệu và ghi phần chưa rõ thành OQ hoặc mục ISSUES.  
  *Đầu ra:* Các file trong docs/ đã sửa (commit f9d5576); mâu thuẫn còn lại ghi ở docs/dev/ISSUES.md
- **[Step 002 – Chủ dự án chốt các quyết định trước Phase 2 (P1-02)](steps/STEP_002_owner_decisions.md)** · Core · khối P1 · phụ thuộc: —  
  Chủ dự án trả lời các câu hỏi chặn Phase 2; mỗi câu trả lời thành một ADR và đóng OQ tương ứng.  
  *Đầu ra:* ADR mới trong design/decisions.md; open-questions.md cập nhật; tài liệu thành phần liên quan
- **[Step 003 – Thiết kế HTTP API v0 và chọn stack HTTP](steps/STEP_003_http_api_design.md)** · Core · khối P1 · phụ thuộc: [002](steps/STEP_002_owner_decisions.md)  
  Đặc tả HTTP API v0 theo ADR-024 (endpoint, SSE, phê duyệt, token, bind) và chọn stack HTTP async cho server (và nếu được, cho cả client provider).  
  *Đầu ra:* docs/design/http-api.md; ADR chọn stack HTTP
- **[Step 004 – Nghiên cứu T1: vòng lặp agent và state; chốt OQ-08](steps/STEP_004_research_agent_loop_state.md)** · Core · khối P1 · phụ thuộc: —  
  Nghiên cứu vòng lặp và cách lưu state của Codex core, OpenHands SDK, pi, mini-swe-agent; prototype JSONL vs SQLite trên Windows và chốt OQ-08.  
  *Đầu ra:* docs/research/t1-agent-loop-state.md; ADR đóng OQ-08; cập nhật agent-core.md, agent-runtime.md nếu cần
- **[Step 014 – Khung project và công cụ phát triển (P2-01)](steps/STEP_014_project_skeleton.md)** · Core · khối P2 · phụ thuộc: —  
  Khung package `shiro/` theo overview §10, pyproject, requirements ghim hash, pytest + ruff, test chặn thêm file vào thư mục dự trù (bố cục tại commit ba6fac9; sau đó đổi theo ADR-030, test khung bị bỏ).  
  *Đầu ra:* .gitignore; pyproject.toml; requirements.txt; requirements-dev.txt; shiro/*/__init__.py; tests/test_skeleton.py; README.md
- **[Step 015 – CI trên Windows, script kiểm tra và kiểm tra tài liệu](steps/STEP_015_ci_and_checks.md)** · Core · khối P2 · phụ thuộc: [014](steps/STEP_014_project_skeleton.md)  
  GitHub Actions trên runner Windows, script kiểm tra cục bộ chạy đúng các bước như CI, và script kiểm tra tính nhất quán docs (ADR/OQ, link, docs/dev).  
  *Đầu ra:* .github/workflows/ci.yml; python/scripts/check.ps1; python/scripts/check_docs.py; tests cho check_docs
- **[Step 016 – Contracts as code và quy tắc phân lớp package](steps/STEP_016_contracts_as_code.md)** · Core · khối P2 · phụ thuộc: [014](steps/STEP_014_project_skeleton.md), [015](steps/STEP_015_ci_and_checks.md)  
  Hiện thực contracts v1 thành dataclass + JSON Schema trong `python/contracts/`, chọn thư viện validate, và test tự động cho quy tắc phân lớp import.  
  *Đầu ra:* python/contracts/ (types, ids, schemas/*.json, serialization); python/tests/unit/test_layering.py; python/requirements.txt (thư viện JSON Schema)
- **[Step 020 – Định dạng canonical, ProviderAdapter và provider giả](steps/STEP_020_canonical_format_scripted_provider.md)** · Core · khối P2 · phụ thuộc: [016](steps/STEP_016_contracts_as_code.md)  
  Định nghĩa message/request/response canonical, interface ProviderAdapter, taxonomy lỗi provider và ScriptedProvider để kiểm thử mọi tầng trên mà không gọi model thật.  
  *Đầu ra:* python/providers/canonical.py; python/providers/base.py; python/providers/scripted.py; python/tests/unit/providers/
- **[Step 017 – Secrets, redaction và logging có cấu trúc](steps/STEP_017_secrets_redaction_logging.md)** · Core · khối P2 · phụ thuộc: [014](steps/STEP_014_project_skeleton.md), [016](steps/STEP_016_contracts_as_code.md)  
  Nguồn secret từ env, Redactor che secret ở mọi đầu ra, lọc env cho process con theo allowlist, logging JSON đã che secret.  
  *Đầu ra:* python/security/secrets.py; python/security/redaction.py; python/security/env.py; python/runtime/logging.py; python/tests/unit/security/
- **[Step 021 – Provider transport: HTTP client, retry, lỗi chuẩn hoá, SSE, record/replay](steps/STEP_021_provider_transport.md)** · Core · khối P2 · phụ thuộc: [003](steps/STEP_003_http_api_design.md), [017](steps/STEP_017_secrets_redaction_logging.md), [020](steps/STEP_020_canonical_format_scripted_provider.md)  
  Lớp HTTP dùng chung cho mọi adapter: client async, timeout, retry có backoff và jitter, tôn trọng retry-after, chuẩn hoá lỗi, parser SSE, fixture record/replay không chứa key.  
  *Đầu ra:* python/providers/transport.py; python/tests/fixtures/providers/; python/tests/unit/providers/test_transport.py; python/requirements.txt (HTTP client)
- **[Step 018 – Cấu hình nhiều lớp (P2-03)](steps/STEP_018_layered_config.md)** · Core · khối P2 · phụ thuộc: [016](steps/STEP_016_contracts_as_code.md), [017](steps/STEP_017_secrets_redaction_logging.md)  
  Nạp và gộp cấu hình 4 lớp ở phía agent (không đọc cấu hình từ repo đích — ADR-025), có schema, có nguồn gốc từng khoá, chặn request ghi đè khoá nhạy cảm, chặn secret literal.  
  *Đầu ra:* python/runtime/config.py; python/runtime/defaults/config.json; schema config; python/tests/unit/runtime/test_config.py
- **[Step 095 – Plugin loader v0: nạp plugin đi kèm từ manifest](steps/STEP_095_plugin_loader_v0.md)** · Core · khối P2 · phụ thuộc: [016](steps/STEP_016_contracts_as_code.md), [018](steps/STEP_018_layered_config.md)  
  Tìm, validate và nạp plugin đi kèm ở python/plugins/<kind>/<name>/ từ manifest.json; bật, tắt bằng cấu hình, kiểm depends_on, cấp controls; test phân lớp giữa lõi và plugin.  
  *Đầu ra:* python/runtime/plugins.py; python/runtime/schemas/plugin_manifest.json; python/plugins/; python/tests/unit/runtime/test_plugins_v0.py
- **[Step 022 – Adapter openai_compatible (OpenAI, vLLM) (P2-04)](steps/STEP_022_adapter_openai_compatible.md)** · Core · khối P2 · phụ thuộc: [002](steps/STEP_002_owner_decisions.md), [021](steps/STEP_021_provider_transport.md), [095](steps/STEP_095_plugin_loader_v0.md)  
  Adapter cho OpenAI và endpoint tương thích (vLLM): Chat Completions hoặc Responses theo cấu hình, tool calling native, usage, stream.  
  *Đầu ra:* python/plugins/provider/openai_compatible/; cassette fixtures; python/tests/unit/providers/test_openai_compatible.py
- **[Step 023 – Adapter anthropic (P2-05)](steps/STEP_023_adapter_anthropic.md)** · Core · khối P2 · phụ thuộc: [021](steps/STEP_021_provider_transport.md), [095](steps/STEP_095_plugin_loader_v0.md)  
  Adapter Claude (Messages API): tool use, cache breakpoint trên prefix ổn định L0–L3, usage gộp cache, stream.  
  *Đầu ra:* python/plugins/provider/anthropic/; cassette fixtures; python/tests/unit/providers/test_anthropic.py
- **[Step 026 – Model Registry v0 (P2-06)](steps/STEP_026_model_registry.md)** · Core · khối P2 · phụ thuộc: [018](steps/STEP_018_layered_config.md), [020](steps/STEP_020_canonical_format_scripted_provider.md), [023](steps/STEP_023_adapter_anthropic.md), [095](steps/STEP_095_plugin_loader_v0.md)  
  Registry dựng từ danh sách provider do người dùng cấu hình (ADR-023): phân giải selector theo id/tier/role, provider dự phòng cùng tier, factory adapter, giá, cho biết provider đang dùng.  
  *Đầu ra:* python/providers/registry.py; dữ liệu hồ sơ v0 (từ Step 008) trong defaults config; python/tests/unit/providers/test_registry.py
- **[Step 019 – Session store: event log, artifact store và replay (P2-02)](steps/STEP_019_session_store.md)** · Core · khối P2 · phụ thuộc: [004](steps/STEP_004_research_agent_loop_state.md), [016](steps/STEP_016_contracts_as_code.md), [017](steps/STEP_017_secrets_redaction_logging.md)  
  Event log append-only là nguồn sự thật của session, artifact store cho output lớn, và replay dựng lại trạng thái từ chuỗi event.  
  *Đầu ra:* python/runtime/events.py; python/runtime/artifacts.py; python/runtime/session_store.py; python/tests/unit/runtime/
- **[Step 027 – Budget manager và kế toán usage (P2-13)](steps/STEP_027_budget_manager.md)** · Core · khối P2 · phụ thuộc: [019](steps/STEP_019_session_store.md), [026](steps/STEP_026_model_registry.md)  
  Theo dõi và áp ngân sách token, chi phí, thời gian, số lượt theo job; cấp ngân sách cho job con; cảnh báo 80%; tái dựng khi resume.  
  *Đầu ra:* python/runtime/budget.py; python/tests/unit/runtime/test_budget.py
- **[Step 028 – Process runner trên Windows (P2-09 phần 1)](steps/STEP_028_process_runner_windows.md)** · Core · khối P2 · phụ thuộc: [002](steps/STEP_002_owner_decisions.md), [016](steps/STEP_016_contracts_as_code.md), [017](steps/STEP_017_secrets_redaction_logging.md), [019](steps/STEP_019_session_store.md)  
  Chạy process an toàn trên Windows: shell profile đã chốt, timeout, kill cả cây bằng Job Object, giới hạn output, encoding, phát hiện chờ nhập, huỷ.  
  *Đầu ra:* python/platforms/base.py; python/platforms/windows/process.py, jobobject.py, encoding.py; python/execution/runner.py; python/tests/integration/execution/
- **[Step 029 – Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2)](steps/STEP_029_workspace_path_checkpoint.md)** · Core · khối P2 · phụ thuộc: [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [028](steps/STEP_028_process_runner_windows.md)  
  workspace_root cho job, phân giải đường dẫn chặn thoát ra ngoài (đặc thù Windows), API file cho tool, checkpoint bằng ref riêng và restore.  
  *Đầu ra:* python/execution/workspace.py; python/execution/checkpoint.py; python/tests/unit/execution/; python/tests/integration/execution/
- **[Step 092 – Guard tối thiểu cho giai đoạn A](steps/STEP_092_guard_minimal.md)** · Core · khối P2 · phụ thuộc: [016](steps/STEP_016_contracts_as_code.md), [017](steps/STEP_017_secrets_redaction_logging.md), [018](steps/STEP_018_layered_config.md), [029](steps/STEP_029_workspace_path_checkpoint.md)  
  Hiện thực interface quyết định quyền mà Tool Registry gọi, ở mức tối thiểu: chỉ trong workspace, hỏi trước khi chạy lệnh hay ghi file, chặn file bí mật, chặn mạng.  
  *Đầu ra:* python/security/guard.py; python/tests/unit/security/test_guard.py
- **[Step 031 – Tool Registry v0 và tool điều khiển cơ bản](steps/STEP_031_tool_registry.md)** · Core · khối P2 · phụ thuộc: [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [092](steps/STEP_092_guard_minimal.md), [095](steps/STEP_095_plugin_loader_v0.md)  
  ToolSpec, đăng ký tool in-process, validate JSON Schema, dispatch qua Permission Gate (điểm gọi duy nhất), ToolResult chuẩn, tool điều khiển finish và ask_user.  
  *Đầu ra:* python/tools/spec.py; python/tools/registry.py; python/contracts/tools.py; python/plugins/tool_group/agent/; python/tools/context.py (ToolContext); python/tests/unit/tools/
- **[Step 032 – Tool group operating_system (P2-10 phần)](steps/STEP_032_tools_operating_system.md)** · Core · khối P2 · phụ thuộc: [029](steps/STEP_029_workspace_path_checkpoint.md), [031](steps/STEP_031_tool_registry.md), [095](steps/STEP_095_plugin_loader_v0.md)  
  read theo dải dòng, write, edit (định dạng tạm từ T3), list_dir, glob, move, delete — mọi truy cập qua workspace API.  
  *Đầu ra:* python/plugins/tool_group/operating_system/ (schema JSON + implementation); python/tests/unit/tools/operating_system/
- **[Step 033 – Tool group search và git chỉ đọc (P2-10 phần)](steps/STEP_033_tools_search_git_read.md)** · Core · khối P2 · phụ thuộc: [028](steps/STEP_028_process_runner_windows.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [031](steps/STEP_031_tool_registry.md), [095](steps/STEP_095_plugin_loader_v0.md)  
  search.grep, search.find_files và git.status/diff/log/show/blame (chỉ đọc), chạy qua runner, giới hạn output.  
  *Đầu ra:* python/plugins/tool_group/search/; python/plugins/tool_group/git/; python/tests/unit/tools/search/, python/tests/unit/tools/git/
- **[Step 034 – Tool shell.run (P2-10 phần)](steps/STEP_034_tools_shell_run.md)** · Core · khối P2 · phụ thuộc: [028](steps/STEP_028_process_runner_windows.md), [031](steps/STEP_031_tool_registry.md), [092](steps/STEP_092_guard_minimal.md), [095](steps/STEP_095_plugin_loader_v0.md)  
  shell.run chạy lệnh qua shell profile đã chốt, trong workspace, có timeout, giới hạn output, mẫu destructive kiểm qua Gate.  
  *Đầu ra:* python/plugins/tool_group/shell/; python/tests/unit/tools/shell/; python/tests/integration/tools/test_shell_run.py
- **[Step 036 – Context Manager v0 (P2-08)](steps/STEP_036_context_manager_v0.md)** · Core · khối P2 · phụ thuộc: [018](steps/STEP_018_layered_config.md), [019](steps/STEP_019_session_store.md), [020](steps/STEP_020_canonical_format_scripted_provider.md), [026](steps/STEP_026_model_registry.md), [031](steps/STEP_031_tool_registry.md)  
  Lắp request theo tầng L0–L5, neo job brief, xử lý output lớn, nạp AGENTS.md từ vị trí tin cậy, đóng khung dữ liệu không tin cậy, cắt cơ học khi gần tràn.  
  *Đầu ra:* python/context/manager.py, tiers.py, framing.py, instructions.py, tokens.py; python/tests/unit/context/
- **[Step 037 – Agent Core v0 (P2-07)](steps/STEP_037_agent_core_v0.md)** · Core · khối P2 · phụ thuộc: [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [020](steps/STEP_020_canonical_format_scripted_provider.md), [027](steps/STEP_027_budget_manager.md), [031](steps/STEP_031_tool_registry.md), [036](steps/STEP_036_context_manager_v0.md)  
  Vòng lặp theo lượt: lắp context → gọi model → xử lý tool call (song song chỉ khi đều chỉ đọc) → finish → gate; điều kiện dừng đầy đủ; event cho từng bước.  
  *Đầu ra:* python/core/loop.py, tool_calls.py, stop.py; python/tests/unit/core/ (scripted-agent tests)
- **[Step 038 – Agent Runtime v0: session, job và phê duyệt](steps/STEP_038_agent_runtime_v0.md)** · Core · khối P2 · phụ thuộc: [018](steps/STEP_018_layered_config.md), [019](steps/STEP_019_session_store.md), [027](steps/STEP_027_budget_manager.md), [037](steps/STEP_037_agent_core_v0.md), [092](steps/STEP_092_guard_minimal.md), [095](steps/STEP_095_plugin_loader_v0.md)  
  Runtime API độc lập transport: session, job gốc, state machine job, phê duyệt (một lần / mẫu phiên / từ chối / hết hạn), huỷ, chế độ không giám sát, status, stream event.  
  *Đầu ra:* python/runtime/runtime.py, session.py, jobs.py, approvals.py, handle.py; python/tests/unit/runtime/, python/tests/integration/runtime/
- **[Step 040 – HTTP API v0 (P2-14)](steps/STEP_040_http_api_v0.md)** · Core · khối P2 · phụ thuộc: [003](steps/STEP_003_http_api_design.md), [038](steps/STEP_038_agent_runtime_v0.md)  
  Server HTTP theo đặc tả Step 003: endpoint cho mọi thao tác Runtime, SSE event có reconnect, phê duyệt bằng POST riêng, bind 127.0.0.1, bắt buộc token và kiểm tra Origin/Host.  
  *Đầu ra:* python/interfaces/http/app.py, routes.py, auth.py, sse.py, __main__.py; python/tests/integration/http/; cập nhật docs/design/http-api.md
- **[Step 041 – AgentSpec mặc định và prompt vai trò v0](steps/STEP_041_default_agent_prompt.md)** · Core · khối P2 · phụ thuộc: [018](steps/STEP_018_layered_config.md), [031](steps/STEP_031_tool_registry.md), [032](steps/STEP_032_tools_operating_system.md), [033](steps/STEP_033_tools_search_git_read.md), [034](steps/STEP_034_tools_shell_run.md)  
  AgentSpec mặc định cho job cấp 0 và prompt vai trò L1 mã hoá các quy tắc bắt buộc: không giả định file chưa đọc, dữ liệu không phải chỉ thị, bằng chứng trước khi hoàn thành, chỉ sửa file liên quan.  
  *Đầu ra:* python/runtime/defaults/agents/default.json; python/runtime/defaults/prompts/default.md; python/tests/unit/runtime/test_default_agent.py
- **[Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](steps/STEP_042_mvp_e2e_integration.md)** · Core · khối P2 · phụ thuộc: [022](steps/STEP_022_adapter_openai_compatible.md), [040](steps/STEP_040_http_api_v0.md), [041](steps/STEP_041_default_agent_prompt.md)  
  Ghép toàn bộ MVP cấp 0: agent sửa code bằng tool, client gửi việc và phê duyệt qua HTTP API; 9 kịch bản end-to-end với ScriptedProvider chạy trong CI và smoke với model thật.  
  *Đầu ra:* python/tests/e2e/ (kịch bản + client HTTP); python/tests/e2e/README.md (cách chạy smoke thủ công); fixture event log đã redact

### B — Plugin hoá và nhóm công việc (12 Step, kết thúc ở Step 094)

- **[Step 024 – Adapter gemini (P2-05)](steps/STEP_024_adapter_gemini.md)** · Important · khối P2 · phụ thuộc: [021](steps/STEP_021_provider_transport.md), [095](steps/STEP_095_plugin_loader_v0.md)  
  Adapter Gemini: function calling, chuyển JSON Schema sang tập con được hỗ trợ, usage, stream.  
  *Đầu ra:* python/plugins/provider/gemini/; cassette fixtures; python/tests/unit/providers/test_gemini.py
- **[Step 046 – Nghiên cứu T9: ranh giới mở rộng và tin cậy plugin; chốt OQ-15](steps/STEP_046_research_extension_trust.md)** · Core · khối P3 · phụ thuộc: —  
  Nghiên cứu ranh giới skills/MCP/hooks/plugin và cơ chế tin cậy plugin; so sánh MCP SDK chính thức với client tối thiểu; đóng OQ-15.  
  *Đầu ra:* docs/research/t9-extension.md; ADR đóng OQ-15; đề xuất OQ-13
- **[Step 047 – Plugin loader và validate manifest (P3-01)](steps/STEP_047_plugin_loader.md)** · Core · khối P3 · phụ thuộc: [018](steps/STEP_018_layered_config.md), [031](steps/STEP_031_tool_registry.md), [046](steps/STEP_046_research_extension_trust.md), [095](steps/STEP_095_plugin_loader_v0.md)  
  Quét thư mục plugin được phép, validate manifest và shiro_api, kiểm tin cậy, đăng ký metadata, kích hoạt lười; chuyển các tool group cơ bản sang manifest.  
  *Đầu ra:* python/runtime/plugins.py; manifest cho python/plugins/tool_group/*; python/tests/unit/runtime/test_plugins.py
- **[Step 048 – Giao thức khám phá tool: meta-tool và tool_search (P3-02)](steps/STEP_048_tool_discovery.md)** · Core · khối P3 · phụ thuộc: [002](steps/STEP_002_owner_decisions.md), [036](steps/STEP_036_context_manager_v0.md), [047](steps/STEP_047_plugin_loader.md)  
  Meta-tool cố định (tool_groups, tool_list, tool_describe, tool_search, tool_call), BM25 tự viết, nhóm tool cơ bản nạp sẵn có alias, tool nạp thêm theo từng provider; danh sách tool không đổi trong phiên.  
  *Đầu ra:* python/tools/discovery.py; python/tools/bm25.py; python/tests/unit/tools/test_discovery.py
- **[Step 050 – Bộ conformance cho plugin (P3-04)](steps/STEP_050_plugin_conformance.md)** · Core · khối P3 · phụ thuộc: [047](steps/STEP_047_plugin_loader.md)  
  Bộ kiểm tra bắt buộc cho mọi tool group (Python và MCP): manifest, schema, ví dụ, kiểm chứng effects thực tế, lỗi có cấu trúc.  
  *Đầu ra:* python/tools/conformance/; python/tests/unit/tools/test_conformance.py; plugin mẫu khai sai effects trong python/tests/fixtures/
- **[Step 051 – Hook Bus (P3-07)](steps/STEP_051_hook_bus.md)** · Important · khối P3 · phụ thuộc: [038](steps/STEP_038_agent_runtime_v0.md), [047](steps/STEP_047_plugin_loader.md)  
  Điểm hook pre_tool_call (chặn được), post_tool_call, job_started, job_finished, session_end; hook là lệnh ngoài hoặc plugin Python, có timeout, cô lập lỗi.  
  *Đầu ra:* python/runtime/hooks.py; python/tests/unit/runtime/test_hooks.py
- **[Step 052 – Skills loader và bộ skill đầu tiên (P3-06)](steps/STEP_052_skills_system.md)** · Important · khối P3 · phụ thuộc: [036](steps/STEP_036_context_manager_v0.md), [047](steps/STEP_047_plugin_loader.md)  
  Nạp skill theo chuẩn Agent Skills, skill_list/skill_load, giới hạn theo vai trò, 3–5 skill đầu tiên rút từ lỗi thật trong báo cáo M2.  
  *Đầu ra:* python/skills/registry.py, loader.py; python/plugins/skill/<skill>/SKILL.md; python/tests/unit/skills/
- **[Step 053 – Tool group build_test (P3-08)](steps/STEP_053_tools_build_test.md)** · Important · khối P3 · phụ thuộc: [034](steps/STEP_034_tools_shell_run.md), [047](steps/STEP_047_plugin_loader.md)  
  detect_commands, run_tests với kết quả có cấu trúc, run_build, run_lint theo các stack ưu tiên.  
  *Đầu ra:* python/plugins/tool_group/build_test/; parser kết quả test dùng chung; python/tests/fixtures/projects/<stack>/
- **[Step 054 – Quản lý process nền](steps/STEP_054_background_processes.md)** · Important · khối P3 · phụ thuộc: [028](steps/STEP_028_process_runner_windows.md), [034](steps/STEP_034_tools_shell_run.md), [038](steps/STEP_038_agent_runtime_v0.md), [047](steps/STEP_047_plugin_loader.md)  
  shell.start_background, read_output (tăng dần), stop; giới hạn số process; tự dừng khi job kết thúc, bị huỷ hoặc crash.  
  *Đầu ra:* python/execution/background.py; tools trong group shell; python/tests/integration/execution/test_background.py
- **[Step 093 – Delegate một cấp, chạy tuần tự](steps/STEP_093_delegate_single_level.md)** · Core · khối P6 · phụ thuộc: [037](steps/STEP_037_agent_core_v0.md), [038](steps/STEP_038_agent_runtime_v0.md), [047](steps/STEP_047_plugin_loader.md)  
  Tool `delegate` một cấp: agent gốc giao việc cho một team plugin, job con chạy tuần tự trong cùng workspace, agent gốc chờ kết quả có cấu trúc.  
  *Đầu ra:* python/runtime/delegate.py; python/plugins/tool_group/jobs/ (tool delegate); python/tests/unit/runtime/test_delegate.py
- **[Step 076 – Team Registry và team plugin (P6b)](steps/STEP_076_team_registry_plugins.md)** · Advanced · khối P6 · phụ thuộc: [047](steps/STEP_047_plugin_loader.md), [052](steps/STEP_052_skills_system.md), [093](steps/STEP_093_delegate_single_level.md)  
  Plugin type team, TeamRegistry, 4 team mẫu analysis/code/test/review dưới dạng template cấu hình (ADR-010); chốt quyền team chỉ đọc (OQ-19).  
  *Đầu ra:* python/multi_agent/teams.py; python/plugins/team/<team>/; ADR đóng OQ-19; python/tests/unit/multi_agent/
- **[Step 094 – Kết thúc giai đoạn B: demo plugin và nhóm công việc](steps/STEP_094_stage_b_exit.md)** · Core · khối P3 · phụ thuộc: [023](steps/STEP_023_adapter_anthropic.md), [024](steps/STEP_024_adapter_gemini.md), [046](steps/STEP_046_research_extension_trust.md), [047](steps/STEP_047_plugin_loader.md), [048](steps/STEP_048_tool_discovery.md), [050](steps/STEP_050_plugin_conformance.md), [051](steps/STEP_051_hook_bus.md), [052](steps/STEP_052_skills_system.md), [053](steps/STEP_053_tools_build_test.md), [054](steps/STEP_054_background_processes.md), [076](steps/STEP_076_team_registry_plugins.md), [093](steps/STEP_093_delegate_single_level.md)  
  Kiểm điều kiện kết thúc giai đoạn B: bật, tắt team và tool group bằng cấu hình; nạp một tool group từ thư mục riêng mà không sửa lõi; conformance pass cho mọi plugin đi kèm.  
  *Đầu ra:* docs/testing/reports/stage-b.md; PROGRESS.md; roadmap.md

### C — Độ tin cậy: quyền và resume (4 Step, kết thúc ở Step 043)

- **[Step 007 – Nghiên cứu T6: bảo mật và sandbox trên Windows](steps/STEP_007_research_security_windows.md)** · Core · khối P1 · phụ thuộc: [002](steps/STEP_002_owner_decisions.md)  
  Nghiên cứu quyền, phê duyệt và cô lập trên Windows native; bảng mẫu lệnh phá huỷ và đặc thù đường dẫn Windows dùng trực tiếp cho Gate và Execution Engine.  
  *Đầu ra:* docs/research/t6-security-windows.md; cập nhật security.md §4.1, §4.8
- **[Step 030 – Permission Gate v0 (P2-11)](steps/STEP_030_permission_gate.md)** · Core · khối P2 · phụ thuộc: [002](steps/STEP_002_owner_decisions.md), [007](steps/STEP_007_research_security_windows.md), [016](steps/STEP_016_contracts_as_code.md), [018](steps/STEP_018_layered_config.md), [092](steps/STEP_092_guard_minimal.md)  
  Permission Gate dạng hàm thuần theo đúng thứ tự 6 bước của security §4.2, bảng chế độ plan/ask/auto, mẫu destructive, luật phiên, fail-closed.  
  *Đầu ra:* python/security/gate.py; python/security/patterns.py; python/tests/unit/security/test_gate.py
- **[Step 039 – Resume và phục hồi sau crash (P2-02 phần)](steps/STEP_039_resume_recovery.md)** · Core · khối P2 · phụ thuộc: [019](steps/STEP_019_session_store.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [038](steps/STEP_038_agent_runtime_v0.md), [040](steps/STEP_040_http_api_v0.md)  
  resume(session_id) dựng lại cây job từ event log sau khi dừng hoặc crash; xử lý tool call có hiệu ứng chưa có kết quả mà không tự chạy lại.  
  *Đầu ra:* python/runtime/resume.py; python/tests/integration/runtime/test_resume.py
- **[Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](steps/STEP_043_security_test_suite.md)** · Core · khối P2 · phụ thuộc: [007](steps/STEP_007_research_security_windows.md), [030](steps/STEP_030_permission_gate.md), [039](steps/STEP_039_resume_recovery.md), [042](steps/STEP_042_mvp_e2e_integration.md)  
  Bộ test bảo mật xuyên module cho mọi dòng trong bảng mối đe doạ: đường dẫn, lệnh phá huỷ, secrets, prompt injection, HTTP, bất biến.  
  *Đầu ra:* python/tests/security/; python/tests/security/README.md (bảng mối đe doạ ↔ test)

### D — Evals (11 Step, kết thúc ở Step 045)

- **[Step 005 – Nghiên cứu T3: giao diện tool và định dạng edit](steps/STEP_005_research_tool_interface_edit.md)** · Core · khối P1 · phụ thuộc: —  
  Nghiên cứu tool có cấu trúc vs bash-only và định dạng sửa code; đề xuất định dạng `edit` tạm cho Phase 2, tool cụ thể trong nhóm tool cơ bản đã chốt (ADR-005) và ứng viên `pinned_extra`.  
  *Đầu ra:* docs/research/t3-tool-interface.md; đề xuất cho OQ-06
- **[Step 008 – Nghiên cứu T7: khả năng gọi tool của các model dự kiến](steps/STEP_008_research_provider_tool_calling.md)** · Core · khối P1 · phụ thuộc: [002](steps/STEP_002_owner_decisions.md)  
  Đo khả năng gọi tool, gọi song song, strict schema, cache của các provider trong danh sách dự kiến của team (gồm model local nếu dùng — ADR-023) → dữ liệu cho Model Registry v0.  
  *Đầu ra:* docs/research/t7-provider-tool-calling.md; python/scripts/research/t7/ (chỉ stdlib); bảng hồ sơ model theo contracts §7
- **[Step 009 – Nghiên cứu T2: phương pháp đánh giá và cách chạy eval trên Windows](steps/STEP_009_research_evaluation_method.md)** · Core · khối P1 · phụ thuộc: —  
  Chốt cách đo tác động của mỗi thay đổi, format task eval (tương thích Harbor) và cách chạy eval khi Shiro chỉ chạy trên Windows.  
  *Đầu ra:* docs/research/t2-evaluation-method.md; đặc tả format task v0; 1 task mẫu chạy tay được
- **[Step 010 – Contracts v1 và schema cấu hình (P1-10)](steps/STEP_010_contracts_v1_config_format.md)** · Core · khối P1 · phụ thuộc: [002](steps/STEP_002_owner_decisions.md), [003](steps/STEP_003_http_api_design.md), [004](steps/STEP_004_research_agent_loop_state.md), [005](steps/STEP_005_research_tool_interface_edit.md)  
  Review contracts.md theo kết quả nghiên cứu, nâng lên v1 với bảng trường đầy đủ; schema cấu hình và secrets.json; ví dụ bằng JSON (ADR-031).  
  *Đầu ra:* design/contracts.md v1 (ví dụ JSON, schema cấu hình, secrets.json)
- **[Step 011 – Xây eval v0: bộ task nội bộ (P1-08)](steps/STEP_011_eval_v0_dataset.md)** · Core · khối P1 · phụ thuộc: [002](steps/STEP_002_owner_decisions.md), [009](steps/STEP_009_research_evaluation_method.md)  
  Tạo 20–30 task thật từ repo nội bộ theo stack của ADR-027 (C#/.NET, PL/SQL Oracle, Python), đúng format của Step 009, có test ẩn và lời giải tham chiếu.  
  *Đầu ra:* Bộ task eval v0 (đề xuất repo riêng, private); tài liệu mô tả bộ task
- **[Step 012 – Baseline mini-swe-agent, ngưỡng chuyển phase và giá trị mặc định (P1-09, P1-11)](steps/STEP_012_baseline_and_thresholds.md)** · Core · khối P1 · phụ thuộc: [002](steps/STEP_002_owner_decisions.md), [008](steps/STEP_008_research_provider_tool_calling.md), [009](steps/STEP_009_research_evaluation_method.md), [011](steps/STEP_011_eval_v0_dataset.md)  
  Chạy baseline mini-swe-agent với 2 model, ≥3 lần trên eval v0; đặt ngưỡng định lượng cho điều kiện chuyển phase và giá trị mặc định OQ-12.  
  *Đầu ra:* docs/testing/reports/baseline-v0.md; roadmap.md có ngưỡng; ADR đóng OQ-12 (giá trị tạm)
- **[Step 013 – Rà soát điều kiện M1 và nâng tài liệu lên v1](steps/STEP_013_phase1_exit_review.md)** · Core · khối P1 · phụ thuộc: [001](steps/STEP_001_docs_reconciliation.md), [002](steps/STEP_002_owner_decisions.md), [003](steps/STEP_003_http_api_design.md), [004](steps/STEP_004_research_agent_loop_state.md), [005](steps/STEP_005_research_tool_interface_edit.md), [007](steps/STEP_007_research_security_windows.md), [008](steps/STEP_008_research_provider_tool_calling.md), [009](steps/STEP_009_research_evaluation_method.md), [010](steps/STEP_010_contracts_v1_config_format.md), [011](steps/STEP_011_eval_v0_dataset.md), [012](steps/STEP_012_baseline_and_thresholds.md)  
  Đối chiếu điều kiện M1 với bằng chứng và nâng tài liệu đã chốt lên v1; theo ADR-036 Step này không còn là cổng.  
  *Đầu ra:* Bảng điều kiện M1 có bằng chứng; header tài liệu v1; roadmap.md và PROGRESS.md cập nhật
- **[Step 025 – Chế độ gọi tool `text` cho model gọi tool yếu](steps/STEP_025_text_tool_calling.md)** · Important · khối P2 · phụ thuộc: [005](steps/STEP_005_research_tool_interface_edit.md), [008](steps/STEP_008_research_provider_tool_calling.md), [022](steps/STEP_022_adapter_openai_compatible.md)  
  Lớp bọc adapter cho model có `tool_calling: text`: mô tả tool trong prompt, model trả khối JSON quy ước, phân tích chịu lỗi; tuỳ chọn guided decoding của vLLM.  
  *Đầu ra:* python/providers/text_tools.py; cập nhật model-provider.md (định dạng khối); python/tests/unit/providers/test_text_tools.py
- **[Step 035 – Evaluation Engine v0: gate command và scope (P2-12)](steps/STEP_035_evaluation_engine_v0.md)** · Core · khối P2 · phụ thuộc: [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [028](steps/STEP_028_process_runner_windows.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [030](steps/STEP_030_permission_gate.md), [037](steps/STEP_037_agent_core_v0.md)  
  verify(job, workspace, gates) → Verdict kèm evidence; gate command và scope; nguồn gate; bất biến không bao giờ pass khi thiếu evidence.  
  *Đầu ra:* python/evaluation/engine.py, gates.py, verdict.py, scope.py; python/tests/unit/evaluation/
- **[Step 044 – Chỉ số từ event log và eval runner](steps/STEP_044_metrics_eval_runner.md)** · Core · khối P2 · phụ thuộc: [009](steps/STEP_009_research_evaluation_method.md), [011](steps/STEP_011_eval_v0_dataset.md), [019](steps/STEP_019_session_store.md), [040](steps/STEP_040_http_api_v0.md)  
  Tính chỉ số từ event log (token, cache hit, chi phí, lỗi tool, can thiệp người), session report để debug, và eval runner chạy Shiro trên eval v0 theo giao thức.  
  *Đầu ra:* python/runtime/metrics.py; python/bench/ (runner, report); python/tests/unit/runtime/test_metrics.py; python/tests/integration/bench/
- **[Step 045 – Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2)](steps/STEP_045_phase2_exit_m2.md)** · Core · khối P2 · phụ thuộc: [012](steps/STEP_012_baseline_and_thresholds.md), [013](steps/STEP_013_phase1_exit_review.md), [015](steps/STEP_015_ci_and_checks.md), [023](steps/STEP_023_adapter_anthropic.md), [024](steps/STEP_024_adapter_gemini.md), [025](steps/STEP_025_text_tool_calling.md), [035](steps/STEP_035_evaluation_engine_v0.md), [039](steps/STEP_039_resume_recovery.md), [042](steps/STEP_042_mvp_e2e_integration.md), [043](steps/STEP_043_security_test_suite.md), [044](steps/STEP_044_metrics_eval_runner.md)  
  Chạy eval v0 với Shiro, so sánh baseline cùng model, kiểm tra từng điều kiện chuyển Phase 2 và phân tích lỗi làm đầu vào cho Phase 3.  
  *Đầu ra:* docs/testing/reports/m2.md (số liệu + phân tích lỗi); PROGRESS.md, roadmap.md cập nhật

### E — Nâng cao (38 Step, kết thúc ở Step 091)

- **[Step 006 – Nghiên cứu T4: context và repo lớn](steps/STEP_006_research_context_large_repo.md)** · Core · khối P1 · phụ thuộc: [002](steps/STEP_002_owner_decisions.md)  
  Nghiên cứu cách hiểu repo lớn (repo map, LSP, index) và cách nén context; đề xuất cho OQ-07 và đầu vào cho OQ-24.  
  *Đầu ra:* docs/research/t4-context-large-repo.md; đề xuất OQ-07, OQ-24
- **[Step 049 – Runtime MCP qua stdio (P3-03)](steps/STEP_049_mcp_runtime.md)** · Core · khối P3 · phụ thuộc: [017](steps/STEP_017_secrets_redaction_logging.md), [028](steps/STEP_028_process_runner_windows.md), [047](steps/STEP_047_plugin_loader.md)  
  Một MCP server = một tool group; khởi động lười qua runner Windows; env allowlist; xử lý crash, timeout; effects mặc định exec.  
  *Đầu ra:* python/tools/mcp/; python/tests/fixtures/mcp_server_fake.py; python/tests/integration/tools/test_mcp.py
- **[Step 055 – Tool group package](steps/STEP_055_tools_package.md)** · Important · khối P3 · phụ thuộc: [030](steps/STEP_030_permission_gate.md), [034](steps/STEP_034_tools_shell_run.md), [047](steps/STEP_047_plugin_loader.md)  
  Cài/khôi phục dependency (pip, dotnet restore/NuGet; npm chỉ khi có ADR mới thêm stack JS) với effects exec + network qua Gate.  
  *Đầu ra:* python/plugins/tool_group/package/; python/tests/integration/tools/test_package.py
- **[Step 056 – Tool group mẫu ngoài repo lõi (C# qua MCP) và hướng dẫn viết plugin (P3-09)](steps/STEP_056_external_plugin_sample_guide.md)** · Core · khối P3 · phụ thuộc: [049](steps/STEP_049_mcp_runtime.md), [050](steps/STEP_050_plugin_conformance.md)  
  Chứng minh tool group phát triển ngoài repo lõi (C# qua MCP) được nạp chỉ bằng cấu hình; viết hướng dẫn viết plugin.  
  *Đầu ra:* Repo/thư mục mẫu ngoài repo lõi (đề xuất `shiro-tools-sample`); docs/guides/plugin-authoring.md
- **[Step 057 – Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3)](steps/STEP_057_phase3_exit_m3.md)** · Core · khối P3 · phụ thuộc: [044](steps/STEP_044_metrics_eval_runner.md), [048](steps/STEP_048_tool_discovery.md), [050](steps/STEP_050_plugin_conformance.md), [051](steps/STEP_051_hook_bus.md), [052](steps/STEP_052_skills_system.md), [053](steps/STEP_053_tools_build_test.md), [054](steps/STEP_054_background_processes.md), [055](steps/STEP_055_tools_package.md), [056](steps/STEP_056_external_plugin_sample_guide.md)  
  Bộ test chọn tool 20–30 yêu cầu cho mỗi group, đo tool selection accuracy và cache hit rate khi bật khám phá; kiểm tra điều kiện M3.  
  *Đầu ra:* python/bench/tool_selection/; báo cáo M3
- **[Step 058 – Planning Engine v0: artifact kế hoạch và validate](steps/STEP_058_planning_artifacts.md)** · Core · khối P4 · phụ thuộc: [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [031](steps/STEP_031_tool_registry.md)  
  Schema và validate Requirements/Plan/TaskGraph/Progress, tool điều khiển update_task/get_progress, re-plan có kiểm soát.  
  *Đầu ra:* python/planning/artifacts.py, schemas/, progress.py; python/tests/unit/planning/
- **[Step 059 – Workflow engine và workflow small_task](steps/STEP_059_workflow_engine_small_task.md)** · Core · khối P4 · phụ thuộc: [035](steps/STEP_035_evaluation_engine_v0.md), [038](steps/STEP_038_agent_runtime_v0.md), [058](steps/STEP_058_planning_artifacts.md)  
  Workflow khai báo (stage, on, loops, on_limit) với small_task một agent cấp 0; ghi quyết định cấp điều phối; Runtime chạy job gốc qua workflow.  
  *Đầu ra:* python/planning/workflow.py, decision.py; python/planning/workflows/small_task.json; python/tests/unit/planning/test_workflow.py; python/tests/e2e/
- **[Step 060 – Nén context và handoff; chốt OQ-24](steps/STEP_060_context_compaction.md)** · Core · khối P4 · phụ thuộc: [006](steps/STEP_006_research_context_large_repo.md), [026](steps/STEP_026_model_registry.md), [036](steps/STEP_036_context_manager_v0.md), [044](steps/STEP_044_metrics_eval_runner.md)  
  Nén lịch sử tất định do runtime kích hoạt: tóm tắt có cấu trúc vào L4, giữ nguyên L0–L3; handoff sang job tiếp nối khi vẫn tràn.  
  *Đầu ra:* python/context/compaction.py; ADR đóng OQ-24; python/tests/unit/context/test_compaction.py
- **[Step 061 – Thử nghiệm và chốt định dạng edit (OQ-06)](steps/STEP_061_edit_format_final.md)** · Core · khối P4 · phụ thuộc: [005](steps/STEP_005_research_tool_interface_edit.md), [032](steps/STEP_032_tools_operating_system.md), [044](steps/STEP_044_metrics_eval_runner.md)  
  Chạy eval với ≥2 model cho từng định dạng edit ứng viên, chốt OQ-06 bằng ADR, gỡ định dạng thua.  
  *Đầu ra:* Báo cáo so sánh định dạng edit; ADR đóng OQ-06; operating_system.edit theo định dạng thắng
- **[Step 062 – Tool group code_intel (OQ-07)](steps/STEP_062_code_intel.md)** · Important · khối P4 · phụ thuộc: [006](steps/STEP_006_research_context_large_repo.md), [031](steps/STEP_031_tool_registry.md), [047](steps/STEP_047_plugin_loader.md)  
  Chốt OQ-07 và hiện thực repo_map, symbols, references, definition theo phương án đã chọn (repo map và/hoặc LSP).  
  *Đầu ra:* ADR đóng OQ-07; python/plugins/tool_group/code_intel/; python/tests/unit/tools/code_intel/
- **[Step 063 – Hoàn tác qua checkpoint và chính sách commit/push (OQ-22)](steps/STEP_063_undo_and_commit_policy.md)** · Important · khối P4 · phụ thuộc: [029](steps/STEP_029_workspace_path_checkpoint.md), [030](steps/STEP_030_permission_gate.md), [033](steps/STEP_033_tools_search_git_read.md), [040](steps/STEP_040_http_api_v0.md)  
  Endpoint liệt kê/khôi phục checkpoint, chốt OQ-22 về commit/push, tool git.commit theo chính sách.  
  *Đầu ra:* ADR đóng OQ-22; endpoint checkpoint trong python/interfaces/http/; git.commit; cập nhật http-api.md
- **[Step 064 – Kết thúc khối P4: task nhiều file và task dài (M4)](steps/STEP_064_phase4_exit_m4.md)** · Core · khối P4 · phụ thuộc: [044](steps/STEP_044_metrics_eval_runner.md), [059](steps/STEP_059_workflow_engine_small_task.md), [060](steps/STEP_060_context_compaction.md), [061](steps/STEP_061_edit_format_final.md), [062](steps/STEP_062_code_intel.md), [063](steps/STEP_063_undo_and_commit_policy.md)  
  Đo cải thiện trên nhóm task nhiều file và task dài so với M2; kiểm tra không mất mục tiêu sau khi nén.  
  *Đầu ra:* Báo cáo M4
- **[Step 065 – Baseline gate, regression gate và test flaky](steps/STEP_065_baseline_regression_gates.md)** · Core · khối P5 · phụ thuộc: [035](steps/STEP_035_evaluation_engine_v0.md), [053](steps/STEP_053_tools_build_test.md)  
  Chạy gate một lần trước thay đổi đầu tiên để có baseline; regression gate so với baseline; xử lý test flaky.  
  *Đầu ra:* python/evaluation/baseline.py, regression.py; python/tests/unit/evaluation/
- **[Step 066 – Chữ ký lỗi, failure memory và phát hiện không tiến triển](steps/STEP_066_failure_memory_no_progress.md)** · Core · khối P5 · phụ thuộc: [035](steps/STEP_035_evaluation_engine_v0.md), [036](steps/STEP_036_context_manager_v0.md), [037](steps/STEP_037_agent_core_v0.md), [065](steps/STEP_065_baseline_regression_gates.md)  
  Chuẩn hoá lỗi thành chữ ký, ghi các lần thử vào failure memory (L4), dừng escalated: no_progress khi lặp cùng lỗi.  
  *Đầu ra:* python/evaluation/signatures.py, attempts.py; tích hợp L4 trong python/context/; python/tests/unit/evaluation/test_signatures.py
- **[Step 067 – Gate tests_selected: chọn test liên quan](steps/STEP_067_test_selection.md)** · Important · khối P5 · phụ thuộc: [053](steps/STEP_053_tools_build_test.md), [062](steps/STEP_062_code_intel.md), [065](steps/STEP_065_baseline_regression_gates.md)  
  Chỉ chạy test liên quan tới file đã thay đổi trong vòng lặp, vẫn chạy bộ đầy đủ ở gate cuối theo cấu hình.  
  *Đầu ra:* python/evaluation/selection.py; python/tests/unit/evaluation/test_selection.py
- **[Step 068 – Luồng escalate và phản hồi của người](steps/STEP_068_escalation_flow.md)** · Core · khối P5 · phụ thuộc: [038](steps/STEP_038_agent_runtime_v0.md), [040](steps/STEP_040_http_api_v0.md), [059](steps/STEP_059_workflow_engine_small_task.md), [066](steps/STEP_066_failure_memory_no_progress.md)  
  Báo cáo escalate có cấu trúc (phần xong, phần chưa xong, lý do, bằng chứng); job blocked nhận phản hồi của người qua HTTP rồi chạy tiếp.  
  *Đầu ra:* Cập nhật python/runtime/ và python/interfaces/http/; cập nhật http-api.md; python/tests/e2e/
- **[Step 069 – Gate review tư vấn (needs_attention)](steps/STEP_069_review_gate.md)** · Important · khối P5 · phụ thuộc: [026](steps/STEP_026_model_registry.md), [035](steps/STEP_035_evaluation_engine_v0.md), [037](steps/STEP_037_agent_core_v0.md)  
  Review bằng model chỉ có thể hạ pass xuống needs_attention, không bao giờ tạo pass; checklist review có cấu trúc.  
  *Đầu ra:* python/evaluation/review.py; agent spec reviewer; python/tests/unit/evaluation/test_review.py
- **[Step 070 – Thư viện skill v1 theo lỗi eval](steps/STEP_070_skill_library_v1.md)** · Important · khối P5 · phụ thuộc: [044](steps/STEP_044_metrics_eval_runner.md), [052](steps/STEP_052_skills_system.md)  
  Mở rộng skill theo stack (ADR-027), safe-refactoring, impact-analysis, checklist review — mỗi skill gắn với lỗi quan sát được và có số đo trước/sau.  
  *Đầu ra:* python/plugins/skill/<skill>/; báo cáo đo trước/sau
- **[Step 071 – Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5)](steps/STEP_071_phase5_exit_m5.md)** · Core · khối P5 · phụ thuộc: [044](steps/STEP_044_metrics_eval_runner.md), [065](steps/STEP_065_baseline_regression_gates.md), [066](steps/STEP_066_failure_memory_no_progress.md), [067](steps/STEP_067_test_selection.md), [068](steps/STEP_068_escalation_flow.md), [069](steps/STEP_069_review_gate.md), [070](steps/STEP_070_skill_library_v1.md)  
  Kiểm tra regression rate và tỷ lệ lặp lại cách sửa đã thất bại giảm so với Phase 4.  
  *Đầu ra:* Báo cáo M5
- **[Step 072 – delegate, await_jobs và job con (P6a)](steps/STEP_072_delegate_subjobs.md)** · Advanced · khối P6 · phụ thuộc: [016](steps/STEP_016_contracts_as_code.md), [027](steps/STEP_027_budget_manager.md), [030](steps/STEP_030_permission_gate.md), [037](steps/STEP_037_agent_core_v0.md), [038](steps/STEP_038_agent_runtime_v0.md), [039](steps/STEP_039_resume_recovery.md), [093](steps/STEP_093_delegate_single_level.md)  
  Tool điều khiển delegate/await_jobs; spawn_child kiểm delegate_targets, quyền con ⊆ cha, cấp ngân sách, giới hạn độ sâu và số job con.  
  *Đầu ra:* python/multi_agent/delegate.py; RuntimeHandle.spawn_child; python/tests/unit/multi_agent/; python/tests/e2e/
- **[Step 073 – Worktree cho job ghi (P6a)](steps/STEP_073_worktree_lifecycle.md)** · Advanced · khối P6 · phụ thuộc: [029](steps/STEP_029_workspace_path_checkpoint.md), [039](steps/STEP_039_resume_recovery.md), [072](steps/STEP_072_delegate_subjobs.md)  
  Mỗi job ghi chạy trong worktree và nhánh shiro/<session>/<job> riêng; tạo, gán workspace_root, dọn, gắn lại khi resume.  
  *Đầu ra:* python/execution/worktree.py; python/tests/integration/execution/test_worktree.py
- **[Step 074 – Scheduler song song theo DAG và tập file sở hữu (P6a)](steps/STEP_074_parallel_scheduler.md)** · Advanced · khối P6 · phụ thuộc: [058](steps/STEP_058_planning_artifacts.md), [072](steps/STEP_072_delegate_subjobs.md), [073](steps/STEP_073_worktree_lifecycle.md)  
  Chạy song song job không phụ thuộc và có tập file sở hữu không giao nhau; giới hạn đồng thời toàn cục/provider/team; phụ thuộc fail → blocked.  
  *Đầu ra:* python/runtime/scheduler.py; ADR đóng OQ-14; python/tests/unit/runtime/test_scheduler.py
- **[Step 075 – Merge kết quả worker và integration gate; chốt OQ-21 (P6a)](steps/STEP_075_merge_integration_gate.md)** · Advanced · khối P6 · phụ thuộc: [035](steps/STEP_035_evaluation_engine_v0.md), [073](steps/STEP_073_worktree_lifecycle.md), [074](steps/STEP_074_parallel_scheduler.md)  
  Merge vào nhánh tích hợp theo chiến lược OQ-21, xử lý conflict (manager hoặc escalate), integration gate bắt buộc sau mỗi merge.  
  *Đầu ra:* python/execution/merge.py; ADR đóng OQ-21; python/tests/integration/execution/test_merge.py
- **[Step 077 – PM agent và quyết định cấp điều phối (P6b)](steps/STEP_077_pm_agent_orchestration.md)** · Advanced · khối P6 · phụ thuộc: [026](steps/STEP_026_model_registry.md), [059](steps/STEP_059_workflow_engine_small_task.md), [076](steps/STEP_076_team_registry_plugins.md)  
  Người dùng chọn model cho PM; PM đề xuất cấp 0/1/2 kèm lý do và chọn team; người dùng ghi đè cấp hoặc danh sách team.  
  *Đầu ra:* AgentSpec PM + prompt; mở khoá option chọn model PM trong allowlist config; python/tests/e2e/
- **[Step 078 – Workflow large_project và workflow plugin (P6b)](steps/STEP_078_workflow_large_project.md)** · Advanced · khối P6 · phụ thuộc: [059](steps/STEP_059_workflow_engine_small_task.md), [066](steps/STEP_066_failure_memory_no_progress.md), [068](steps/STEP_068_escalation_flow.md), [075](steps/STEP_075_merge_integration_gate.md), [076](steps/STEP_076_team_registry_plugins.md), [077](steps/STEP_077_pm_agent_orchestration.md)  
  analyze → implement → verify; vòng implement↔verify có max_iterations và dừng khi không tiến triển; mở workflow cho plugin.  
  *Đầu ra:* python/planning/workflows/large_project.json; loader kind workflow; python/tests/e2e/
- **[Step 079 – Chọn model theo vai trò từ registry; chốt OQ-16 (P6b)](steps/STEP_079_model_routing.md)** · Advanced · khối P6 · phụ thuộc: [026](steps/STEP_026_model_registry.md), [076](steps/STEP_076_team_registry_plugins.md), [077](steps/STEP_077_pm_agent_orchestration.md)  
  Phân giải model cho từng vai trò theo thứ tự người dùng > dự án > team manifest > gợi ý registry; ghi lý do chọn.  
  *Đầu ra:* Cập nhật python/providers/registry.py; ADR đóng OQ-16; python/tests/unit/providers/test_routing.py
- **[Step 080 – Tool group web (fetch)](steps/STEP_080_tools_web_fetch.md)** · Advanced · khối P6 · phụ thuộc: [030](steps/STEP_030_permission_gate.md), [036](steps/STEP_036_context_manager_v0.md), [047](steps/STEP_047_plugin_loader.md), [050](steps/STEP_050_plugin_conformance.md)  
  web.fetch tài liệu với effects network, allowlist domain, làm sạch HTML, đóng khung nội dung, chống rò rỉ dữ liệu qua URL.  
  *Đầu ra:* python/plugins/tool_group/web/; python/tests/unit/tools/web/
- **[Step 081 – Tool group database qua MCP](steps/STEP_081_tools_database_mcp.md)** · Advanced · khối P6 · phụ thuộc: [030](steps/STEP_030_permission_gate.md), [049](steps/STEP_049_mcp_runtime.md), [050](steps/STEP_050_plugin_conformance.md)  
  Truy vấn Oracle/PostgreSQL qua MCP, mặc định chỉ đọc; câu lệnh ghi là write/destructive và phải qua phê duyệt.  
  *Đầu ra:* Manifest MCP database + phân loại câu lệnh SQL; python/tests/integration/tools/test_database.py
- **[Step 082 – Tool group browser cho kiểm thử UI](steps/STEP_082_tools_browser.md)** · Advanced · khối P6 · phụ thuộc: [030](steps/STEP_030_permission_gate.md), [049](steps/STEP_049_mcp_runtime.md), [050](steps/STEP_050_plugin_conformance.md), [054](steps/STEP_054_background_processes.md)  
  Kiểm thử UI bằng browser headless qua MCP, chạy cùng dev server nền; ảnh chụp và trace thành artifact.  
  *Đầu ra:* Manifest MCP browser; python/tests/integration/tools/test_browser.py
- **[Step 083 – Kết thúc khối P6: so sánh các cấp điều phối (M6)](steps/STEP_083_phase6_exit_m6.md)** · Advanced · khối P6 · phụ thuộc: [044](steps/STEP_044_metrics_eval_runner.md), [075](steps/STEP_075_merge_integration_gate.md), [078](steps/STEP_078_workflow_large_project.md), [079](steps/STEP_079_model_routing.md)  
  Chạy cấp 0, 1, 2 trên cùng tập task song song hoá được; quyết định có bật đa tác nhân làm mặc định; kiểm không có conflict chưa xử lý.  
  *Đầu ra:* Báo cáo M6
- **[Step 084 – Eval nội bộ v1](steps/STEP_084_eval_v1.md)** · Important · khối P7 · phụ thuộc: [011](steps/STEP_011_eval_v0_dataset.md), [044](steps/STEP_044_metrics_eval_runner.md)  
  Mở rộng eval lên ≥50 task, giữ tập held-out riêng, giữ tương thích runner.  
  *Đầu ra:* Bộ task eval v1 (repo eval); cập nhật mô tả bộ task
- **[Step 085 – Chạy Terminal-Bench 2.0 qua Harbor (tham khảo)](steps/STEP_085_terminal_bench.md)** · Advanced · khối P7 · phụ thuộc: [009](steps/STEP_009_research_evaluation_method.md), [084](steps/STEP_084_eval_v1.md)  
  Chạy Terminal-Bench 2.0 qua Harbor để có số tham khảo so với agent khác.  
  *Đầu ra:* Báo cáo Terminal-Bench (tách cột tự đo / bên thứ ba)
- **[Step 086 – Tối ưu cache, chi phí và hiệu chỉnh Model Registry](steps/STEP_086_cost_cache_registry_calibration.md)** · Important · khối P7 · phụ thuộc: [023](steps/STEP_023_adapter_anthropic.md), [026](steps/STEP_026_model_registry.md), [048](steps/STEP_048_tool_discovery.md), [084](steps/STEP_084_eval_v1.md)  
  Tăng cache hit và giảm chi phí; ánh xạ khám phá tool sang cơ chế native của provider nếu có lợi; cập nhật chỉ số registry từ eval; hiệu chỉnh OQ-12.  
  *Đầu ra:* Báo cáo tối ưu; cập nhật registry data; ADR nếu đổi cơ chế
- **[Step 087 – Nâng cấp cô lập (sandbox) trên Windows](steps/STEP_087_sandbox_windows.md)** · Advanced · khối P7 · phụ thuộc: [007](steps/STEP_007_research_security_windows.md), [028](steps/STEP_028_process_runner_windows.md), [043](steps/STEP_043_security_test_suite.md)  
  Hiện thực phương án cô lập mạnh hơn chính sách theo kết quả T6 (restricted token, AppContainer, Windows Sandbox…).  
  *Đầu ra:* Cập nhật python/platforms/windows/; ADR sandbox; mở rộng python/tests/security/
- **[Step 088 – Memory dài hạn do agent ghi (OQ-10)](steps/STEP_088_long_term_memory.md)** · Advanced · khối P7 · phụ thuộc: [036](steps/STEP_036_context_manager_v0.md), [066](steps/STEP_066_failure_memory_no_progress.md), [084](steps/STEP_084_eval_v1.md)  
  Chốt OQ-10; nếu chấp nhận, hiện thực memory dài hạn trong `~/.shiro/memory/<dự án>/` (ADR-025) có kiểm soát và đo lợi ích.  
  *Đầu ra:* ADR đóng OQ-10; (nếu chấp nhận) python/context/memory.py
- **[Step 089 – Quyết định ngôn ngữ dài hạn của lõi (OQ-20)](steps/STEP_089_core_language_decision.md)** · Important · khối P7 · phụ thuộc: [084](steps/STEP_084_eval_v1.md), [086](steps/STEP_086_cost_cache_registry_calibration.md)  
  Quyết định giữ Python hay viết lại lõi dựa trên số đo hiệu năng, độ tin cậy, chi phí bảo trì; hợp đồng plugin trung lập ngôn ngữ phải giữ nguyên.  
  *Đầu ra:* Báo cáo số đo; ADR đóng OQ-20
- **[Step 090 – Tài liệu người dùng, vận hành và phát triển plugin](steps/STEP_090_documentation.md)** · Important · khối P7 · phụ thuộc: [015](steps/STEP_015_ci_and_checks.md), [040](steps/STEP_040_http_api_v0.md), [056](steps/STEP_056_external_plugin_sample_guide.md), [078](steps/STEP_078_workflow_large_project.md)  
  Hướng dẫn cài đặt trên Windows, cấu hình, vận hành server HTTP, HTTP API reference, viết tool/team/skill/workflow, xử lý sự cố.  
  *Đầu ra:* docs/guides/ (installation, configuration, operations, http-api reference, plugin/team/skill authoring, troubleshooting)
- **[Step 091 – Báo cáo M7 và phát hành v1.0](steps/STEP_091_release_v1_m7.md)** · Important · khối P7 · phụ thuộc: [084](steps/STEP_084_eval_v1.md), [086](steps/STEP_086_cost_cache_registry_calibration.md), [089](steps/STEP_089_core_language_decision.md), [090](steps/STEP_090_documentation.md)  
  Báo cáo benchmark và tối ưu (M7); phát hành v1.0: shiro_api 1.0, đóng gói, changelog, chính sách nâng cấp event schema, checklist phát hành.  
  *Đầu ra:* Báo cáo M7; CHANGELOG.md; quy trình phát hành; tag v1.0

## 6. Ngoài phạm vi kế hoạch

| Hạng mục | Lý do | Muốn đưa vào thì |
|---|---|---|
| CLI | Dự trù cho tương lai; giai đoạn hiện tại chỉ HTTP API (ADR-022). Chỉ giữ `python/interfaces/cli/` có README cảnh báo | Cần ADR mới thay ADR-022, rồi thêm Step |
| Đa nền tảng (Linux, macOS, WSL2) | Dự trù; hiện chỉ Windows native (ADR-022). Chỉ giữ `python/platforms/posix/` | Cần ADR mới; Step 085 (Terminal-Bench) đang bị chặn vì điểm này |
| IDE extension, ACP | ADR-002, OQ-17 | ADR mới |
| Autocomplete, nền tảng low-code làm runtime | ADR-021 | ADR mới |
| Huấn luyện / fine-tune model | overview.md §2 | — |
