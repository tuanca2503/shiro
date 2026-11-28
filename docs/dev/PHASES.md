# Các giai đoạn phát triển

> Cập nhật 2026-11-28. Cấu trúc 7 phase lấy theo [roadmap](../planning/roadmap.md) `[THỐNG NHẤT]`; điều kiện chuyển phase giữ nguyên như roadmap, chỉ thêm cột Step kiểm chứng.

## Tổng quan

| Phase | Mục tiêu | Step | Core | Important | Advanced | Kết thúc / milestone |
|---|---|---|---|---|---|---|
| P1 — Research & Architecture | Chốt kiến trúc và hợp đồng; có số đo baseline để mọi quyết định sau có căn cứ. | 001–013 (13) | 13 | 0 | 0 | [013](steps/STEP_013_phase1_exit_review.md) (M1) |
| P2 — Core Runtime (MVP agent đơn, cấp 0) | Một agent đơn (cấp 0) sửa được code thật trên Windows, điều khiển qua HTTP API, có kiểm soát quyền và có bằng chứng thực thi. | 014–045 (32) | 30 | 2 | 0 | [045](steps/STEP_045_phase2_exit_m2.md) (M2) |
| P3 — Tool System & Skills | Mở rộng được bằng plugin mà không phải sửa lõi: manifest, khám phá tool theo tầng, MCP, skill, hook. | 046–057 (12) | 7 | 5 | 0 | [057](steps/STEP_057_phase3_exit_m3.md) (M3) |
| P4 — Coding Workflow | Làm tốt các tác vụ nhiều file và kéo dài: kế hoạch có cấu trúc, workflow, nén context, hiểu repo lớn, hoàn tác. | 058–064 (7) | 5 | 2 | 0 | [064](steps/STEP_064_phase4_exit_m4.md) (M4) |
| P5 — Testing & Self-Correction | Tự sửa lỗi hiệu quả và biết lúc dừng: baseline/regression gate, failure memory, phát hiện không tiến triển, escalate, review tư vấn. | 065–071 (7) | 4 | 3 | 0 | [071](steps/STEP_071_phase5_exit_m5.md) (M5) |
| P6 — Multi-Agent & Advanced Capabilities | Đa tác nhân phân cấp PM → team → worker (ADR-009) chỉ khi có lợi; tool group nâng cao. | 072–083 (12) | 0 | 0 | 12 | [083](steps/STEP_083_phase6_exit_m6.md) (M6) |
| P7 — Benchmark & Optimization | Benchmark, tối ưu chi phí và cache, hiệu chỉnh Model Registry, quyết định ngôn ngữ lõi, tài liệu và phát hành v1.0. | 084–091 (8) | 0 | 5 | 3 | [091](steps/STEP_091_release_v1_m7.md) (M7) |
| **Tổng** | | **91** | **59** | **17** | **15** | |

Quy tắc cổng: Step thuộc phase N chờ Step kết thúc phase N-1, trừ Step nghiên cứu. Chủ dự án có thể cho làm sớm một Step khi mọi phụ thuộc kỹ thuật đã xong (ghi vào nhật ký Step). Chi tiết: [DEPENDENCIES.md](DEPENDENCIES.md).

## P1 — Research & Architecture

**Mục tiêu:** Chốt kiến trúc và hợp đồng; có số đo baseline để mọi quyết định sau có căn cứ.

**Hiện trạng:** Đang thực hiện: Step 001 và Step 002 COMPLETED (tài liệu đã rà soát; mọi quyết định của chủ dự án đã có); Step 003–013 NOT_STARTED.

**Milestone:** M1 — [Step 013 – Kết thúc Phase 1: kiểm tra điều kiện và nâng tài liệu lên v1 (M1)](steps/STEP_013_phase1_exit_review.md)

**Điều kiện chuyển phase:**

