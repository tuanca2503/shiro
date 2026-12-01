# Tiến độ phát triển

> Cập nhật 2026-11-30. Nguồn sự thật là mục **9. Status** trong từng file Step; bảng này phải khớp với các file đó (Step 015 sẽ kiểm tự động).

## 1. Tổng quan

| Trạng thái | Số Step |
|---|---|
| NOT_STARTED | 91 |
| IN_PROGRESS | 0 |
| BLOCKED | 1 |
| COMPLETED | 3 |
| **Tổng** | **95** |

| Giai đoạn | Số Step | COMPLETED | IN_PROGRESS | BLOCKED | Step kết thúc giai đoạn |
|---|---|---|---|---|---|
| A — Lõi tối thiểu | 30 | 3 | 0 | 0 | [042](steps/STEP_042_mvp_e2e_integration.md) |
| B — Plugin hoá và nhóm công việc | 12 | 0 | 0 | 0 | [094](steps/STEP_094_stage_b_exit.md) |
| C — Độ tin cậy: quyền và resume | 4 | 0 | 0 | 0 | [043](steps/STEP_043_security_test_suite.md) |
| D — Evals | 11 | 0 | 0 | 0 | [045](steps/STEP_045_phase2_exit_m2.md) |
| E — Nâng cao | 38 | 0 | 0 | 1 | [091](steps/STEP_091_release_v1_m7.md) |

## 2. Đang thực hiện


## 3. Sẵn sàng bắt đầu

Step chưa bắt đầu có mọi phụ thuộc đã COMPLETED:

| Step | Cổng giai đoạn | Ghi chú |
|---|---|---|
| [Step 003 – Thiết kế HTTP API v0 và chọn stack HTTP](steps/STEP_003_http_api_design.md) | — | Bắt đầu được ngay |
| [Step 004 – Nghiên cứu T1: vòng lặp agent và state; chốt OQ-08](steps/STEP_004_research_agent_loop_state.md) | — | Bắt đầu được ngay |
| [Step 015 – CI trên Windows, script kiểm tra và kiểm tra tài liệu](steps/STEP_015_ci_and_checks.md) | — | Bắt đầu được ngay |
| [Step 046 – Nghiên cứu T9: ranh giới mở rộng và tin cậy plugin; chốt OQ-15](steps/STEP_046_research_extension_trust.md) | — | Bắt đầu được ngay |
| [Step 007 – Nghiên cứu T6: bảo mật và sandbox trên Windows](steps/STEP_007_research_security_windows.md) | — | Bắt đầu được ngay |
| [Step 005 – Nghiên cứu T3: giao diện tool và định dạng edit](steps/STEP_005_research_tool_interface_edit.md) | — | Bắt đầu được ngay |
| [Step 008 – Nghiên cứu T7: khả năng gọi tool của các model dự kiến](steps/STEP_008_research_provider_tool_calling.md) | — | Bắt đầu được ngay |
| [Step 009 – Nghiên cứu T2: phương pháp đánh giá và cách chạy eval trên Windows](steps/STEP_009_research_evaluation_method.md) | — | Bắt đầu được ngay |
| [Step 006 – Nghiên cứu T4: context và repo lớn](steps/STEP_006_research_context_large_repo.md) | — | Bắt đầu được ngay |

## 4. Bị chặn

- [Step 085 – Chạy Terminal-Bench 2.0 qua Harbor (tham khảo)](steps/STEP_085_terminal_bench.md) — Bị chặn bởi phạm vi ADR-022 (chỉ Windows) — Terminal-Bench/Harbor chạy task trong môi trường Linux. Điều kiện gỡ: ADR mở phạm vi hoặc kết luận khác từ Step 009.

## 5. Bảng trạng thái

