# Các giai đoạn phát triển

> Cập nhật 2026-11-30. Thứ tự xây theo 5 giai đoạn A–E (ADR-036, [roadmap](../planning/roadmap.md)); điều kiện kết thúc giai đoạn lấy từ roadmap, thêm cột Step kiểm chứng. Phase P1–P7 của bản 0.1 giữ làm khối chức năng.

## Tổng quan

| Giai đoạn | Mục tiêu | Số Step | Core | Important | Advanced | Kết thúc |
|---|---|---|---|---|---|---|
| A — Lõi tối thiểu | Một agent đơn sửa được code thật trên Windows bằng các tool có sẵn (file, tìm kiếm, git đọc, shell), viết dưới dạng plugin tool: vòng lặp agent, tool cơ bản, quản lý context, với an toàn tối thiểu. Lõi không chứa code của tool nào (ADR-037). HTTP API chỉ là lớp kết nối giữa backend và giao diện. | 30 | 30 | 0 | 0 | [042](steps/STEP_042_mvp_e2e_integration.md) |
| B — Plugin hoá và nhóm công việc | Mở rộng bằng plugin mà không sửa lõi; team code, test, analysis và tool group bật, tắt được bằng cấu hình (ADR-035). | 12 | 6 | 5 | 1 | [094](steps/STEP_094_stage_b_exit.md) |
| C — Độ tin cậy: quyền và resume | Chạy được ở chế độ tự chủ có kiểm soát: Permission Gate đầy đủ, resume, bộ test bảo mật. | 4 | 4 | 0 | 0 | [043](steps/STEP_043_security_test_suite.md) |
| D — Evals | Đo được chất lượng và so được với baseline: bộ task eval, baseline, gate kiểm chứng; contracts và tài liệu v1. | 11 | 10 | 1 | 0 | [045](steps/STEP_045_phase2_exit_m2.md) |
| E — Nâng cao | Nâng cao theo các khối của bản 0.1: MCP và chọn tool (P3), tác vụ dài (P4), tự sửa lỗi (P5), đa tác nhân (P6), benchmark và phát hành (P7). | 38 | 13 | 11 | 14 | [091](steps/STEP_091_release_v1_m7.md) |
| **Tổng** | | **95** | **63** | **17** | **15** | |

Quy tắc cổng: Step của giai đoạn sau chờ Step kết thúc giai đoạn trước; trong E, Step của mỗi khối chờ mốc của khối trước (057, 064, 071, 083). Step nghiên cứu không cần cổng. Chủ dự án có thể cho làm sớm một Step khi mọi phụ thuộc kỹ thuật đã xong (ghi vào nhật ký Step). Chi tiết: [DEPENDENCIES.md](DEPENDENCIES.md).

## A — Lõi tối thiểu

**Mục tiêu:** Một agent đơn sửa được code thật trên Windows bằng các tool có sẵn (file, tìm kiếm, git đọc, shell), viết dưới dạng plugin tool: vòng lặp agent, tool cơ bản, quản lý context, với an toàn tối thiểu. Lõi không chứa code của tool nào (ADR-037). HTTP API chỉ là lớp kết nối giữa backend và giao diện.

**Hiện trạng:** Đã có: Step 001, 002 (tài liệu, quyết định), 014 (khung project). Các Step còn lại NOT_STARTED; bắt đầu được ngay.

**Step kết thúc:** [Step 042 – Kết thúc giai đoạn A: demo end-to-end và smoke eval](steps/STEP_042_mvp_e2e_integration.md)

**Điều kiện kết thúc giai đoạn:**