| Điều kiện (roadmap) | Step kiểm chứng |
|---|---|
| OQ-01..OQ-05 đã đóng (đã đóng hết ngày 2026-11-28: ADR-023, 005, 010, 026, 027) | [002](steps/STEP_002_owner_decisions.md) |
| ADR-005 và ADR-010 có trạng thái cuối (cả hai Accepted ngày 2026-11-28) | [002](steps/STEP_002_owner_decisions.md) |
| Có số baseline trên eval v0 | [012](steps/STEP_012_baseline_and_thresholds.md) |
| OQ-08 và OQ-09 đã đóng | [004](steps/STEP_004_research_agent_loop_state.md), [010](steps/STEP_010_contracts_v1_config_format.md) |
| OQ-25 đã đóng (bổ sung bởi ADR-022; đã đóng bằng ADR-024 ngày 2026-11-28) | [002](steps/STEP_002_owner_decisions.md) |

**Làm song song:** Bắt đầu được ngay (Step 002 đã xong): 001, 003, 004, 005, 006, 007, 008, 009. Sau 009: 011. Sau 008 + 011: 012. Ngoài điều kiện của roadmap, Step 013 kiểm thêm các tiền đề Phase 2 cần (OQ-12, ADR chọn stack HTTP); chủ dự án có thể bỏ qua từng mục và ghi lý do.