| Step | Tên | Giai đoạn | Phân loại | Trạng thái | Cập nhật | Bằng chứng / ghi chú |
|---|---|---|---|---|---|---|
| [001](steps/STEP_001_docs_reconciliation.md) | Rà soát nhất quán bộ tài liệu planning (P1-01) | A | Core | COMPLETED | 2026-11-28 | Rà soát và sửa 24 file docs: commit f9d5576; cập nhật theo ADR-023 đến ADR-029: commit ce3a41c (2026-11-28). Mâu thuẫn và câu hỏi còn lại ghi ở docs/dev/ISSUES.md và open-questions.md. |
| [002](steps/STEP_002_owner_decisions.md) | Chủ dự án chốt các quyết định trước Phase 2 (P1-02) | A | Core | COMPLETED | 2026-11-28 | 2026-11-28: mọi OQ trong phạm vi đã đóng — OQ-01 (ADR-023), OQ-02 (ADR-005), OQ-03 (ADR-010), OQ-04 (ADR-026), OQ-05 (ADR-027), OQ-11 (ADR-028), OQ-18 (ADR-029); thêm OQ-25 (ADR-024) và ADR-025. Bằng chứng: bảng ADR trong design/decisions.md và các dòng "Đã chốt" trong open-questions.md (commit ce3a41c). |
| [003](steps/STEP_003_http_api_design.md) | Thiết kế HTTP API v0 và chọn stack HTTP | A | Core | NOT_STARTED | 2026-11-28 | — |
| [004](steps/STEP_004_research_agent_loop_state.md) | Nghiên cứu T1: vòng lặp agent và state; chốt OQ-08 | A | Core | NOT_STARTED | 2026-11-28 | — |
| [014](steps/STEP_014_project_skeleton.md) | Khung project và công cụ phát triển (P2-01) | A | Core | COMPLETED | 2026-11-28 | Commit ba6fac9 (2026-11-28). Kiểm lại 2026-11-28: `python -m pytest` → 18 passed; `ruff check .` → All checks passed; `ruff format --check .` → sạch; `pip install --require-hashes -r requirements-dev.txt` thành công. |
| [015](steps/STEP_015_ci_and_checks.md) | CI trên Windows, script kiểm tra và kiểm tra tài liệu | A | Core | NOT_STARTED | 2026-11-28 | — |
| [016](steps/STEP_016_contracts_as_code.md) | Contracts as code và quy tắc phân lớp package | A | Core | NOT_STARTED | 2026-11-28 | — |
| [020](steps/STEP_020_canonical_format_scripted_provider.md) | Định dạng canonical, ProviderAdapter và provider giả | A | Core | NOT_STARTED | 2026-11-28 | — |
| [017](steps/STEP_017_secrets_redaction_logging.md) | Secrets, redaction và logging có cấu trúc | A | Core | NOT_STARTED | 2026-11-28 | — |
| [021](steps/STEP_021_provider_transport.md) | Provider transport: HTTP client, retry, lỗi chuẩn hoá, SSE, record/replay | A | Core | NOT_STARTED | 2026-11-28 | — |
| [018](steps/STEP_018_layered_config.md) | Cấu hình nhiều lớp (P2-03) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [095](steps/STEP_095_plugin_loader_v0.md) | Plugin loader v0: nạp plugin đi kèm từ manifest | A | Core | NOT_STARTED | 2026-11-28 | — |
| [022](steps/STEP_022_adapter_openai_compatible.md) | Adapter openai_compatible (OpenAI, vLLM) (P2-04) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [023](steps/STEP_023_adapter_anthropic.md) | Adapter anthropic (P2-05) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [026](steps/STEP_026_model_registry.md) | Model Registry v0 (P2-06) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [019](steps/STEP_019_session_store.md) | Session store: event log, artifact store và replay (P2-02) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [027](steps/STEP_027_budget_manager.md) | Budget manager và kế toán usage (P2-13) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [028](steps/STEP_028_process_runner_windows.md) | Process runner trên Windows (P2-09 phần 1) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [029](steps/STEP_029_workspace_path_checkpoint.md) | Workspace, chính sách đường dẫn và checkpoint (P2-09 phần 2) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [092](steps/STEP_092_guard_minimal.md) | Guard tối thiểu cho giai đoạn A | A | Core | NOT_STARTED | 2026-11-28 | — |
| [031](steps/STEP_031_tool_registry.md) | Tool Registry v0 và tool điều khiển cơ bản | A | Core | NOT_STARTED | 2026-11-28 | — |
| [032](steps/STEP_032_tools_operating_system.md) | Tool group operating_system (P2-10 phần) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [033](steps/STEP_033_tools_search_git_read.md) | Tool group search và git chỉ đọc (P2-10 phần) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [034](steps/STEP_034_tools_shell_run.md) | Tool shell.run (P2-10 phần) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [036](steps/STEP_036_context_manager_v0.md) | Context Manager v0 (P2-08) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [037](steps/STEP_037_agent_core_v0.md) | Agent Core v0 (P2-07) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [038](steps/STEP_038_agent_runtime_v0.md) | Agent Runtime v0: session, job và phê duyệt | A | Core | NOT_STARTED | 2026-11-28 | — |
| [040](steps/STEP_040_http_api_v0.md) | HTTP API v0 (P2-14) | A | Core | NOT_STARTED | 2026-11-28 | — |
| [041](steps/STEP_041_default_agent_prompt.md) | AgentSpec mặc định và prompt vai trò v0 | A | Core | NOT_STARTED | 2026-11-28 | — |
| [042](steps/STEP_042_mvp_e2e_integration.md) | Kết thúc giai đoạn A: demo end-to-end và smoke eval | A | Core | NOT_STARTED | 2026-11-28 | — |
| [024](steps/STEP_024_adapter_gemini.md) | Adapter gemini (P2-05) | B | Important | NOT_STARTED | 2026-11-28 | — |
| [046](steps/STEP_046_research_extension_trust.md) | Nghiên cứu T9: ranh giới mở rộng và tin cậy plugin; chốt OQ-15 | B | Core | NOT_STARTED | 2026-11-28 | — |
| [047](steps/STEP_047_plugin_loader.md) | Plugin loader và validate manifest (P3-01) | B | Core | NOT_STARTED | 2026-11-28 | — |
| [048](steps/STEP_048_tool_discovery.md) | Giao thức khám phá tool: meta-tool và tool_search (P3-02) | B | Core | NOT_STARTED | 2026-11-28 | — |
| [050](steps/STEP_050_plugin_conformance.md) | Bộ conformance cho plugin (P3-04) | B | Core | NOT_STARTED | 2026-11-28 | — |
| [051](steps/STEP_051_hook_bus.md) | Hook Bus (P3-07) | B | Important | NOT_STARTED | 2026-11-28 | — |
| [052](steps/STEP_052_skills_system.md) | Skills loader và bộ skill đầu tiên (P3-06) | B | Important | NOT_STARTED | 2026-11-28 | — |
| [053](steps/STEP_053_tools_build_test.md) | Tool group build_test (P3-08) | B | Important | NOT_STARTED | 2026-11-28 | — |
| [054](steps/STEP_054_background_processes.md) | Quản lý process nền | B | Important | NOT_STARTED | 2026-11-28 | — |
| [093](steps/STEP_093_delegate_single_level.md) | Delegate một cấp, chạy tuần tự | B | Core | NOT_STARTED | 2026-11-28 | — |
| [076](steps/STEP_076_team_registry_plugins.md) | Team Registry và team plugin (P6b) | B | Advanced | NOT_STARTED | 2026-11-28 | — |
| [094](steps/STEP_094_stage_b_exit.md) | Kết thúc giai đoạn B: demo plugin và nhóm công việc | B | Core | NOT_STARTED | 2026-11-28 | — |
| [007](steps/STEP_007_research_security_windows.md) | Nghiên cứu T6: bảo mật và sandbox trên Windows | C | Core | NOT_STARTED | 2026-11-28 | — |
| [030](steps/STEP_030_permission_gate.md) | Permission Gate v0 (P2-11) | C | Core | NOT_STARTED | 2026-11-28 | — |
| [039](steps/STEP_039_resume_recovery.md) | Resume và phục hồi sau crash (P2-02 phần) | C | Core | NOT_STARTED | 2026-11-28 | — |
| [043](steps/STEP_043_security_test_suite.md) | Kết thúc giai đoạn C: bộ test bảo mật | C | Core | NOT_STARTED | 2026-11-28 | — |
| [005](steps/STEP_005_research_tool_interface_edit.md) | Nghiên cứu T3: giao diện tool và định dạng edit | D | Core | NOT_STARTED | 2026-11-28 | — |
| [008](steps/STEP_008_research_provider_tool_calling.md) | Nghiên cứu T7: khả năng gọi tool của các model dự kiến | D | Core | NOT_STARTED | 2026-11-28 | — |
| [009](steps/STEP_009_research_evaluation_method.md) | Nghiên cứu T2: phương pháp đánh giá và cách chạy eval trên Windows | D | Core | NOT_STARTED | 2026-11-28 | — |
| [010](steps/STEP_010_contracts_v1_config_format.md) | Contracts v1 và schema cấu hình (P1-10) | D | Core | NOT_STARTED | 2026-11-28 | — |
| [011](steps/STEP_011_eval_v0_dataset.md) | Xây eval v0: bộ task nội bộ (P1-08) | D | Core | NOT_STARTED | 2026-11-28 | — |
| [012](steps/STEP_012_baseline_and_thresholds.md) | Baseline mini-swe-agent, ngưỡng chuyển phase và giá trị mặc định (P1-09, P1-11) | D | Core | NOT_STARTED | 2026-11-28 | — |
| [013](steps/STEP_013_phase1_exit_review.md) | Rà soát điều kiện M1 và nâng tài liệu lên v1 | D | Core | NOT_STARTED | 2026-11-28 | — |
| [025](steps/STEP_025_text_tool_calling.md) | Chế độ gọi tool `text` cho model gọi tool yếu | D | Important | NOT_STARTED | 2026-11-28 | — |
| [035](steps/STEP_035_evaluation_engine_v0.md) | Evaluation Engine v0: gate command và scope (P2-12) | D | Core | NOT_STARTED | 2026-11-28 | — |
| [044](steps/STEP_044_metrics_eval_runner.md) | Chỉ số từ event log và eval runner | D | Core | NOT_STARTED | 2026-11-28 | — |
| [045](steps/STEP_045_phase2_exit_m2.md) | Kết thúc giai đoạn D: eval v0 so với baseline (P2-15, M2) | D | Core | NOT_STARTED | 2026-11-28 | — |
| [006](steps/STEP_006_research_context_large_repo.md) | Nghiên cứu T4: context và repo lớn | E | Core | NOT_STARTED | 2026-11-28 | — |
| [049](steps/STEP_049_mcp_runtime.md) | Runtime MCP qua stdio (P3-03) | E | Core | NOT_STARTED | 2026-11-28 | — |
| [055](steps/STEP_055_tools_package.md) | Tool group package | E | Important | NOT_STARTED | 2026-11-28 | — |
| [056](steps/STEP_056_external_plugin_sample_guide.md) | Tool group mẫu ngoài repo lõi (C# qua MCP) và hướng dẫn viết plugin (P3-09) | E | Core | NOT_STARTED | 2026-11-28 | — |
| [057](steps/STEP_057_phase3_exit_m3.md) | Kết thúc khối P3: test chọn tool và điều kiện của khối (P3-05, M3) | E | Core | NOT_STARTED | 2026-11-28 | — |
| [058](steps/STEP_058_planning_artifacts.md) | Planning Engine v0: artifact kế hoạch và validate | E | Core | NOT_STARTED | 2026-11-28 | — |
| [059](steps/STEP_059_workflow_engine_small_task.md) | Workflow engine và workflow small_task | E | Core | NOT_STARTED | 2026-11-28 | — |
| [060](steps/STEP_060_context_compaction.md) | Nén context và handoff; chốt OQ-24 | E | Core | NOT_STARTED | 2026-11-28 | — |
| [061](steps/STEP_061_edit_format_final.md) | Thử nghiệm và chốt định dạng edit (OQ-06) | E | Core | NOT_STARTED | 2026-11-28 | — |
| [062](steps/STEP_062_code_intel.md) | Tool group code_intel (OQ-07) | E | Important | NOT_STARTED | 2026-11-28 | — |
| [063](steps/STEP_063_undo_and_commit_policy.md) | Hoàn tác qua checkpoint và chính sách commit/push (OQ-22) | E | Important | NOT_STARTED | 2026-11-28 | — |
| [064](steps/STEP_064_phase4_exit_m4.md) | Kết thúc khối P4: task nhiều file và task dài (M4) | E | Core | NOT_STARTED | 2026-11-28 | — |
| [065](steps/STEP_065_baseline_regression_gates.md) | Baseline gate, regression gate và test flaky | E | Core | NOT_STARTED | 2026-11-28 | — |
| [066](steps/STEP_066_failure_memory_no_progress.md) | Chữ ký lỗi, failure memory và phát hiện không tiến triển | E | Core | NOT_STARTED | 2026-11-28 | — |
| [067](steps/STEP_067_test_selection.md) | Gate tests_selected: chọn test liên quan | E | Important | NOT_STARTED | 2026-11-28 | — |
| [068](steps/STEP_068_escalation_flow.md) | Luồng escalate và phản hồi của người | E | Core | NOT_STARTED | 2026-11-28 | — |
| [069](steps/STEP_069_review_gate.md) | Gate review tư vấn (needs_attention) | E | Important | NOT_STARTED | 2026-11-28 | — |
| [070](steps/STEP_070_skill_library_v1.md) | Thư viện skill v1 theo lỗi eval | E | Important | NOT_STARTED | 2026-11-28 | — |
| [071](steps/STEP_071_phase5_exit_m5.md) | Kết thúc khối P5: tự sửa lỗi có kiểm soát (M5) | E | Core | NOT_STARTED | 2026-11-28 | — |
| [072](steps/STEP_072_delegate_subjobs.md) | delegate, await_jobs và job con (P6a) | E | Advanced | NOT_STARTED | 2026-11-28 | — |
| [073](steps/STEP_073_worktree_lifecycle.md) | Worktree cho job ghi (P6a) | E | Advanced | NOT_STARTED | 2026-11-28 | — |
| [074](steps/STEP_074_parallel_scheduler.md) | Scheduler song song theo DAG và tập file sở hữu (P6a) | E | Advanced | NOT_STARTED | 2026-11-28 | — |
| [075](steps/STEP_075_merge_integration_gate.md) | Merge kết quả worker và integration gate; chốt OQ-21 (P6a) | E | Advanced | NOT_STARTED | 2026-11-28 | — |
| [077](steps/STEP_077_pm_agent_orchestration.md) | PM agent và quyết định cấp điều phối (P6b) | E | Advanced | NOT_STARTED | 2026-11-28 | — |
| [078](steps/STEP_078_workflow_large_project.md) | Workflow large_project và workflow plugin (P6b) | E | Advanced | NOT_STARTED | 2026-11-28 | — |
| [079](steps/STEP_079_model_routing.md) | Chọn model theo vai trò từ registry; chốt OQ-16 (P6b) | E | Advanced | NOT_STARTED | 2026-11-28 | — |
| [080](steps/STEP_080_tools_web_fetch.md) | Tool group web (fetch) | E | Advanced | NOT_STARTED | 2026-11-28 | — |
| [081](steps/STEP_081_tools_database_mcp.md) | Tool group database qua MCP | E | Advanced | NOT_STARTED | 2026-11-28 | — |
| [082](steps/STEP_082_tools_browser.md) | Tool group browser cho kiểm thử UI | E | Advanced | NOT_STARTED | 2026-11-28 | — |
| [083](steps/STEP_083_phase6_exit_m6.md) | Kết thúc khối P6: so sánh các cấp điều phối (M6) | E | Advanced | NOT_STARTED | 2026-11-28 | — |
| [084](steps/STEP_084_eval_v1.md) | Eval nội bộ v1 | E | Important | NOT_STARTED | 2026-11-28 | — |
| [085](steps/STEP_085_terminal_bench.md) | Chạy Terminal-Bench 2.0 qua Harbor (tham khảo) | E | Advanced | BLOCKED | 2026-11-28 | Bị chặn bởi phạm vi ADR-022 (chỉ Windows) — Terminal-Bench/Harbor chạy task trong môi trường Linux. Điều kiện gỡ: ADR mở phạm vi hoặc kết luận khác từ Step 009. |
| [086](steps/STEP_086_cost_cache_registry_calibration.md) | Tối ưu cache, chi phí và hiệu chỉnh Model Registry | E | Important | NOT_STARTED | 2026-11-28 | — |
| [087](steps/STEP_087_sandbox_windows.md) | Nâng cấp cô lập (sandbox) trên Windows | E | Advanced | NOT_STARTED | 2026-11-28 | — |
| [088](steps/STEP_088_long_term_memory.md) | Memory dài hạn do agent ghi (OQ-10) | E | Advanced | NOT_STARTED | 2026-11-28 | — |
| [089](steps/STEP_089_core_language_decision.md) | Quyết định ngôn ngữ dài hạn của lõi (OQ-20) | E | Important | NOT_STARTED | 2026-11-28 | — |
| [090](steps/STEP_090_documentation.md) | Tài liệu người dùng, vận hành và phát triển plugin | E | Important | NOT_STARTED | 2026-11-28 | — |
| [091](steps/STEP_091_release_v1_m7.md) | Báo cáo M7 và phát hành v1.0 | E | Important | NOT_STARTED | 2026-11-28 | — |

## 6. Nhật ký thay đổi trạng thái

| Ngày | Step | Thay đổi | Bằng chứng |
|---|---|---|---|
| 2026-11-28 | Tất cả | Tạo kế hoạch, trạng thái ban đầu | — |
| 2026-11-28 | [001](steps/STEP_001_docs_reconciliation.md) | → COMPLETED | Rà soát và sửa 24 file docs: commit f9d5576; cập nhật theo ADR-023 đến ADR-029: commit ce3a41c (2026-11-28). Mâu thuẫn và câu hỏi còn lại ghi ở docs/dev/ISSUES.md và open-questions.md. |
| 2026-11-28 | [002](steps/STEP_002_owner_decisions.md) | → COMPLETED | 2026-11-28: mọi OQ trong phạm vi đã đóng — OQ-01 (ADR-023), OQ-02 (ADR-005), OQ-03 (ADR-010), OQ-04 (ADR-026), OQ-05 (ADR-027), OQ-11 (ADR-028), OQ-18 (ADR-029); thêm OQ-25 (ADR-024) và ADR-025. Bằng chứng: bảng ADR trong design/decisions.md và các dòng "Đã chốt" trong open-questions.md (commit ce3a41c). |
| 2026-11-28 | [014](steps/STEP_014_project_skeleton.md) | → COMPLETED | Commit ba6fac9 (2026-11-28). Kiểm lại 2026-11-28: `python -m pytest` → 18 passed; `ruff check .` → All checks passed; `ruff format --check .` → sạch; `pip install --require-hashes -r requirements-dev.txt` thành công. |
| 2026-11-28 | [085](steps/STEP_085_terminal_bench.md) | → BLOCKED | Bị chặn bởi phạm vi ADR-022 (chỉ Windows) — Terminal-Bench/Harbor chạy task trong môi trường Linux. Điều kiện gỡ: ADR mở phạm vi hoặc kết luận khác từ Step 009. |

## 7. Cách cập nhật

1. Sửa mục **9. Status** trong file Step (trạng thái, bằng chứng, thêm dòng nhật ký).
2. Sửa dòng tương ứng ở §5 và thêm một dòng ở §6 của file này; cập nhật số liệu §1–§4.
3. COMPLETED bắt buộc có bằng chứng kiểm chứng được: commit, lệnh đã chạy và kết quả, đường dẫn báo cáo. BLOCKED bắt buộc có lý do và điều kiện gỡ.