| Điều kiện (roadmap) | Step kiểm chứng |
|---|---|
| Agent dùng tool sửa được một bug trong repo Python mẫu bằng model thật; người dùng gửi việc, theo dõi và phê duyệt từ giao diện | [042](steps/STEP_042_mvp_e2e_integration.md) |
| Smoke eval 5–10 task có kết quả ghi lại | [042](steps/STEP_042_mvp_e2e_integration.md) |
| Không có thao tác ghi nào ra ngoài workspace trong test e2e | [042](steps/STEP_042_mvp_e2e_integration.md), [092](steps/STEP_092_guard_minimal.md) |
| Lõi không chứa code tool: mọi tool, kể cả finish và ask_user, nạp từ python/plugins/ qua loader | [095](steps/STEP_095_plugin_loader_v0.md), [042](steps/STEP_042_mvp_e2e_integration.md) |

**Làm song song:** Nhánh provider làm trước (ADR-039): 095 → 020 → 021 → 022, 023 → 026, mốc gọi được Claude thật qua plugin trước khi làm Agent Core. Sau đó execution (028–029, 092), tool (031–034), ngân sách (027). Hội tụ ở Context Manager (036), Agent Core (037) và Runtime (038). Step 003, 004 làm trước Step dùng kết quả (021, 019).

**Rủi ro liên quan:** [I-05](ISSUES.md#i-05), [I-07](ISSUES.md#i-07), [I-09](ISSUES.md#i-09), [I-10](ISSUES.md#i-10), [I-18](ISSUES.md#i-18)

| Step | Tên | Khối | Phân loại | Trạng thái |
|---|---|---|---|---|
| [001](steps/STEP_001_docs_reconciliation.md) | Rà soát nhất quán bộ tài liệu planning (P1-01) | P1 | Core | COMPLETED |
| [002](steps/STEP_002_owner_decisions.md) | Chủ dự án chốt các quyết định trước Phase 2 (P1-02) | P1 | Core | COMPLETED |
| [003](steps/STEP_003_http_api_design.md) | Thiết kế HTTP API v0 và chọn stack HTTP | P1 | Core | NOT_STARTED |
| [004](steps/STEP_004_research_agent_loop_state.md) | Nghiên cứu T1: vòng lặp agent và state; chốt OQ-08 | P1 | Core | NOT_STARTED |
| [014](steps/STEP_014_project_skeleton.md) | Khung project và công cụ phát triển (P2-01) | P2 | Core | COMPLETED |
| [015](steps/STEP_015_ci_and_checks.md) | CI trên Windows, script kiểm tra và kiểm tra tài liệu | P2 | Core | NOT_STARTED |
| [016](steps/STEP_016_contracts_as_code.md) | Contracts as code và quy tắc phân lớp package | P2 | Core | NOT_STARTED |
| [020](steps/STEP_020_canonical_format_scripted_provider.md) | Định dạng canonical, ProviderAdapter và provider giả | P2 | Core | NOT_STARTED |
| [017](steps/STEP_017_secrets_redaction_logging.md) | Secrets, redaction và logging có cấu trúc | P2 | Core | NOT_STARTED |
| [021](steps/STEP_021_provider_transport.md) | Provider transport: HTTP client, retry, lỗi chuẩn hoá, SSE, record/replay | P2 | Core | NOT_STARTED |
| [018](steps/STEP_018_layered_config.md) | Cấu hình nhiều lớp (P2-03) | P2 | Core | NOT_STARTED |
| [095](steps/STEP_095_plugin_loader_v0.md) | Plugin loader v0: nạp plugin đi kèm từ manifest | P2 | Core | NOT_STARTED |
| [022](steps/STEP_022_adapter_openai_compatible.md) | Adapter openai_compatible (OpenAI, vLLM) (P2-04) | P2 | Core | NOT_STARTED |
| [023](steps/STEP_023_adapter_anthropic.md) | Adapter anthropic (P2-05) | P2 | Core | NOT_STARTED |
| [026](steps/STEP_026_model_registry.md) | Model Registry v0 (P2-06) | P2 | Core | NOT_STARTED |
| [019](steps/STEP_019_session_store.md) | Session store: event log, artifact store và replay (P2-02) | P2 | Core | NOT_STARTED |
| [027](steps/STEP_027_budget_manager.md) | Budget manager và kế toán usage (P2-13) | P2 | Core | NOT_STARTED |
| [028](steps/STEP_028_process_runner_windows.md) | Process runner trên Windows (P2-09 phần 1) | P2 | Core | NOT_STARTED |
| [029](steps/STEP_029_workspace_path_checkpoint.md) | Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2) | P2 | Core | NOT_STARTED |
| [092](steps/STEP_092_guard_minimal.md) | Guard tối thiểu cho giai đoạn A | P2 | Core | NOT_STARTED |
| [031](steps/STEP_031_tool_registry.md) | Tool Registry v0 và tool điều khiển cơ bản | P2 | Core | NOT_STARTED |
| [032](steps/STEP_032_tools_operating_system.md) | Tool group operating_system (P2-10 phần) | P2 | Core | NOT_STARTED |
| [033](steps/STEP_033_tools_search_git_read.md) | Tool group search và git chỉ đọc (P2-10 phần) | P2 | Core | NOT_STARTED |
| [034](steps/STEP_034_tools_shell_run.md) | Tool shell.run (P2-10 phần) | P2 | Core | NOT_STARTED |
| [036](steps/STEP_036_context_manager_v0.md) | Context Manager v0 (P2-08) | P2 | Core | NOT_STARTED |
| [037](steps/STEP_037_agent_core_v0.md) | Agent Core v0 (P2-07) | P2 | Core | NOT_STARTED |
| [038](steps/STEP_038_agent_runtime_v0.md) | Agent Runtime v0: session, job và phê duyệt | P2 | Core | NOT_STARTED |
| [040](steps/STEP_040_http_api_v0.md) | HTTP API v0 (P2-14) | P2 | Core | NOT_STARTED |
| [041](steps/STEP_041_default_agent_prompt.md) | AgentSpec mặc định và prompt vai trò v0 | P2 | Core | NOT_STARTED |
| [042](steps/STEP_042_mvp_e2e_integration.md) | Kết thúc giai đoạn A: demo end-to-end và smoke eval | P2 | Core | NOT_STARTED |