**Rủi ro liên quan:** [I-01](ISSUES.md#i-01), [I-02](ISSUES.md#i-02), [I-12](ISSUES.md#i-12), [I-13](ISSUES.md#i-13)

| Step | Tên | Phân loại | Trạng thái |
|---|---|---|---|
| [001](steps/STEP_001_docs_reconciliation.md) | Rà soát nhất quán bộ tài liệu planning (P1-01) | Core | COMPLETED |
| [002](steps/STEP_002_owner_decisions.md) | Chủ dự án chốt các quyết định trước Phase 2 (P1-02) | Core | COMPLETED |
| [003](steps/STEP_003_http_api_design.md) | Thiết kế HTTP API v0 và chọn stack HTTP | Core | NOT_STARTED |
| [004](steps/STEP_004_research_agent_loop_state.md) | Nghiên cứu T1: vòng lặp agent và state; chốt OQ-08 | Core | NOT_STARTED |
| [005](steps/STEP_005_research_tool_interface_edit.md) | Nghiên cứu T3: giao diện tool và định dạng edit | Core | NOT_STARTED |
| [006](steps/STEP_006_research_context_large_repo.md) | Nghiên cứu T4: context và repo lớn | Core | NOT_STARTED |
| [007](steps/STEP_007_research_security_windows.md) | Nghiên cứu T6: bảo mật và sandbox trên Windows | Core | NOT_STARTED |
| [008](steps/STEP_008_research_provider_tool_calling.md) | Nghiên cứu T7: khả năng gọi tool của các model dự kiến | Core | NOT_STARTED |
| [009](steps/STEP_009_research_evaluation_method.md) | Nghiên cứu T2: phương pháp đánh giá và cách chạy eval trên Windows | Core | NOT_STARTED |
| [010](steps/STEP_010_contracts_v1_config_format.md) | Contracts v1 và chốt định dạng cấu hình (OQ-09) | Core | NOT_STARTED |
| [011](steps/STEP_011_eval_v0_dataset.md) | Xây eval v0: bộ task nội bộ (P1-08) | Core | NOT_STARTED |
| [012](steps/STEP_012_baseline_and_thresholds.md) | Baseline mini-swe-agent, ngưỡng chuyển phase và giá trị mặc định (P1-09, P1-11) | Core | NOT_STARTED |
| [013](steps/STEP_013_phase1_exit_review.md) | Kết thúc Phase 1: kiểm tra điều kiện và nâng tài liệu lên v1 (M1) | Core | NOT_STARTED |

## P2 — Core Runtime (MVP agent đơn, cấp 0)

**Mục tiêu:** Một agent đơn (cấp 0) sửa được code thật trên Windows, điều khiển qua HTTP API, có kiểm soát quyền và có bằng chứng thực thi.

**Hiện trạng:** Step 014 (khung project) đã COMPLETED trước cổng theo yêu cầu chủ dự án. Các Step khác chờ cổng Step 013.

**Milestone:** M2 — [Step 045 – Kết thúc Phase 2: eval v0 so với baseline (P2-15, M2)](steps/STEP_045_phase2_exit_m2.md)

**Điều kiện chuyển phase:**

| Điều kiện (roadmap) | Step kiểm chứng |
|---|---|
| Tỷ lệ thành công không thấp hơn baseline mini-swe-agent khi dùng cùng model | [045](steps/STEP_045_phase2_exit_m2.md) |
| False completion rate = 0 trên eval v0 | [045](steps/STEP_045_phase2_exit_m2.md) |
| Không có thao tác ghi ra ngoài phạm vi trong bộ test bảo mật | [043](steps/STEP_043_security_test_suite.md) |
| Resume hoạt động | [039](steps/STEP_039_resume_recovery.md), [042](steps/STEP_042_mvp_e2e_integration.md) |

**Làm song song:** Ba nhánh chạy song song sau Step 016–019: provider (020–026), execution (028–029), security (030). Hội tụ ở Tool Registry (031), Context Manager (036) và Agent Core (037).

**Rủi ro liên quan:** [I-04](ISSUES.md#i-04), [I-05](ISSUES.md#i-05), [I-07](ISSUES.md#i-07), [I-09](ISSUES.md#i-09), [I-10](ISSUES.md#i-10), [I-17](ISSUES.md#i-17), [I-18](ISSUES.md#i-18)

| Step | Tên | Phân loại | Trạng thái |
|---|---|---|---|
| [014](steps/STEP_014_project_skeleton.md) | Khung project và công cụ phát triển (P2-01) | Core | COMPLETED |
| [015](steps/STEP_015_ci_and_checks.md) | CI trên Windows, script kiểm tra và kiểm tra tài liệu | Core | NOT_STARTED |
| [016](steps/STEP_016_contracts_as_code.md) | Contracts as code và quy tắc phân lớp package | Core | NOT_STARTED |
| [017](steps/STEP_017_secrets_redaction_logging.md) | Secrets, redaction và logging có cấu trúc | Core | NOT_STARTED |
| [018](steps/STEP_018_layered_config.md) | Cấu hình nhiều lớp (P2-03) | Core | NOT_STARTED |
| [019](steps/STEP_019_session_store.md) | Session store: event log, artifact store và replay (P2-02) | Core | NOT_STARTED |
| [020](steps/STEP_020_canonical_format_scripted_provider.md) | Định dạng canonical, ProviderAdapter và provider giả | Core | NOT_STARTED |
| [021](steps/STEP_021_provider_transport.md) | Provider transport: HTTP client, retry, lỗi chuẩn hoá, SSE, record/replay | Core | NOT_STARTED |
| [022](steps/STEP_022_adapter_openai_compatible.md) | Adapter openai_compatible (OpenAI, vLLM) (P2-04) | Core | NOT_STARTED |
| [023](steps/STEP_023_adapter_anthropic.md) | Adapter anthropic (P2-05) | Core | NOT_STARTED |
| [024](steps/STEP_024_adapter_gemini.md) | Adapter gemini (P2-05) | Important | NOT_STARTED |
| [025](steps/STEP_025_text_tool_calling.md) | Chế độ gọi tool `text` cho model gọi tool yếu | Important | NOT_STARTED |
| [026](steps/STEP_026_model_registry.md) | Model Registry v0 (P2-06) | Core | NOT_STARTED |
| [027](steps/STEP_027_budget_manager.md) | Budget manager và kế toán usage (P2-13) | Core | NOT_STARTED |
| [028](steps/STEP_028_process_runner_windows.md) | Process runner trên Windows (P2-09 phần 1) | Core | NOT_STARTED |
| [029](steps/STEP_029_workspace_path_checkpoint.md) | Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2) | Core | NOT_STARTED |
| [030](steps/STEP_030_permission_gate.md) | Permission Gate v0 (P2-11) | Core | NOT_STARTED |
| [031](steps/STEP_031_tool_registry.md) | Tool Registry v0 và tool kernel cơ bản | Core | NOT_STARTED |
| [032](steps/STEP_032_tools_operating_system.md) | Tool group operating_system (P2-10 phần) | Core | NOT_STARTED |
| [033](steps/STEP_033_tools_search_git_read.md) | Tool group search và git chỉ đọc (P2-10 phần) | Core | NOT_STARTED |
| [034](steps/STEP_034_tools_shell_run.md) | Tool shell.run (P2-10 phần) | Core | NOT_STARTED |
| [035](steps/STEP_035_evaluation_engine_v0.md) | Evaluation Engine v0: gate command và scope (P2-12) | Core | NOT_STARTED |
| [036](steps/STEP_036_context_manager_v0.md) | Context Manager v0 (P2-08) | Core | NOT_STARTED |
| [037](steps/STEP_037_agent_core_v0.md) | Agent Core v0 (P2-07) | Core | NOT_STARTED |
| [038](steps/STEP_038_agent_runtime_v0.md) | Agent Runtime v0: session, job và phê duyệt | Core | NOT_STARTED |
| [039](steps/STEP_039_resume_recovery.md) | Resume và phục hồi sau crash (P2-02 phần) | Core | NOT_STARTED |
| [040](steps/STEP_040_http_api_v0.md) | HTTP API v0 (P2-14) | Core | NOT_STARTED |
| [041](steps/STEP_041_default_agent_prompt.md) | AgentSpec mặc định và prompt vai trò v0 | Core | NOT_STARTED |
| [042](steps/STEP_042_mvp_e2e_integration.md) | Tích hợp end-to-end MVP và smoke với model thật | Core | NOT_STARTED |
| [043](steps/STEP_043_security_test_suite.md) | Bộ test bảo mật v0 | Core | NOT_STARTED |
| [044](steps/STEP_044_metrics_eval_runner.md) | Chỉ số từ event log và eval runner | Core | NOT_STARTED |
| [045](steps/STEP_045_phase2_exit_m2.md) | Kết thúc Phase 2: eval v0 so với baseline (P2-15, M2) | Core | NOT_STARTED |

## P3 — Tool System & Skills

**Mục tiêu:** Mở rộng được bằng plugin mà không phải sửa lõi: manifest, khám phá tool theo tầng, MCP, skill, hook.

**Hiện trạng:** Chưa bắt đầu. Step 046 (nghiên cứu) làm được bất cứ lúc nào.

**Milestone:** M3 — [Step 057 – Kết thúc Phase 3: test chọn tool và điều kiện chuyển phase (P3-05, M3)](steps/STEP_057_phase3_exit_m3.md)

**Điều kiện chuyển phase:**

| Điều kiện (roadmap) | Step kiểm chứng |
|---|---|
| Độ chính xác chọn tool đạt ngưỡng đặt sau baseline | [057](steps/STEP_057_phase3_exit_m3.md) |
| Tỷ lệ cache hit không giảm khi bật khám phá tool | [057](steps/STEP_057_phase3_exit_m3.md) |
| Đầu ra: ít nhất một tool group phát triển ngoài repo lõi được nạp mà không sửa lõi | [056](steps/STEP_056_external_plugin_sample_guide.md) |

**Làm song song:** Sau plugin loader (047): MCP (049–050, 056), skills (052), tool group mới (053–055), Hook Bus (051) song song.

**Rủi ro liên quan:** [I-08](ISSUES.md#i-08), [I-10](ISSUES.md#i-10)

| Step | Tên | Phân loại | Trạng thái |
|---|---|---|---|
| [046](steps/STEP_046_research_extension_trust.md) | Nghiên cứu T9: ranh giới mở rộng và tin cậy plugin; chốt OQ-15 | Core | NOT_STARTED |
| [047](steps/STEP_047_plugin_loader.md) | Plugin loader và validate manifest (P3-01) | Core | NOT_STARTED |
| [048](steps/STEP_048_tool_discovery.md) | Giao thức khám phá tool: meta-tool và tool_search (P3-02) | Core | NOT_STARTED |
| [049](steps/STEP_049_mcp_runtime.md) | Runtime MCP qua stdio (P3-03) | Core | NOT_STARTED |
| [050](steps/STEP_050_plugin_conformance.md) | Bộ conformance cho plugin (P3-04) | Core | NOT_STARTED |
| [051](steps/STEP_051_hook_bus.md) | Hook Bus (P3-07) | Important | NOT_STARTED |
| [052](steps/STEP_052_skills_system.md) | Skills loader và bộ skill đầu tiên (P3-06) | Important | NOT_STARTED |
| [053](steps/STEP_053_tools_build_test.md) | Tool group build_test (P3-08) | Important | NOT_STARTED |
| [054](steps/STEP_054_background_processes.md) | Quản lý process nền | Important | NOT_STARTED |
| [055](steps/STEP_055_tools_package.md) | Tool group package | Important | NOT_STARTED |
| [056](steps/STEP_056_external_plugin_sample_guide.md) | Tool group mẫu ngoài repo lõi (C# qua MCP) và hướng dẫn viết plugin (P3-09) | Core | NOT_STARTED |
| [057](steps/STEP_057_phase3_exit_m3.md) | Kết thúc Phase 3: test chọn tool và điều kiện chuyển phase (P3-05, M3) | Core | NOT_STARTED |

## P4 — Coding Workflow

**Mục tiêu:** Làm tốt các tác vụ nhiều file và kéo dài: kế hoạch có cấu trúc, workflow, nén context, hiểu repo lớn, hoàn tác.

**Hiện trạng:** Chưa bắt đầu.

**Milestone:** M4 — [Step 064 – Kết thúc Phase 4: task nhiều file và task dài (M4)](steps/STEP_064_phase4_exit_m4.md)

**Điều kiện chuyển phase:**

| Điều kiện (roadmap) | Step kiểm chứng |
|---|---|
| Cải thiện đo được trên nhóm task nhiều file và task dài | [064](steps/STEP_064_phase4_exit_m4.md) |
| Không mất mục tiêu sau khi nén context (kiểm bằng task dài trong eval) | [060](steps/STEP_060_context_compaction.md), [064](steps/STEP_064_phase4_exit_m4.md) |

**Làm song song:** 058 → 059 là một nhánh; 060, 061, 062, 063 độc lập với nhau.

**Rủi ro liên quan:** [I-11](ISSUES.md#i-11), [I-13](ISSUES.md#i-13)

| Step | Tên | Phân loại | Trạng thái |
|---|---|---|---|
| [058](steps/STEP_058_planning_artifacts.md) | Planning Engine v0: artifact kế hoạch và validate | Core | NOT_STARTED |
| [059](steps/STEP_059_workflow_engine_small_task.md) | Workflow engine và workflow small_task | Core | NOT_STARTED |
| [060](steps/STEP_060_context_compaction.md) | Nén context và handoff; chốt OQ-24 | Core | NOT_STARTED |
| [061](steps/STEP_061_edit_format_final.md) | Thử nghiệm và chốt định dạng edit (OQ-06) | Core | NOT_STARTED |
| [062](steps/STEP_062_code_intel.md) | Tool group code_intel (OQ-07) | Important | NOT_STARTED |
| [063](steps/STEP_063_undo_and_commit_policy.md) | Hoàn tác qua checkpoint và chính sách commit/push (OQ-22) | Important | NOT_STARTED |
| [064](steps/STEP_064_phase4_exit_m4.md) | Kết thúc Phase 4: task nhiều file và task dài (M4) | Core | NOT_STARTED |

## P5 — Testing & Self-Correction

**Mục tiêu:** Tự sửa lỗi hiệu quả và biết lúc dừng: baseline/regression gate, failure memory, phát hiện không tiến triển, escalate, review tư vấn.

**Hiện trạng:** Chưa bắt đầu.

**Milestone:** M5 — [Step 071 – Kết thúc Phase 5: tự sửa lỗi có kiểm soát (M5)](steps/STEP_071_phase5_exit_m5.md)

**Điều kiện chuyển phase:**

| Điều kiện (roadmap) | Step kiểm chứng |
|---|---|
| Regression rate giảm so với Phase 4 | [065](steps/STEP_065_baseline_regression_gates.md), [071](steps/STEP_071_phase5_exit_m5.md) |
| Tỷ lệ lặp lại cách sửa đã thất bại giảm so với Phase 4 | [066](steps/STEP_066_failure_memory_no_progress.md), [071](steps/STEP_071_phase5_exit_m5.md) |

**Làm song song:** 065, 066, 069, 070 độc lập; 067 sau 065; 068 sau 066.

**Rủi ro liên quan:** [I-13](ISSUES.md#i-13)

| Step | Tên | Phân loại | Trạng thái |
|---|---|---|---|
| [065](steps/STEP_065_baseline_regression_gates.md) | Baseline gate, regression gate và test flaky | Core | NOT_STARTED |
| [066](steps/STEP_066_failure_memory_no_progress.md) | Chữ ký lỗi, failure memory và phát hiện không tiến triển | Core | NOT_STARTED |
| [067](steps/STEP_067_test_selection.md) | Gate tests_selected: chọn test liên quan | Important | NOT_STARTED |
| [068](steps/STEP_068_escalation_flow.md) | Luồng escalate và phản hồi của người | Core | NOT_STARTED |
| [069](steps/STEP_069_review_gate.md) | Gate review tư vấn (needs_attention) | Important | NOT_STARTED |
| [070](steps/STEP_070_skill_library_v1.md) | Thư viện skill v1 theo lỗi eval | Important | NOT_STARTED |
| [071](steps/STEP_071_phase5_exit_m5.md) | Kết thúc Phase 5: tự sửa lỗi có kiểm soát (M5) | Core | NOT_STARTED |

## P6 — Multi-Agent & Advanced Capabilities

**Mục tiêu:** Đa tác nhân phân cấp PM → team → worker (ADR-009) chỉ khi có lợi; tool group nâng cao.

**Hiện trạng:** Chưa bắt đầu.

**Milestone:** M6 — [Step 083 – Kết thúc Phase 6: so sánh các cấp điều phối (M6)](steps/STEP_083_phase6_exit_m6.md)

**Điều kiện chuyển phase:**

| Điều kiện (roadmap) | Step kiểm chứng |
|---|---|
| Trên nhóm task song song hoá được, cấp 1 hoặc 2 thắng cấp 0 về tỷ lệ thành công hoặc thời gian, với chi phí chấp nhận được | [083](steps/STEP_083_phase6_exit_m6.md) |
| Không có conflict nào không được xử lý | [075](steps/STEP_075_merge_integration_gate.md), [083](steps/STEP_083_phase6_exit_m6.md) |

**Làm song song:** 6a (072–075) là chuỗi; 6b (076–079) bắt đầu sau 072. Tool group nâng cao 080–082 độc lập và không thuộc điều kiện chuyển phase.

**Rủi ro liên quan:** [I-11](ISSUES.md#i-11)

| Step | Tên | Phân loại | Trạng thái |
|---|---|---|---|
| [072](steps/STEP_072_delegate_subjobs.md) | delegate, await_jobs và job con (P6a) | Advanced | NOT_STARTED |
| [073](steps/STEP_073_worktree_lifecycle.md) | Worktree cho job ghi (P6a) | Advanced | NOT_STARTED |
| [074](steps/STEP_074_parallel_scheduler.md) | Scheduler song song theo DAG và tập file sở hữu (P6a) | Advanced | NOT_STARTED |
| [075](steps/STEP_075_merge_integration_gate.md) | Merge kết quả worker và integration gate; chốt OQ-21 (P6a) | Advanced | NOT_STARTED |
| [076](steps/STEP_076_team_registry_plugins.md) | Team Registry và team plugin (P6b) | Advanced | NOT_STARTED |
| [077](steps/STEP_077_pm_agent_orchestration.md) | PM agent và quyết định cấp điều phối (P6b) | Advanced | NOT_STARTED |
| [078](steps/STEP_078_workflow_large_project.md) | Workflow large_project và workflow plugin (P6b) | Advanced | NOT_STARTED |
| [079](steps/STEP_079_model_routing.md) | Chọn model theo vai trò từ registry; chốt OQ-16 (P6b) | Advanced | NOT_STARTED |
| [080](steps/STEP_080_tools_web_fetch.md) | Tool group web (fetch) | Advanced | NOT_STARTED |
| [081](steps/STEP_081_tools_database_mcp.md) | Tool group database qua MCP | Advanced | NOT_STARTED |
| [082](steps/STEP_082_tools_browser.md) | Tool group browser cho kiểm thử UI | Advanced | NOT_STARTED |
| [083](steps/STEP_083_phase6_exit_m6.md) | Kết thúc Phase 6: so sánh các cấp điều phối (M6) | Advanced | NOT_STARTED |

## P7 — Benchmark & Optimization

**Mục tiêu:** Benchmark, tối ưu chi phí và cache, hiệu chỉnh Model Registry, quyết định ngôn ngữ lõi, tài liệu và phát hành v1.0.

**Hiện trạng:** Chưa bắt đầu. Step 085 (Terminal-Bench) đang BLOCKED.

**Milestone:** M7 — [Step 091 – Báo cáo M7 và phát hành v1.0](steps/STEP_091_release_v1_m7.md)

**Điều kiện chuyển phase:**

| Điều kiện (roadmap) | Step kiểm chứng |
|---|---|
| Báo cáo benchmark và tối ưu (M7) | [091](steps/STEP_091_release_v1_m7.md) |
| Quyết định OQ-20 | [089](steps/STEP_089_core_language_decision.md) |
| Phát hành v1.0 | [091](steps/STEP_091_release_v1_m7.md) |

**Làm song song:** 084 trước; 086, 087, 088, 090 song song; 089 sau 086; 091 cuối cùng.

**Rủi ro liên quan:** [I-01](ISSUES.md#i-01)

| Step | Tên | Phân loại | Trạng thái |
|---|---|---|---|
| [084](steps/STEP_084_eval_v1.md) | Eval nội bộ v1 | Important | NOT_STARTED |
| [085](steps/STEP_085_terminal_bench.md) | Chạy Terminal-Bench 2.0 qua Harbor (tham khảo) | Advanced | BLOCKED |
| [086](steps/STEP_086_cost_cache_registry_calibration.md) | Tối ưu cache, chi phí và hiệu chỉnh Model Registry | Important | NOT_STARTED |
| [087](steps/STEP_087_sandbox_windows.md) | Nâng cấp cô lập (sandbox) trên Windows | Advanced | NOT_STARTED |
| [088](steps/STEP_088_long_term_memory.md) | Memory dài hạn do agent ghi (OQ-10) | Advanced | NOT_STARTED |
| [089](steps/STEP_089_core_language_decision.md) | Quyết định ngôn ngữ dài hạn của lõi (OQ-20) | Important | NOT_STARTED |
| [090](steps/STEP_090_documentation.md) | Tài liệu người dùng, vận hành và phát triển plugin | Important | NOT_STARTED |
| [091](steps/STEP_091_release_v1_m7.md) | Báo cáo M7 và phát hành v1.0 | Important | NOT_STARTED |

## Ngoài 7 phase

CLI và hỗ trợ đa nền tảng có trong khung dài hạn nhưng chưa xếp phase (ADR-022). Chỉ giữ thư mục dự trù `python/interfaces/cli/` và `python/platforms/posix/`. Muốn đưa vào phase nào cần ADR mới, sau đó thêm Step theo quy tắc ở [README.md](README.md) §6.