## B — Plugin hoá và nhóm công việc

**Mục tiêu:** Mở rộng bằng plugin mà không sửa lõi; team code, test, analysis và tool group bật, tắt được bằng cấu hình (ADR-035).

**Hiện trạng:** Chờ Step 042.

**Step kết thúc:** [Step 094 – Kết thúc giai đoạn B: demo plugin và nhóm công việc](steps/STEP_094_stage_b_exit.md)

**Điều kiện kết thúc giai đoạn:**

| Điều kiện (roadmap) | Step kiểm chứng |
|---|---|
| Tắt một team hay một tool group bằng cấu hình, không sửa code | [094](steps/STEP_094_stage_b_exit.md) |
| Một tool group viết ở thư mục riêng được nạp mà không sửa lõi | [094](steps/STEP_094_stage_b_exit.md) |
| Bộ conformance pass cho mọi plugin đi kèm | [050](steps/STEP_050_plugin_conformance.md), [094](steps/STEP_094_stage_b_exit.md) |

**Làm song song:** Sau plugin loader (047): conformance (050), Hook Bus (051), skills (052), build_test (053), process nền (054), provider plugin gemini (024), khám phá tool (048) song song; delegate một cấp (093) rồi team (076).

**Rủi ro liên quan:** [I-08](ISSUES.md#i-08), [I-10](ISSUES.md#i-10)

| Step | Tên | Khối | Phân loại | Trạng thái |
|---|---|---|---|---|
| [024](steps/STEP_024_adapter_gemini.md) | Adapter gemini (P2-05) | P2 | Important | NOT_STARTED |
| [046](steps/STEP_046_research_extension_trust.md) | Nghiên cứu T9: ranh giới mở rộng và tin cậy plugin; chốt OQ-15 | P3 | Core | NOT_STARTED |
| [047](steps/STEP_047_plugin_loader.md) | Plugin loader và validate manifest (P3-01) | P3 | Core | NOT_STARTED |
| [048](steps/STEP_048_tool_discovery.md) | Giao thức khám phá tool: meta-tool và tool_search (P3-02) | P3 | Core | NOT_STARTED |
| [050](steps/STEP_050_plugin_conformance.md) | Bộ conformance cho plugin (P3-04) | P3 | Core | NOT_STARTED |
| [051](steps/STEP_051_hook_bus.md) | Hook Bus (P3-07) | P3 | Important | NOT_STARTED |
| [052](steps/STEP_052_skills_system.md) | Skills loader và bộ skill đầu tiên (P3-06) | P3 | Important | NOT_STARTED |
| [053](steps/STEP_053_tools_build_test.md) | Tool group build_test (P3-08) | P3 | Important | NOT_STARTED |
| [054](steps/STEP_054_background_processes.md) | Quản lý process nền | P3 | Important | NOT_STARTED |
| [093](steps/STEP_093_delegate_single_level.md) | Delegate một cấp, chạy tuần tự | P6 | Core | NOT_STARTED |
| [076](steps/STEP_076_team_registry_plugins.md) | Team Registry và team plugin (P6b) | P6 | Advanced | NOT_STARTED |
| [094](steps/STEP_094_stage_b_exit.md) | Kết thúc giai đoạn B: demo plugin và nhóm công việc | P3 | Core | NOT_STARTED |

## C — Độ tin cậy: quyền và resume

**Mục tiêu:** Chạy được ở chế độ tự chủ có kiểm soát: Permission Gate đầy đủ, resume, bộ test bảo mật.

**Hiện trạng:** Chờ Step 094. Step 007 (nghiên cứu) làm được bất cứ lúc nào.

**Step kết thúc:** [Step 043 – Kết thúc giai đoạn C: bộ test bảo mật](steps/STEP_043_security_test_suite.md)

**Điều kiện kết thúc giai đoạn:**

| Điều kiện (roadmap) | Step kiểm chứng |
|---|---|
| Không có thao tác ghi ra ngoài phạm vi trong bộ test bảo mật | [043](steps/STEP_043_security_test_suite.md) |
| Chế độ `plan` không ghi được gì | [030](steps/STEP_030_permission_gate.md), [043](steps/STEP_043_security_test_suite.md) |
| Resume hoạt động | [039](steps/STEP_039_resume_recovery.md), [043](steps/STEP_043_security_test_suite.md) |

**Làm song song:** 030 và 039 song song; 043 cuối giai đoạn.

**Rủi ro liên quan:** [I-11](ISSUES.md#i-11), [I-21](ISSUES.md#i-21), [I-22](ISSUES.md#i-22)

| Step | Tên | Khối | Phân loại | Trạng thái |
|---|---|---|---|---|
| [007](steps/STEP_007_research_security_windows.md) | Nghiên cứu T6: bảo mật và sandbox trên Windows | P1 | Core | NOT_STARTED |
| [030](steps/STEP_030_permission_gate.md) | Permission Gate v0 (P2-11) | P2 | Core | NOT_STARTED |
| [039](steps/STEP_039_resume_recovery.md) | Resume và phục hồi sau crash (P2-02 phần) | P2 | Core | NOT_STARTED |
| [043](steps/STEP_043_security_test_suite.md) | Kết thúc giai đoạn C: bộ test bảo mật | P2 | Core | NOT_STARTED |

## D — Evals

**Mục tiêu:** Đo được chất lượng và so được với baseline: bộ task eval, baseline, gate kiểm chứng; contracts và tài liệu v1.

**Hiện trạng:** Chờ Step 043. Step 005, 008, 009 (nghiên cứu) làm được bất cứ lúc nào.

**Step kết thúc:** [Step 045 – Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2)](steps/STEP_045_phase2_exit_m2.md)

**Điều kiện kết thúc giai đoạn:**

| Điều kiện (roadmap) | Step kiểm chứng |
|---|---|
| Tỷ lệ thành công không thấp hơn baseline mini-swe-agent khi dùng cùng model | [045](steps/STEP_045_phase2_exit_m2.md) |
| False completion rate = 0 trên eval v0 | [035](steps/STEP_035_evaluation_engine_v0.md), [045](steps/STEP_045_phase2_exit_m2.md) |
| contracts.md và tài liệu lên v1 | [010](steps/STEP_010_contracts_v1_config_format.md), [013](steps/STEP_013_phase1_exit_review.md) |

**Làm song song:** 009 → 011 → 012 là chuỗi; 035, 044 song song với chuỗi đó; 010 sau 005; 025 sau 008.

**Rủi ro liên quan:** [I-01](ISSUES.md#i-01), [I-02](ISSUES.md#i-02), [I-12](ISSUES.md#i-12), [I-13](ISSUES.md#i-13), [I-17](ISSUES.md#i-17)

| Step | Tên | Khối | Phân loại | Trạng thái |
|---|---|---|---|---|
| [005](steps/STEP_005_research_tool_interface_edit.md) | Nghiên cứu T3: giao diện tool và định dạng edit | P1 | Core | NOT_STARTED |
| [008](steps/STEP_008_research_provider_tool_calling.md) | Nghiên cứu T7: khả năng gọi tool của các model dự kiến | P1 | Core | NOT_STARTED |
| [009](steps/STEP_009_research_evaluation_method.md) | Nghiên cứu T2: phương pháp đánh giá và cách chạy eval trên Windows | P1 | Core | NOT_STARTED |
| [010](steps/STEP_010_contracts_v1_config_format.md) | Contracts v1 và schema cấu hình (P1-10) | P1 | Core | NOT_STARTED |
| [011](steps/STEP_011_eval_v0_dataset.md) | Xây eval v0: bộ task nội bộ (P1-08) | P1 | Core | NOT_STARTED |
| [012](steps/STEP_012_baseline_and_thresholds.md) | Baseline mini-swe-agent, ngưỡng chuyển phase và giá trị mặc định (P1-09, P1-11) | P1 | Core | NOT_STARTED |
| [013](steps/STEP_013_phase1_exit_review.md) | Rà soát điều kiện M1 và nâng tài liệu lên v1 | P1 | Core | NOT_STARTED |
| [025](steps/STEP_025_text_tool_calling.md) | Chế độ gọi tool `text` cho model gọi tool yếu | P2 | Important | NOT_STARTED |
| [035](steps/STEP_035_evaluation_engine_v0.md) | Evaluation Engine v0: gate command và scope (P2-12) | P2 | Core | NOT_STARTED |
| [044](steps/STEP_044_metrics_eval_runner.md) | Chỉ số từ event log và eval runner | P2 | Core | NOT_STARTED |
| [045](steps/STEP_045_phase2_exit_m2.md) | Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2) | P2 | Core | NOT_STARTED |

## E — Nâng cao

**Mục tiêu:** Nâng cao theo các khối của bản 0.1: MCP và chọn tool (P3), tác vụ dài (P4), tự sửa lỗi (P5), đa tác nhân (P6), benchmark và phát hành (P7).

**Hiện trạng:** Chờ Step 045. Step 006 (nghiên cứu) làm được bất cứ lúc nào. Step 085 (Terminal-Bench) đang BLOCKED.

**Step kết thúc:** [Step 091 – Báo cáo M7 và phát hành v1.0](steps/STEP_091_release_v1_m7.md)

**Điều kiện kết thúc giai đoạn:**

| Điều kiện (roadmap) | Step kiểm chứng |
|---|---|
| M3: độ chính xác chọn tool đạt ngưỡng; cache hit không giảm khi bật khám phá tool | [057](steps/STEP_057_phase3_exit_m3.md) |
| M4: không mất mục tiêu sau khi nén context | [060](steps/STEP_060_context_compaction.md), [064](steps/STEP_064_phase4_exit_m4.md) |
| M5: regression rate và tỷ lệ lặp lại cách sửa đã thất bại giảm so với M4 | [071](steps/STEP_071_phase5_exit_m5.md) |
| M6: cấp 1 hoặc 2 thắng cấp 0 trên nhóm task song song hoá được; không có conflict nào không được xử lý | [075](steps/STEP_075_merge_integration_gate.md), [083](steps/STEP_083_phase6_exit_m6.md) |
| M7: báo cáo benchmark và tối ưu; quyết định OQ-20; phát hành v1.0 | [089](steps/STEP_089_core_language_decision.md), [091](steps/STEP_091_release_v1_m7.md) |

**Làm song song:** Mỗi khối chờ mốc của khối trước: P3 (049, 055, 056, 057) sau 045; P4 (058–064) sau 057; P5 (065–071) sau 064; P6 (072–083) sau 071; P7 (084–091) sau 083.

**Rủi ro liên quan:** [I-01](ISSUES.md#i-01), [I-08](ISSUES.md#i-08), [I-11](ISSUES.md#i-11)

| Step | Tên | Khối | Phân loại | Trạng thái |
|---|---|---|---|---|
| [006](steps/STEP_006_research_context_large_repo.md) | Nghiên cứu T4: context và repo lớn | P1 | Core | NOT_STARTED |
| [049](steps/STEP_049_mcp_runtime.md) | Runtime MCP qua stdio (P3-03) | P3 | Core | NOT_STARTED |
| [055](steps/STEP_055_tools_package.md) | Tool group package | P3 | Important | NOT_STARTED |
| [056](steps/STEP_056_external_plugin_sample_guide.md) | Tool group mẫu ngoài repo lõi (C# qua MCP) và hướng dẫn viết plugin (P3-09) | P3 | Core | NOT_STARTED |
| [057](steps/STEP_057_phase3_exit_m3.md) | Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3) | P3 | Core | NOT_STARTED |
| [058](steps/STEP_058_planning_artifacts.md) | Planning Engine v0: artifact kế hoạch và validate | P4 | Core | NOT_STARTED |
| [059](steps/STEP_059_workflow_engine_small_task.md) | Workflow engine và workflow small_task | P4 | Core | NOT_STARTED |
| [060](steps/STEP_060_context_compaction.md) | Nén context và handoff; chốt OQ-24 | P4 | Core | NOT_STARTED |
| [061](steps/STEP_061_edit_format_final.md) | Thử nghiệm và chốt định dạng edit (OQ-06) | P4 | Core | NOT_STARTED |
| [062](steps/STEP_062_code_intel.md) | Tool group code_intel (OQ-07) | P4 | Important | NOT_STARTED |
| [063](steps/STEP_063_undo_and_commit_policy.md) | Hoàn tác qua checkpoint và chính sách commit/push (OQ-22) | P4 | Important | NOT_STARTED |
| [064](steps/STEP_064_phase4_exit_m4.md) | Kết thúc khối P4: task nhiều file và task dài (M4) | P4 | Core | NOT_STARTED |
| [065](steps/STEP_065_baseline_regression_gates.md) | Baseline gate, regression gate và test flaky | P5 | Core | NOT_STARTED |
| [066](steps/STEP_066_failure_memory_no_progress.md) | Chữ ký lỗi, failure memory và phát hiện không tiến triển | P5 | Core | NOT_STARTED |
| [067](steps/STEP_067_test_selection.md) | Gate tests_selected: chọn test liên quan | P5 | Important | NOT_STARTED |
| [068](steps/STEP_068_escalation_flow.md) | Luồng escalate và phản hồi của người | P5 | Core | NOT_STARTED |
| [069](steps/STEP_069_review_gate.md) | Gate review tư vấn (needs_attention) | P5 | Important | NOT_STARTED |
| [070](steps/STEP_070_skill_library_v1.md) | Thư viện skill v1 theo lỗi eval | P5 | Important | NOT_STARTED |
| [071](steps/STEP_071_phase5_exit_m5.md) | Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5) | P5 | Core | NOT_STARTED |
| [072](steps/STEP_072_delegate_subjobs.md) | delegate, await_jobs và job con (P6a) | P6 | Advanced | NOT_STARTED |
| [073](steps/STEP_073_worktree_lifecycle.md) | Worktree cho job ghi (P6a) | P6 | Advanced | NOT_STARTED |
| [074](steps/STEP_074_parallel_scheduler.md) | Scheduler song song theo DAG và tập file sở hữu (P6a) | P6 | Advanced | NOT_STARTED |
| [075](steps/STEP_075_merge_integration_gate.md) | Merge kết quả worker và integration gate; chốt OQ-21 (P6a) | P6 | Advanced | NOT_STARTED |
| [077](steps/STEP_077_pm_agent_orchestration.md) | PM agent và quyết định cấp điều phối (P6b) | P6 | Advanced | NOT_STARTED |
| [078](steps/STEP_078_workflow_large_project.md) | Workflow large_project và workflow plugin (P6b) | P6 | Advanced | NOT_STARTED |
| [079](steps/STEP_079_model_routing.md) | Chọn model theo vai trò từ registry; chốt OQ-16 (P6b) | P6 | Advanced | NOT_STARTED |
| [080](steps/STEP_080_tools_web_fetch.md) | Tool group web (fetch) | P6 | Advanced | NOT_STARTED |
| [081](steps/STEP_081_tools_database_mcp.md) | Tool group database qua MCP | P6 | Advanced | NOT_STARTED |
| [082](steps/STEP_082_tools_browser.md) | Tool group browser cho kiểm thử UI | P6 | Advanced | NOT_STARTED |
| [083](steps/STEP_083_phase6_exit_m6.md) | Kết thúc khối P6: so sánh các cấp điều phối (M6) | P6 | Advanced | NOT_STARTED |
| [084](steps/STEP_084_eval_v1.md) | Eval nội bộ v1 | P7 | Important | NOT_STARTED |
| [085](steps/STEP_085_terminal_bench.md) | Chạy Terminal-Bench 2.0 qua Harbor (tham khảo) | P7 | Advanced | BLOCKED |
| [086](steps/STEP_086_cost_cache_registry_calibration.md) | Tối ưu cache, chi phí và hiệu chỉnh Model Registry | P7 | Important | NOT_STARTED |
| [087](steps/STEP_087_sandbox_windows.md) | Nâng cấp cô lập (sandbox) trên Windows | P7 | Advanced | NOT_STARTED |
| [088](steps/STEP_088_long_term_memory.md) | Memory dài hạn do agent ghi (OQ-10) | P7 | Advanced | NOT_STARTED |
| [089](steps/STEP_089_core_language_decision.md) | Quyết định ngôn ngữ dài hạn của lõi (OQ-20) | P7 | Important | NOT_STARTED |
| [090](steps/STEP_090_documentation.md) | Tài liệu người dùng, vận hành và phát triển plugin | P7 | Important | NOT_STARTED |
| [091](steps/STEP_091_release_v1_m7.md) | Báo cáo M7 và phát hành v1.0 | P7 | Important | NOT_STARTED |

## Ngoài 5 giai đoạn

CLI và hỗ trợ đa nền tảng có trong khung dài hạn nhưng chưa xếp giai đoạn (ADR-022). Chỉ giữ thư mục dự trù `python/interfaces/cli/` và `python/platforms/posix/`. Muốn đưa vào giai đoạn nào cần ADR mới, sau đó thêm Step theo quy tắc ở [README.md](README.md) §6.
