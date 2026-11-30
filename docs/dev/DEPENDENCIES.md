# Quan hệ phụ thuộc giữa các Step

> Cập nhật 2026-11-30. Sinh từ cùng một nguồn dữ liệu với [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md); khi sửa phụ thuộc phải sửa cả file Step.

## 1. Ba loại phụ thuộc

| Loại | Ý nghĩa | Ghi ở đâu |
|---|---|---|
| Phụ thuộc kỹ thuật | Step dùng trực tiếp module, contract, dữ liệu hoặc quyết định do Step kia tạo ra | Mục 5 của file Step; sơ đồ §4 |
| Cổng giai đoạn | Step của giai đoạn sau chỉ bắt đầu khi Step kết thúc giai đoạn trước đạt; trong E, Step của mỗi khối chờ mốc của khối trước. Step giai đoạn A và Step nghiên cứu không cần cổng | Dòng "Cổng giai đoạn" ở đầu file Step |
| Quyết định (OQ/ADR) | Câu hỏi mở phải được chốt trước khi làm | §5 bên dưới; mục 5 của file Step |

Bất biến (ADR-036): mọi phụ thuộc của một Step nằm ở giai đoạn trước hoặc đứng trước trong cùng giai đoạn, nên đồ thị không có chu trình. Thứ tự triển khai: [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) §4; số Step không phải thứ tự.

Phụ thuộc một phần: Step 002 gom nhiều quyết định và chỉ xong khi mọi OQ của nó đóng. Step nào phụ thuộc Step 002 (hoặc Step 013) chỉ vì một số OQ thì có thể bắt đầu khi chính các OQ đó đã đóng (bảng §5), không cần chờ cả Step 002; ghi điều này vào nhật ký của Step.

## 2. Luồng giai đoạn

```mermaid
flowchart LR
  A["A Lõi tối thiểu<br/>29 Step<br/>kết thúc: Step 042"]
  B["B Plugin hoá và nhóm công việc<br/>13 Step<br/>kết thúc: Step 094"]
  A --> B
  C["C Độ tin cậy: quyền và resume<br/>4 Step<br/>kết thúc: Step 043"]
  B --> C
  D["D Evals<br/>11 Step<br/>kết thúc: Step 045"]
  C --> D
  E["E Nâng cao<br/>38 Step<br/>kết thúc: Step 091"]
  D --> E
```

Theo ADR-036, một số phụ thuộc đã bị cắt để Step giai đoạn trước không chờ Step giai đoạn sau; lý do ghi ở mục 5 của từng Step. Step nghiên cứu (004–009, 046) không cần cổng và làm trước Step cần kết quả của nó.

## 3. Đường găng

Chuỗi dài nhất (tính cả cổng giai đoạn) gồm 44 Step. Trễ ở bất kỳ Step nào trên chuỗi này làm trễ cả dự án:

[014](steps/STEP_014_project_skeleton.md) → [015](steps/STEP_015_ci_and_checks.md) → [016](steps/STEP_016_contracts_as_code.md) → [017](steps/STEP_017_secrets_redaction_logging.md) → [019](steps/STEP_019_session_store.md) → [028](steps/STEP_028_process_runner_windows.md) → [029](steps/STEP_029_workspace_path_checkpoint.md) → [092](steps/STEP_092_guard_minimal.md) → [031](steps/STEP_031_tool_registry.md) → [036](steps/STEP_036_context_manager_v0.md) → [037](steps/STEP_037_agent_core_v0.md) → [038](steps/STEP_038_agent_runtime_v0.md) → [040](steps/STEP_040_http_api_v0.md) → [042](steps/STEP_042_mvp_e2e_integration.md) → [047](steps/STEP_047_plugin_loader.md) → [093](steps/STEP_093_delegate_single_level.md) → [076](steps/STEP_076_team_registry_plugins.md) → [094](steps/STEP_094_stage_b_exit.md) → [039](steps/STEP_039_resume_recovery.md) → [043](steps/STEP_043_security_test_suite.md) → [011](steps/STEP_011_eval_v0_dataset.md) → [012](steps/STEP_012_baseline_and_thresholds.md) → [013](steps/STEP_013_phase1_exit_review.md) → [045](steps/STEP_045_phase2_exit_m2.md) → [049](steps/STEP_049_mcp_runtime.md) → [056](steps/STEP_056_external_plugin_sample_guide.md) → [057](steps/STEP_057_phase3_exit_m3.md) → [058](steps/STEP_058_planning_artifacts.md) → [059](steps/STEP_059_workflow_engine_small_task.md) → [064](steps/STEP_064_phase4_exit_m4.md) → [065](steps/STEP_065_baseline_regression_gates.md) → [066](steps/STEP_066_failure_memory_no_progress.md) → [068](steps/STEP_068_escalation_flow.md) → [071](steps/STEP_071_phase5_exit_m5.md) → [072](steps/STEP_072_delegate_subjobs.md) → [073](steps/STEP_073_worktree_lifecycle.md) → [074](steps/STEP_074_parallel_scheduler.md) → [075](steps/STEP_075_merge_integration_gate.md) → [078](steps/STEP_078_workflow_large_project.md) → [083](steps/STEP_083_phase6_exit_m6.md) → [084](steps/STEP_084_eval_v1.md) → [086](steps/STEP_086_cost_cache_registry_calibration.md) → [089](steps/STEP_089_core_language_decision.md) → [091](steps/STEP_091_release_v1_m7.md)

## 4. Sơ đồ theo giai đoạn

Sơ đồ đã rút gọn bắc cầu (bỏ cạnh A→C khi đã có A→B→C); danh sách đầy đủ ở §7. Nút viền đứt là Step thuộc giai đoạn khác. Màu: xanh = COMPLETED, vàng = IN_PROGRESS, đỏ = BLOCKED, xám = NOT_STARTED.

### A — Lõi tối thiểu

```mermaid
flowchart TB
  S001["001 · Rà soát tài liệu"]:::done
  S002["002 · Quyết định của chủ dự án"]:::done
  S003["003 · Thiết kế HTTP API"]:::todo
  S004["004 · T1 + OQ-08 event store"]:::todo
  S014["014 · Khung project"]:::done
  S015["015 · CI + check_docs"]:::todo
  S016["016 · Contracts as code"]:::todo
  S017["017 · Secrets + redaction + logging"]:::todo
  S018["018 · Config nhiều lớp"]:::todo
  S019["019 · Session store"]:::todo
  S020["020 · Canonical + scripted provider"]:::todo
  S021["021 · Provider transport"]:::todo
  S026["026 · Model Registry v0"]:::todo
  S027["027 · Budget manager"]:::todo
  S028["028 · Process runner Windows"]:::todo
  S029["029 · Workspace + checkpoint"]:::todo
  S092["092 · Guard tối thiểu"]:::todo
  S095["095 · Loader v0"]:::todo
  S022["022 · Adapter openai_compatible"]:::todo
  S031["031 · Tool Registry"]:::todo
  S032["032 · Tools operating_system"]:::todo
  S033["033 · Tools search + git đọc"]:::todo
  S034["034 · Tool shell.run"]:::todo
  S036["036 · Context Manager v0"]:::todo
  S037["037 · Agent Core v0"]:::todo
  S038["038 · Agent Runtime v0"]:::todo
  S040["040 · HTTP API v0"]:::todo
  S041["041 · Default agent + prompt"]:::todo
  S042["042 · Kết thúc A"]:::todo
  S002 --> S003
  S014 --> S015
  S015 --> S016
  S016 --> S017
  S017 --> S018
  S004 --> S019
  S017 --> S019
  S016 --> S020
  S003 --> S021
  S017 --> S021
  S020 --> S021
  S018 --> S026
  S020 --> S026
  S019 --> S027
  S026 --> S027
  S002 --> S028
  S019 --> S028
  S028 --> S029
  S018 --> S092
  S029 --> S092
  S018 --> S095
  S021 --> S022
  S095 --> S022
  S092 --> S031
  S095 --> S031
  S031 --> S032
  S031 --> S033
  S031 --> S034
  S026 --> S036
  S031 --> S036
  S027 --> S037
  S036 --> S037
  S037 --> S038
  S003 --> S040
  S038 --> S040
  S032 --> S041
  S033 --> S041
  S034 --> S041
  S022 --> S042
  S040 --> S042
  S041 --> S042
  classDef done fill:#d3f9d8,stroke:#2b8a3e,color:#111
  classDef prog fill:#fff3bf,stroke:#e67700,color:#111
  classDef block fill:#ffe3e3,stroke:#c92a2a,color:#111
  classDef todo fill:#f1f3f5,stroke:#868e96,color:#111
  classDef ext fill:#ffffff,stroke:#adb5bd,stroke-dasharray:4 3,color:#495057
```

### B — Plugin hoá và nhóm công việc

```mermaid
flowchart TB
  S021(["021 · Provider transport"]):::ext
  S031(["031 · Tool Registry"]):::ext
  S034(["034 · Tool shell.run"]):::ext
  S036(["036 · Context Manager v0"]):::ext
  S038(["038 · Agent Runtime v0"]):::ext
  S095(["095 · Loader v0"]):::ext
  S023["023 · Adapter anthropic"]:::todo
  S024["024 · Adapter gemini"]:::todo
  S046["046 · T9 extension + OQ-15"]:::todo
  S047["047 · Plugin loader"]:::todo
  S048["048 · Tool discovery"]:::todo
  S050["050 · Plugin conformance"]:::todo
  S051["051 · Hook Bus"]:::todo
  S052["052 · Skills system"]:::todo
  S053["053 · Tools build_test"]:::todo
  S054["054 · Process nền"]:::todo
  S093["093 · Delegate một cấp"]:::todo
  S076["076 · Team registry"]:::todo
  S094["094 · Kết thúc B"]:::todo
  S021 --> S023
  S095 --> S023
  S021 --> S024
  S095 --> S024
  S031 --> S047
  S046 --> S047
  S036 --> S048
  S047 --> S048
  S047 --> S050
  S038 --> S051
  S047 --> S051
  S036 --> S052
  S047 --> S052
  S034 --> S053
  S047 --> S053
  S034 --> S054
  S038 --> S054
  S047 --> S054
  S038 --> S093
  S047 --> S093
  S052 --> S076
  S093 --> S076
  S023 --> S094
  S024 --> S094
  S048 --> S094
  S050 --> S094
  S051 --> S094
  S053 --> S094
  S054 --> S094
  S076 --> S094
  classDef done fill:#d3f9d8,stroke:#2b8a3e,color:#111
  classDef prog fill:#fff3bf,stroke:#e67700,color:#111
  classDef block fill:#ffe3e3,stroke:#c92a2a,color:#111
  classDef todo fill:#f1f3f5,stroke:#868e96,color:#111
  classDef ext fill:#ffffff,stroke:#adb5bd,stroke-dasharray:4 3,color:#495057
```

### C — Độ tin cậy: quyền và resume

```mermaid
flowchart TB
  S002(["002 · Quyết định của chủ dự án"]):::ext
  S040(["040 · HTTP API v0"]):::ext
  S042(["042 · Kết thúc A"]):::ext
  S092(["092 · Guard tối thiểu"]):::ext
  S007["007 · T6 bảo mật Windows"]:::todo
  S030["030 · Permission Gate"]:::todo
  S039["039 · Resume"]:::todo
  S043["043 · Kết thúc C"]:::todo
  S002 --> S007
  S007 --> S030
  S092 --> S030
  S040 --> S039
  S030 --> S043
  S039 --> S043
  S042 --> S043
  classDef done fill:#d3f9d8,stroke:#2b8a3e,color:#111
  classDef prog fill:#fff3bf,stroke:#e67700,color:#111
  classDef block fill:#ffe3e3,stroke:#c92a2a,color:#111
  classDef todo fill:#f1f3f5,stroke:#868e96,color:#111
  classDef ext fill:#ffffff,stroke:#adb5bd,stroke-dasharray:4 3,color:#495057
```

### D — Evals

```mermaid
flowchart TB
  S001(["001 · Rà soát tài liệu"]):::ext
  S002(["002 · Quyết định của chủ dự án"]):::ext
  S003(["003 · Thiết kế HTTP API"]):::ext
  S004(["004 · T1 + OQ-08 event store"]):::ext
  S007(["007 · T6 bảo mật Windows"]):::ext
  S022(["022 · Adapter openai_compatible"]):::ext
  S023(["023 · Adapter anthropic"]):::ext
  S024(["024 · Adapter gemini"]):::ext
  S030(["030 · Permission Gate"]):::ext
  S037(["037 · Agent Core v0"]):::ext
  S040(["040 · HTTP API v0"]):::ext
  S043(["043 · Kết thúc C"]):::ext
  S005["005 · T3 tool & edit format"]:::todo
  S008["008 · T7 provider & tool calling"]:::todo
  S009["009 · T2 phương pháp eval"]:::todo
  S010["010 · Contracts v1"]:::todo
  S011["011 · Eval v0 dataset"]:::todo
  S012["012 · Baseline + ngưỡng"]:::todo
  S013["013 · Tài liệu v1 (M1)"]:::todo
  S025["025 · Text tool calling"]:::todo
  S035["035 · Evaluation v0"]:::todo
  S044["044 · Metrics + eval runner"]:::todo
  S045["045 · Kết thúc D (M2)"]:::todo
  S002 --> S008
  S003 --> S010
  S004 --> S010
  S005 --> S010
  S002 --> S011
  S009 --> S011
  S008 --> S012
  S011 --> S012
  S001 --> S013
  S007 --> S013
  S010 --> S013
  S012 --> S013
  S005 --> S025
  S008 --> S025
  S022 --> S025
  S030 --> S035
  S037 --> S035
  S011 --> S044
  S040 --> S044
  S013 --> S045
  S023 --> S045
  S024 --> S045
  S025 --> S045
  S035 --> S045
  S043 --> S045
  S044 --> S045
  classDef done fill:#d3f9d8,stroke:#2b8a3e,color:#111
  classDef prog fill:#fff3bf,stroke:#e67700,color:#111
  classDef block fill:#ffe3e3,stroke:#c92a2a,color:#111
  classDef todo fill:#f1f3f5,stroke:#868e96,color:#111
  classDef ext fill:#ffffff,stroke:#adb5bd,stroke-dasharray:4 3,color:#495057
```

### E — Nâng cao

```mermaid
flowchart TB
  S002(["002 · Quyết định của chủ dự án"]):::ext
  S005(["005 · T3 tool & edit format"]):::ext
  S023(["023 · Adapter anthropic"]):::ext
  S030(["030 · Permission Gate"]):::ext
  S031(["031 · Tool Registry"]):::ext
  S032(["032 · Tools operating_system"]):::ext
  S033(["033 · Tools search + git đọc"]):::ext
  S034(["034 · Tool shell.run"]):::ext
  S035(["035 · Evaluation v0"]):::ext
  S036(["036 · Context Manager v0"]):::ext
  S038(["038 · Agent Runtime v0"]):::ext
  S039(["039 · Resume"]):::ext
  S040(["040 · HTTP API v0"]):::ext
  S043(["043 · Kết thúc C"]):::ext
  S044(["044 · Metrics + eval runner"]):::ext
  S047(["047 · Plugin loader"]):::ext
  S048(["048 · Tool discovery"]):::ext
  S050(["050 · Plugin conformance"]):::ext
  S051(["051 · Hook Bus"]):::ext
  S052(["052 · Skills system"]):::ext
  S053(["053 · Tools build_test"]):::ext
  S054(["054 · Process nền"]):::ext
  S076(["076 · Team registry"]):::ext
  S093(["093 · Delegate một cấp"]):::ext
  S006["006 · T4 context & repo lớn"]:::todo
  S049["049 · MCP runtime"]:::todo
  S055["055 · Tools package"]:::todo
  S056["056 · Plugin C# mẫu + guide"]:::todo
  S057["057 · Mốc P3 (M3)"]:::todo
  S058["058 · Planning artifacts"]:::todo
  S059["059 · Workflow small_task"]:::todo
  S060["060 · Context compaction"]:::todo
  S061["061 · Chốt định dạng edit"]:::todo
  S062["062 · code_intel"]:::todo
  S063["063 · Undo + commit policy"]:::todo
  S064["064 · Mốc P4 (M4)"]:::todo
  S065["065 · Baseline + regression"]:::todo
  S066["066 · Failure memory + no_progress"]:::todo
  S067["067 · Test selection"]:::todo
  S068["068 · Escalation flow"]:::todo
  S069["069 · Review gate"]:::todo
  S070["070 · Skill library v1"]:::todo
  S071["071 · Mốc P5 (M5)"]:::todo
  S072["072 · delegate + job con"]:::todo
  S073["073 · Worktree"]:::todo
  S074["074 · Scheduler song song"]:::todo
  S075["075 · Merge + integration gate"]:::todo
  S077["077 · PM agent"]:::todo
  S078["078 · Workflow large_project"]:::todo
  S079["079 · Model routing"]:::todo
  S080["080 · Tools web"]:::todo
  S081["081 · Tools database"]:::todo
  S082["082 · Tools browser"]:::todo
  S083["083 · Mốc P6 (M6)"]:::todo
  S084["084 · Eval v1"]:::todo
  S085["085 · Terminal-Bench 2.0"]:::block
  S086["086 · Cache, chi phí, registry"]:::todo
  S087["087 · Sandbox Windows"]:::todo
  S088["088 · Long-term memory"]:::todo
  S089["089 · OQ-20 ngôn ngữ lõi"]:::todo
  S090["090 · Documentation"]:::todo
  S091["091 · Release v1.0 (M7)"]:::todo
  S002 --> S006
  S047 --> S049
  S030 --> S055
  S034 --> S055
  S047 --> S055
  S049 --> S056
  S050 --> S056
  S044 --> S057
  S048 --> S057
  S051 --> S057
  S052 --> S057
  S053 --> S057
  S054 --> S057
  S055 --> S057
  S056 --> S057
  S031 --> S058
  S035 --> S059
  S038 --> S059
  S058 --> S059
  S006 --> S060
  S044 --> S060
  S005 --> S061
  S032 --> S061
  S044 --> S061
  S006 --> S062
  S047 --> S062
  S030 --> S063
  S033 --> S063
  S040 --> S063
  S059 --> S064
  S060 --> S064
  S061 --> S064
  S062 --> S064
  S063 --> S064
  S035 --> S065
  S053 --> S065
  S065 --> S066
  S062 --> S067
  S065 --> S067
  S040 --> S068
  S059 --> S068
  S066 --> S068
  S035 --> S069
  S044 --> S070
  S052 --> S070
  S067 --> S071
  S068 --> S071
  S069 --> S071
  S070 --> S071
  S030 --> S072
  S039 --> S072
  S093 --> S072
  S072 --> S073
  S058 --> S074
  S073 --> S074
  S035 --> S075
  S074 --> S075
  S059 --> S077
  S076 --> S077
  S068 --> S078
  S075 --> S078
  S077 --> S078
  S077 --> S079
  S030 --> S080
  S036 --> S080
  S050 --> S080
  S030 --> S081
  S049 --> S081
  S050 --> S081
  S030 --> S082
  S049 --> S082
  S050 --> S082
  S054 --> S082
  S044 --> S083
  S078 --> S083
  S079 --> S083
  S044 --> S084
  S084 --> S085
  S023 --> S086
  S048 --> S086
  S084 --> S086
  S043 --> S087
  S066 --> S088
  S084 --> S088
  S086 --> S089
  S056 --> S090
  S078 --> S090
  S089 --> S091
  S090 --> S091
  classDef done fill:#d3f9d8,stroke:#2b8a3e,color:#111
  classDef prog fill:#fff3bf,stroke:#e67700,color:#111
  classDef block fill:#ffe3e3,stroke:#c92a2a,color:#111
  classDef todo fill:#f1f3f5,stroke:#868e96,color:#111
  classDef ext fill:#ffffff,stroke:#adb5bd,stroke-dasharray:4 3,color:#495057
```

## 5. Quyết định còn mở ↔ Step

| OQ | Nội dung | Trạng thái (2026-11-30) | Đề xuất ở | Chốt ở | Step cần quyết định này |
|---|---|---|---|---|---|
| OQ-01 | Provider và việc gửi code ra ngoài | Đã chốt (ADR-023) | — | [002](steps/STEP_002_owner_decisions.md) | [008](steps/STEP_008_research_provider_tool_calling.md), [011](steps/STEP_011_eval_v0_dataset.md), [012](steps/STEP_012_baseline_and_thresholds.md), [018](steps/STEP_018_layered_config.md), [022](steps/STEP_022_adapter_openai_compatible.md), [026](steps/STEP_026_model_registry.md), [079](steps/STEP_079_model_routing.md) |
| OQ-02 | Giao thức khám phá tool (ADR-005) | Đã chốt (ADR-005) | — | [002](steps/STEP_002_owner_decisions.md) | [048](steps/STEP_048_tool_discovery.md) |
| OQ-03 | Agent là đơn vị duy nhất (ADR-010) | Đã chốt (ADR-010) | — | [002](steps/STEP_002_owner_decisions.md) | [072](steps/STEP_072_delegate_subjobs.md), [076](steps/STEP_076_team_registry_plugins.md), [077](steps/STEP_077_pm_agent_orchestration.md) |
| OQ-04 | Môi trường chạy và shell (nền tảng đã chốt Windows — ADR-022) | Đã chốt (ADR-026) | — | [002](steps/STEP_002_owner_decisions.md) | [007](steps/STEP_007_research_security_windows.md), [028](steps/STEP_028_process_runner_windows.md), [034](steps/STEP_034_tools_shell_run.md), [041](steps/STEP_041_default_agent_prompt.md), [087](steps/STEP_087_sandbox_windows.md) |
| OQ-05 | Stack ưu tiên cho eval và skill | Đã chốt (ADR-027) | — | [002](steps/STEP_002_owner_decisions.md) | [006](steps/STEP_006_research_context_large_repo.md), [011](steps/STEP_011_eval_v0_dataset.md), [052](steps/STEP_052_skills_system.md), [053](steps/STEP_053_tools_build_test.md), [062](steps/STEP_062_code_intel.md), [070](steps/STEP_070_skill_library_v1.md), [081](steps/STEP_081_tools_database_mcp.md) |
| OQ-06 | Định dạng sửa code (edit) | Mở | [005](steps/STEP_005_research_tool_interface_edit.md) | [061](steps/STEP_061_edit_format_final.md) | [032](steps/STEP_032_tools_operating_system.md) |
| OQ-07 | Cách hiểu repo lớn | Mở | [006](steps/STEP_006_research_context_large_repo.md) | [062](steps/STEP_062_code_intel.md) | [033](steps/STEP_033_tools_search_git_read.md), [067](steps/STEP_067_test_selection.md) |
| OQ-08 | Lưu event log: JSONL hay SQLite | Mở | — | [004](steps/STEP_004_research_agent_loop_state.md) | [019](steps/STEP_019_session_store.md), [039](steps/STEP_039_resume_recovery.md) |
| OQ-09 | Định dạng config, manifest, artifact | Đã chốt (ADR-031) | — | Chủ dự án, 2026-11-28 (ADR-031) | [016](steps/STEP_016_contracts_as_code.md), [018](steps/STEP_018_layered_config.md), [041](steps/STEP_041_default_agent_prompt.md), [047](steps/STEP_047_plugin_loader.md), [058](steps/STEP_058_planning_artifacts.md), [059](steps/STEP_059_workflow_engine_small_task.md) |
| OQ-10 | Memory dài hạn do agent ghi | Mở | — | [088](steps/STEP_088_long_term_memory.md) | — |
| OQ-11 | Chế độ tự chủ mặc định và UX phê duyệt | Đã chốt (ADR-028) | — | [002](steps/STEP_002_owner_decisions.md) | [003](steps/STEP_003_http_api_design.md), [030](steps/STEP_030_permission_gate.md), [038](steps/STEP_038_agent_runtime_v0.md), [040](steps/STEP_040_http_api_v0.md) |
| OQ-12 | Ngân sách và ngưỡng mặc định | Mở | — | [012](steps/STEP_012_baseline_and_thresholds.md) | [027](steps/STEP_027_budget_manager.md), [036](steps/STEP_036_context_manager_v0.md), [037](steps/STEP_037_agent_core_v0.md), [041](steps/STEP_041_default_agent_prompt.md), [060](steps/STEP_060_context_compaction.md), [066](steps/STEP_066_failure_memory_no_progress.md), [072](steps/STEP_072_delegate_subjobs.md), [074](steps/STEP_074_parallel_scheduler.md) |
| OQ-13 | MCP transport ban đầu | Mở | [046](steps/STEP_046_research_extension_trust.md) | [049](steps/STEP_049_mcp_runtime.md) | — |
| OQ-14 | Số worker song song, rate limit theo provider | Mở | — | [074](steps/STEP_074_parallel_scheduler.md) | [072](steps/STEP_072_delegate_subjobs.md) |
| OQ-15 | Cơ chế tin cậy plugin và skill | Mở | — | [046](steps/STEP_046_research_extension_trust.md) | [047](steps/STEP_047_plugin_loader.md), [052](steps/STEP_052_skills_system.md) |
| OQ-16 | Thứ tự ưu tiên chọn model cho vai trò | Mở | — | [079](steps/STEP_079_model_routing.md) | [026](steps/STEP_026_model_registry.md), [077](steps/STEP_077_pm_agent_orchestration.md) |
| OQ-17 | Hỗ trợ ACP/IDE | Mở | — | Ngoài kế hoạch | — |
| OQ-18 | Tên package và thư mục state | Đã chốt (ADR-029) | — | [002](steps/STEP_002_owner_decisions.md) | [003](steps/STEP_003_http_api_design.md), [010](steps/STEP_010_contracts_v1_config_format.md), [017](steps/STEP_017_secrets_redaction_logging.md), [018](steps/STEP_018_layered_config.md), [019](steps/STEP_019_session_store.md) |
| OQ-19 | Quyền ghi của team analysis/review | Mở | — | [076](steps/STEP_076_team_registry_plugins.md) | — |
| OQ-20 | Ngôn ngữ dài hạn của lõi | Mở | — | [089](steps/STEP_089_core_language_decision.md) | — |
| OQ-21 | Cách merge kết quả worker, ai giải quyết conflict | Mở | — | [075](steps/STEP_075_merge_integration_gate.md) | — |
| OQ-22 | Agent có được tự commit/push | Mở | — | [063](steps/STEP_063_undo_and_commit_policy.md) | [029](steps/STEP_029_workspace_path_checkpoint.md), [073](steps/STEP_073_worktree_lifecycle.md) |
| OQ-23 | Kênh nhắn tin trực tiếp giữa các agent | Mở | — | [083](steps/STEP_083_phase6_exit_m6.md) | [072](steps/STEP_072_delegate_subjobs.md) |
| OQ-24 | Model tóm tắt khi nén context | Mở | [006](steps/STEP_006_research_context_large_repo.md) | [060](steps/STEP_060_context_compaction.md) | — |
| OQ-25 | Chi tiết HTTP API (bind, xác thực, stream) | Đã chốt (ADR-024) | — | [002](steps/STEP_002_owner_decisions.md) | [010](steps/STEP_010_contracts_v1_config_format.md), [040](steps/STEP_040_http_api_v0.md), [043](steps/STEP_043_security_test_suite.md) |

Ghi chú: OQ-12 được chốt giá trị tạm ở Step 012 và hiệu chỉnh ở Step 086. OQ-04: nền tảng đã chốt (ADR-022), shell và sandbox giai đoạn đầu đã có đề xuất (c); bản PowerShell chốt ở Step 002, sandbox mạnh hơn ở Step 087. Nội dung đầy đủ của từng câu trả lời: [open-questions.md](../open-questions.md).

## 6. Khác biệt so với planning/task-breakdown.md

Kế hoạch này chi tiết hoá [task-breakdown.md](../planning/task-breakdown.md). Ánh xạ:

| Task | Step |
|---|---|
| P1-01 | [001](steps/STEP_001_docs_reconciliation.md) |
| P1-02 | [002](steps/STEP_002_owner_decisions.md) |
| P1-03 | [004](steps/STEP_004_research_agent_loop_state.md) |
| P1-04 | [005](steps/STEP_005_research_tool_interface_edit.md) |
| P1-05 | [006](steps/STEP_006_research_context_large_repo.md) |
| P1-06 | [007](steps/STEP_007_research_security_windows.md) |
| P1-07 | [008](steps/STEP_008_research_provider_tool_calling.md) |
| P1-08 | [011](steps/STEP_011_eval_v0_dataset.md) |
| P1-09 | [012](steps/STEP_012_baseline_and_thresholds.md) |
| P1-10 | [010](steps/STEP_010_contracts_v1_config_format.md) |
| P1-11 | [012](steps/STEP_012_baseline_and_thresholds.md) |
| P1-12 | [009](steps/STEP_009_research_evaluation_method.md) |
| P2-01 | [014](steps/STEP_014_project_skeleton.md) |
| P2-02 | [019](steps/STEP_019_session_store.md), [039](steps/STEP_039_resume_recovery.md) |
| P2-03 | [018](steps/STEP_018_layered_config.md) |
| P2-04 | [020](steps/STEP_020_canonical_format_scripted_provider.md), [022](steps/STEP_022_adapter_openai_compatible.md) |
| P2-05 | [023](steps/STEP_023_adapter_anthropic.md), [024](steps/STEP_024_adapter_gemini.md) |
| P2-06 | [026](steps/STEP_026_model_registry.md) |
| P2-07 | [020](steps/STEP_020_canonical_format_scripted_provider.md), [037](steps/STEP_037_agent_core_v0.md) |
| P2-08 | [036](steps/STEP_036_context_manager_v0.md) |
| P2-09 | [028](steps/STEP_028_process_runner_windows.md), [029](steps/STEP_029_workspace_path_checkpoint.md) |
| P2-10 | [031](steps/STEP_031_tool_registry.md), [032](steps/STEP_032_tools_operating_system.md), [033](steps/STEP_033_tools_search_git_read.md), [034](steps/STEP_034_tools_shell_run.md) |
| P2-11 | [030](steps/STEP_030_permission_gate.md), [043](steps/STEP_043_security_test_suite.md) |
| P2-12 | [035](steps/STEP_035_evaluation_engine_v0.md) |
| P2-13 | [027](steps/STEP_027_budget_manager.md) |
| P2-14 | [040](steps/STEP_040_http_api_v0.md) |
| P2-15 | [044](steps/STEP_044_metrics_eval_runner.md), [045](steps/STEP_045_phase2_exit_m2.md) |
| P3-01 | [047](steps/STEP_047_plugin_loader.md) |
| P3-02 | [048](steps/STEP_048_tool_discovery.md) |
| P3-03 | [049](steps/STEP_049_mcp_runtime.md) |
| P3-04 | [050](steps/STEP_050_plugin_conformance.md) |
| P3-05 | [057](steps/STEP_057_phase3_exit_m3.md) |
| P3-06 | [052](steps/STEP_052_skills_system.md) |
| P3-07 | [051](steps/STEP_051_hook_bus.md) |
| P3-08 | [053](steps/STEP_053_tools_build_test.md) |
| P3-09 | [056](steps/STEP_056_external_plugin_sample_guide.md) |
| P3-10 | [046](steps/STEP_046_research_extension_trust.md) |

Thay đổi thứ tự phụ thuộc so với task-breakdown, kèm lý do ([ISSUES I-04](ISSUES.md#i-04)):

| Task-breakdown | Kế hoạch này | Lý do |
|---|---|---|
| P1 → P2 (nghiên cứu và eval trước khi viết code) | Giai đoạn A–E | ADR-036: bắt đầu từ lõi tối thiểu; nghiên cứu làm trước Step cần kết quả; eval ở giai đoạn D, smoke eval cuối A |
| P2-11 Permission Gate phụ thuộc P2-10 (tool) | Guard tối thiểu (092) đứng trước Tool Registry (031); Gate đầy đủ (030) ở giai đoạn C, cùng interface | Tool Registry là nơi duy nhất gọi Gate; ADR-036 |
| P2-13 Budget manager phụ thuộc P2-07 (Core) | Step 027 đứng trước Step 037 (Agent Core) | Core cần điều kiện dừng `budget_exhausted` |
| P2-12 Evaluation phụ thuộc P2-09 | Step 035 ở giai đoạn D, phụ thuộc Gate (030) và checkpoint (029); Agent Core giai đoạn A chưa gọi `verify` | ADR-036: kiểm chứng và eval thêm khi cần độ tin cậy |
| P2-14 CLI v0 | Step 040 HTTP API phụ thuộc đặc tả (003); endpoint resume thêm ở Step 039 (giai đoạn C) | ADR-022, ADR-036 |
| P1-10 chốt OQ-08 và OQ-09 | OQ-08 chốt ở Step 004 (cùng nghiên cứu T1, P1-03); Step 010 không còn chốt OQ-09 (đã đóng bằng ADR-031) và phụ thuộc thêm Step 003 (nhóm cấu hình `http`) | Prototype event store gắn với nghiên cứu vòng lặp và state |
| (không có) | Nghiên cứu T5, T8, T10 gộp vào Step 066, 058 và 074/083 | Có trong research/landscape.md §3 nhưng chưa có task; đặt vào Step đầu tiên cần kết quả |
| (không có) | Step 015, 016, 017, 025, 041, 042, 043, 044 | Công việc cần thiết nhưng chưa có task riêng: CI, contracts thành code, secrets/logging, chế độ `text`, prompt mặc định, tích hợp e2e, bộ test bảo mật, eval runner |

## 7. Bảng đầy đủ

| Step | Phụ thuộc kỹ thuật | Cổng | Được cần bởi |
|---|---|---|---|
| [001](steps/STEP_001_docs_reconciliation.md) Rà soát tài liệu | — | — | [013](steps/STEP_013_phase1_exit_review.md) |
| [002](steps/STEP_002_owner_decisions.md) Quyết định của chủ dự án | — | — | [003](steps/STEP_003_http_api_design.md), [028](steps/STEP_028_process_runner_windows.md), [022](steps/STEP_022_adapter_openai_compatible.md), [048](steps/STEP_048_tool_discovery.md), [007](steps/STEP_007_research_security_windows.md), [030](steps/STEP_030_permission_gate.md), [008](steps/STEP_008_research_provider_tool_calling.md), [010](steps/STEP_010_contracts_v1_config_format.md), [011](steps/STEP_011_eval_v0_dataset.md), [012](steps/STEP_012_baseline_and_thresholds.md), [013](steps/STEP_013_phase1_exit_review.md), [006](steps/STEP_006_research_context_large_repo.md) |
| [003](steps/STEP_003_http_api_design.md) Thiết kế HTTP API | [002](steps/STEP_002_owner_decisions.md) | — | [021](steps/STEP_021_provider_transport.md), [040](steps/STEP_040_http_api_v0.md), [010](steps/STEP_010_contracts_v1_config_format.md), [013](steps/STEP_013_phase1_exit_review.md) |
| [004](steps/STEP_004_research_agent_loop_state.md) T1 + OQ-08 event store | — | — | [019](steps/STEP_019_session_store.md), [010](steps/STEP_010_contracts_v1_config_format.md), [013](steps/STEP_013_phase1_exit_review.md) |
| [014](steps/STEP_014_project_skeleton.md) Khung project | — | — | [015](steps/STEP_015_ci_and_checks.md), [016](steps/STEP_016_contracts_as_code.md), [017](steps/STEP_017_secrets_redaction_logging.md) |
| [015](steps/STEP_015_ci_and_checks.md) CI + check_docs | [014](steps/STEP_014_project_skeleton.md) | — | [016](steps/STEP_016_contracts_as_code.md), [045](steps/STEP_045_phase2_exit_m2.md), [090](steps/STEP_090_documentation.md) |
| [016](steps/STEP_016_contracts_as_code.md) Contracts as code | [014](steps/STEP_014_project_skeleton.md), [015](steps/STEP_015_ci_and_checks.md) | — | [017](steps/STEP_017_secrets_redaction_logging.md), [018](steps/STEP_018_layered_config.md), [019](steps/STEP_019_session_store.md), [020](steps/STEP_020_canonical_format_scripted_provider.md), [028](steps/STEP_028_process_runner_windows.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [092](steps/STEP_092_guard_minimal.md), [095](steps/STEP_095_plugin_loader_v0.md), [031](steps/STEP_031_tool_registry.md), [037](steps/STEP_037_agent_core_v0.md), [030](steps/STEP_030_permission_gate.md), [035](steps/STEP_035_evaluation_engine_v0.md), [058](steps/STEP_058_planning_artifacts.md), [072](steps/STEP_072_delegate_subjobs.md) |
| [017](steps/STEP_017_secrets_redaction_logging.md) Secrets + redaction + logging | [014](steps/STEP_014_project_skeleton.md), [016](steps/STEP_016_contracts_as_code.md) | — | [018](steps/STEP_018_layered_config.md), [019](steps/STEP_019_session_store.md), [021](steps/STEP_021_provider_transport.md), [028](steps/STEP_028_process_runner_windows.md), [092](steps/STEP_092_guard_minimal.md), [049](steps/STEP_049_mcp_runtime.md) |
| [018](steps/STEP_018_layered_config.md) Config nhiều lớp | [016](steps/STEP_016_contracts_as_code.md), [017](steps/STEP_017_secrets_redaction_logging.md) | — | [026](steps/STEP_026_model_registry.md), [092](steps/STEP_092_guard_minimal.md), [095](steps/STEP_095_plugin_loader_v0.md), [036](steps/STEP_036_context_manager_v0.md), [038](steps/STEP_038_agent_runtime_v0.md), [041](steps/STEP_041_default_agent_prompt.md), [047](steps/STEP_047_plugin_loader.md), [030](steps/STEP_030_permission_gate.md) |
| [019](steps/STEP_019_session_store.md) Session store | [004](steps/STEP_004_research_agent_loop_state.md), [016](steps/STEP_016_contracts_as_code.md), [017](steps/STEP_017_secrets_redaction_logging.md) | — | [027](steps/STEP_027_budget_manager.md), [028](steps/STEP_028_process_runner_windows.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [031](steps/STEP_031_tool_registry.md), [036](steps/STEP_036_context_manager_v0.md), [037](steps/STEP_037_agent_core_v0.md), [038](steps/STEP_038_agent_runtime_v0.md), [039](steps/STEP_039_resume_recovery.md), [035](steps/STEP_035_evaluation_engine_v0.md), [044](steps/STEP_044_metrics_eval_runner.md), [058](steps/STEP_058_planning_artifacts.md) |
| [020](steps/STEP_020_canonical_format_scripted_provider.md) Canonical + scripted provider | [016](steps/STEP_016_contracts_as_code.md) | — | [021](steps/STEP_021_provider_transport.md), [026](steps/STEP_026_model_registry.md), [036](steps/STEP_036_context_manager_v0.md), [037](steps/STEP_037_agent_core_v0.md) |
| [021](steps/STEP_021_provider_transport.md) Provider transport | [003](steps/STEP_003_http_api_design.md), [017](steps/STEP_017_secrets_redaction_logging.md), [020](steps/STEP_020_canonical_format_scripted_provider.md) | — | [022](steps/STEP_022_adapter_openai_compatible.md), [023](steps/STEP_023_adapter_anthropic.md), [024](steps/STEP_024_adapter_gemini.md) |
| [026](steps/STEP_026_model_registry.md) Model Registry v0 | [018](steps/STEP_018_layered_config.md), [020](steps/STEP_020_canonical_format_scripted_provider.md) | — | [027](steps/STEP_027_budget_manager.md), [036](steps/STEP_036_context_manager_v0.md), [060](steps/STEP_060_context_compaction.md), [069](steps/STEP_069_review_gate.md), [077](steps/STEP_077_pm_agent_orchestration.md), [079](steps/STEP_079_model_routing.md), [086](steps/STEP_086_cost_cache_registry_calibration.md) |
| [027](steps/STEP_027_budget_manager.md) Budget manager | [019](steps/STEP_019_session_store.md), [026](steps/STEP_026_model_registry.md) | — | [037](steps/STEP_037_agent_core_v0.md), [038](steps/STEP_038_agent_runtime_v0.md), [072](steps/STEP_072_delegate_subjobs.md) |
| [028](steps/STEP_028_process_runner_windows.md) Process runner Windows | [002](steps/STEP_002_owner_decisions.md), [016](steps/STEP_016_contracts_as_code.md), [017](steps/STEP_017_secrets_redaction_logging.md), [019](steps/STEP_019_session_store.md) | — | [029](steps/STEP_029_workspace_path_checkpoint.md), [033](steps/STEP_033_tools_search_git_read.md), [034](steps/STEP_034_tools_shell_run.md), [054](steps/STEP_054_background_processes.md), [035](steps/STEP_035_evaluation_engine_v0.md), [049](steps/STEP_049_mcp_runtime.md), [087](steps/STEP_087_sandbox_windows.md) |
| [029](steps/STEP_029_workspace_path_checkpoint.md) Workspace + checkpoint | [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [028](steps/STEP_028_process_runner_windows.md) | — | [092](steps/STEP_092_guard_minimal.md), [031](steps/STEP_031_tool_registry.md), [032](steps/STEP_032_tools_operating_system.md), [033](steps/STEP_033_tools_search_git_read.md), [039](steps/STEP_039_resume_recovery.md), [035](steps/STEP_035_evaluation_engine_v0.md), [063](steps/STEP_063_undo_and_commit_policy.md), [073](steps/STEP_073_worktree_lifecycle.md) |
| [092](steps/STEP_092_guard_minimal.md) Guard tối thiểu | [016](steps/STEP_016_contracts_as_code.md), [017](steps/STEP_017_secrets_redaction_logging.md), [018](steps/STEP_018_layered_config.md), [029](steps/STEP_029_workspace_path_checkpoint.md) | — | [031](steps/STEP_031_tool_registry.md), [034](steps/STEP_034_tools_shell_run.md), [038](steps/STEP_038_agent_runtime_v0.md), [030](steps/STEP_030_permission_gate.md) |
| [095](steps/STEP_095_plugin_loader_v0.md) Loader v0 | [016](steps/STEP_016_contracts_as_code.md), [018](steps/STEP_018_layered_config.md) | — | [022](steps/STEP_022_adapter_openai_compatible.md), [031](steps/STEP_031_tool_registry.md), [032](steps/STEP_032_tools_operating_system.md), [033](steps/STEP_033_tools_search_git_read.md), [034](steps/STEP_034_tools_shell_run.md), [038](steps/STEP_038_agent_runtime_v0.md), [023](steps/STEP_023_adapter_anthropic.md), [024](steps/STEP_024_adapter_gemini.md), [047](steps/STEP_047_plugin_loader.md) |
| [022](steps/STEP_022_adapter_openai_compatible.md) Adapter openai_compatible | [002](steps/STEP_002_owner_decisions.md), [021](steps/STEP_021_provider_transport.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | [042](steps/STEP_042_mvp_e2e_integration.md), [025](steps/STEP_025_text_tool_calling.md) |
| [031](steps/STEP_031_tool_registry.md) Tool Registry | [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [092](steps/STEP_092_guard_minimal.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | [032](steps/STEP_032_tools_operating_system.md), [033](steps/STEP_033_tools_search_git_read.md), [034](steps/STEP_034_tools_shell_run.md), [036](steps/STEP_036_context_manager_v0.md), [037](steps/STEP_037_agent_core_v0.md), [041](steps/STEP_041_default_agent_prompt.md), [047](steps/STEP_047_plugin_loader.md), [058](steps/STEP_058_planning_artifacts.md), [062](steps/STEP_062_code_intel.md) |
| [032](steps/STEP_032_tools_operating_system.md) Tools operating_system | [029](steps/STEP_029_workspace_path_checkpoint.md), [031](steps/STEP_031_tool_registry.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | [041](steps/STEP_041_default_agent_prompt.md), [061](steps/STEP_061_edit_format_final.md) |
| [033](steps/STEP_033_tools_search_git_read.md) Tools search + git đọc | [028](steps/STEP_028_process_runner_windows.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [031](steps/STEP_031_tool_registry.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | [041](steps/STEP_041_default_agent_prompt.md), [063](steps/STEP_063_undo_and_commit_policy.md) |
| [034](steps/STEP_034_tools_shell_run.md) Tool shell.run | [028](steps/STEP_028_process_runner_windows.md), [031](steps/STEP_031_tool_registry.md), [092](steps/STEP_092_guard_minimal.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | [041](steps/STEP_041_default_agent_prompt.md), [053](steps/STEP_053_tools_build_test.md), [054](steps/STEP_054_background_processes.md), [055](steps/STEP_055_tools_package.md) |
| [036](steps/STEP_036_context_manager_v0.md) Context Manager v0 | [018](steps/STEP_018_layered_config.md), [019](steps/STEP_019_session_store.md), [020](steps/STEP_020_canonical_format_scripted_provider.md), [026](steps/STEP_026_model_registry.md), [031](steps/STEP_031_tool_registry.md) | — | [037](steps/STEP_037_agent_core_v0.md), [048](steps/STEP_048_tool_discovery.md), [052](steps/STEP_052_skills_system.md), [060](steps/STEP_060_context_compaction.md), [066](steps/STEP_066_failure_memory_no_progress.md), [080](steps/STEP_080_tools_web_fetch.md), [088](steps/STEP_088_long_term_memory.md) |
| [037](steps/STEP_037_agent_core_v0.md) Agent Core v0 | [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [020](steps/STEP_020_canonical_format_scripted_provider.md), [027](steps/STEP_027_budget_manager.md), [031](steps/STEP_031_tool_registry.md), [036](steps/STEP_036_context_manager_v0.md) | — | [038](steps/STEP_038_agent_runtime_v0.md), [093](steps/STEP_093_delegate_single_level.md), [035](steps/STEP_035_evaluation_engine_v0.md), [066](steps/STEP_066_failure_memory_no_progress.md), [069](steps/STEP_069_review_gate.md), [072](steps/STEP_072_delegate_subjobs.md) |
| [038](steps/STEP_038_agent_runtime_v0.md) Agent Runtime v0 | [018](steps/STEP_018_layered_config.md), [019](steps/STEP_019_session_store.md), [027](steps/STEP_027_budget_manager.md), [037](steps/STEP_037_agent_core_v0.md), [092](steps/STEP_092_guard_minimal.md), [095](steps/STEP_095_plugin_loader_v0.md) | — | [040](steps/STEP_040_http_api_v0.md), [051](steps/STEP_051_hook_bus.md), [054](steps/STEP_054_background_processes.md), [093](steps/STEP_093_delegate_single_level.md), [039](steps/STEP_039_resume_recovery.md), [059](steps/STEP_059_workflow_engine_small_task.md), [068](steps/STEP_068_escalation_flow.md), [072](steps/STEP_072_delegate_subjobs.md) |
| [040](steps/STEP_040_http_api_v0.md) HTTP API v0 | [003](steps/STEP_003_http_api_design.md), [038](steps/STEP_038_agent_runtime_v0.md) | — | [042](steps/STEP_042_mvp_e2e_integration.md), [039](steps/STEP_039_resume_recovery.md), [044](steps/STEP_044_metrics_eval_runner.md), [063](steps/STEP_063_undo_and_commit_policy.md), [068](steps/STEP_068_escalation_flow.md), [090](steps/STEP_090_documentation.md) |
| [041](steps/STEP_041_default_agent_prompt.md) Default agent + prompt | [018](steps/STEP_018_layered_config.md), [031](steps/STEP_031_tool_registry.md), [032](steps/STEP_032_tools_operating_system.md), [033](steps/STEP_033_tools_search_git_read.md), [034](steps/STEP_034_tools_shell_run.md) | — | [042](steps/STEP_042_mvp_e2e_integration.md) |
| [042](steps/STEP_042_mvp_e2e_integration.md) Kết thúc A | [022](steps/STEP_022_adapter_openai_compatible.md), [040](steps/STEP_040_http_api_v0.md), [041](steps/STEP_041_default_agent_prompt.md) | — | [043](steps/STEP_043_security_test_suite.md), [045](steps/STEP_045_phase2_exit_m2.md) |
| [023](steps/STEP_023_adapter_anthropic.md) Adapter anthropic | [021](steps/STEP_021_provider_transport.md), [095](steps/STEP_095_plugin_loader_v0.md) | Step 042 | [094](steps/STEP_094_stage_b_exit.md), [045](steps/STEP_045_phase2_exit_m2.md), [086](steps/STEP_086_cost_cache_registry_calibration.md) |
| [024](steps/STEP_024_adapter_gemini.md) Adapter gemini | [021](steps/STEP_021_provider_transport.md), [095](steps/STEP_095_plugin_loader_v0.md) | Step 042 | [094](steps/STEP_094_stage_b_exit.md), [045](steps/STEP_045_phase2_exit_m2.md) |
| [046](steps/STEP_046_research_extension_trust.md) T9 extension + OQ-15 | — | — | [047](steps/STEP_047_plugin_loader.md), [094](steps/STEP_094_stage_b_exit.md) |
| [047](steps/STEP_047_plugin_loader.md) Plugin loader | [018](steps/STEP_018_layered_config.md), [031](steps/STEP_031_tool_registry.md), [046](steps/STEP_046_research_extension_trust.md), [095](steps/STEP_095_plugin_loader_v0.md) | Step 042 | [048](steps/STEP_048_tool_discovery.md), [050](steps/STEP_050_plugin_conformance.md), [051](steps/STEP_051_hook_bus.md), [052](steps/STEP_052_skills_system.md), [053](steps/STEP_053_tools_build_test.md), [054](steps/STEP_054_background_processes.md), [093](steps/STEP_093_delegate_single_level.md), [076](steps/STEP_076_team_registry_plugins.md), [094](steps/STEP_094_stage_b_exit.md), [049](steps/STEP_049_mcp_runtime.md), [055](steps/STEP_055_tools_package.md), [062](steps/STEP_062_code_intel.md), [080](steps/STEP_080_tools_web_fetch.md) |
| [048](steps/STEP_048_tool_discovery.md) Tool discovery | [002](steps/STEP_002_owner_decisions.md), [036](steps/STEP_036_context_manager_v0.md), [047](steps/STEP_047_plugin_loader.md) | Step 042 | [094](steps/STEP_094_stage_b_exit.md), [057](steps/STEP_057_phase3_exit_m3.md), [086](steps/STEP_086_cost_cache_registry_calibration.md) |
| [050](steps/STEP_050_plugin_conformance.md) Plugin conformance | [047](steps/STEP_047_plugin_loader.md) | Step 042 | [094](steps/STEP_094_stage_b_exit.md), [056](steps/STEP_056_external_plugin_sample_guide.md), [057](steps/STEP_057_phase3_exit_m3.md), [080](steps/STEP_080_tools_web_fetch.md), [081](steps/STEP_081_tools_database_mcp.md), [082](steps/STEP_082_tools_browser.md) |
| [051](steps/STEP_051_hook_bus.md) Hook Bus | [038](steps/STEP_038_agent_runtime_v0.md), [047](steps/STEP_047_plugin_loader.md) | Step 042 | [094](steps/STEP_094_stage_b_exit.md), [057](steps/STEP_057_phase3_exit_m3.md) |
| [052](steps/STEP_052_skills_system.md) Skills system | [036](steps/STEP_036_context_manager_v0.md), [047](steps/STEP_047_plugin_loader.md) | Step 042 | [076](steps/STEP_076_team_registry_plugins.md), [094](steps/STEP_094_stage_b_exit.md), [057](steps/STEP_057_phase3_exit_m3.md), [070](steps/STEP_070_skill_library_v1.md) |
| [053](steps/STEP_053_tools_build_test.md) Tools build_test | [034](steps/STEP_034_tools_shell_run.md), [047](steps/STEP_047_plugin_loader.md) | Step 042 | [094](steps/STEP_094_stage_b_exit.md), [057](steps/STEP_057_phase3_exit_m3.md), [065](steps/STEP_065_baseline_regression_gates.md), [067](steps/STEP_067_test_selection.md) |
| [054](steps/STEP_054_background_processes.md) Process nền | [028](steps/STEP_028_process_runner_windows.md), [034](steps/STEP_034_tools_shell_run.md), [038](steps/STEP_038_agent_runtime_v0.md), [047](steps/STEP_047_plugin_loader.md) | Step 042 | [094](steps/STEP_094_stage_b_exit.md), [057](steps/STEP_057_phase3_exit_m3.md), [082](steps/STEP_082_tools_browser.md) |
| [093](steps/STEP_093_delegate_single_level.md) Delegate một cấp | [037](steps/STEP_037_agent_core_v0.md), [038](steps/STEP_038_agent_runtime_v0.md), [047](steps/STEP_047_plugin_loader.md) | Step 042 | [076](steps/STEP_076_team_registry_plugins.md), [094](steps/STEP_094_stage_b_exit.md), [072](steps/STEP_072_delegate_subjobs.md) |
| [076](steps/STEP_076_team_registry_plugins.md) Team registry | [047](steps/STEP_047_plugin_loader.md), [052](steps/STEP_052_skills_system.md), [093](steps/STEP_093_delegate_single_level.md) | Step 042 | [094](steps/STEP_094_stage_b_exit.md), [077](steps/STEP_077_pm_agent_orchestration.md), [078](steps/STEP_078_workflow_large_project.md), [079](steps/STEP_079_model_routing.md) |
| [094](steps/STEP_094_stage_b_exit.md) Kết thúc B | [023](steps/STEP_023_adapter_anthropic.md), [024](steps/STEP_024_adapter_gemini.md), [046](steps/STEP_046_research_extension_trust.md), [047](steps/STEP_047_plugin_loader.md), [048](steps/STEP_048_tool_discovery.md), [050](steps/STEP_050_plugin_conformance.md), [051](steps/STEP_051_hook_bus.md), [052](steps/STEP_052_skills_system.md), [053](steps/STEP_053_tools_build_test.md), [054](steps/STEP_054_background_processes.md), [076](steps/STEP_076_team_registry_plugins.md), [093](steps/STEP_093_delegate_single_level.md) | Step 042 | — |
| [007](steps/STEP_007_research_security_windows.md) T6 bảo mật Windows | [002](steps/STEP_002_owner_decisions.md) | — | [030](steps/STEP_030_permission_gate.md), [043](steps/STEP_043_security_test_suite.md), [013](steps/STEP_013_phase1_exit_review.md), [087](steps/STEP_087_sandbox_windows.md) |
| [030](steps/STEP_030_permission_gate.md) Permission Gate | [002](steps/STEP_002_owner_decisions.md), [007](steps/STEP_007_research_security_windows.md), [016](steps/STEP_016_contracts_as_code.md), [018](steps/STEP_018_layered_config.md), [092](steps/STEP_092_guard_minimal.md) | Step 094 | [043](steps/STEP_043_security_test_suite.md), [035](steps/STEP_035_evaluation_engine_v0.md), [055](steps/STEP_055_tools_package.md), [063](steps/STEP_063_undo_and_commit_policy.md), [072](steps/STEP_072_delegate_subjobs.md), [080](steps/STEP_080_tools_web_fetch.md), [081](steps/STEP_081_tools_database_mcp.md), [082](steps/STEP_082_tools_browser.md) |
| [039](steps/STEP_039_resume_recovery.md) Resume | [019](steps/STEP_019_session_store.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [038](steps/STEP_038_agent_runtime_v0.md), [040](steps/STEP_040_http_api_v0.md) | Step 094 | [043](steps/STEP_043_security_test_suite.md), [045](steps/STEP_045_phase2_exit_m2.md), [072](steps/STEP_072_delegate_subjobs.md), [073](steps/STEP_073_worktree_lifecycle.md) |
| [043](steps/STEP_043_security_test_suite.md) Kết thúc C | [007](steps/STEP_007_research_security_windows.md), [030](steps/STEP_030_permission_gate.md), [039](steps/STEP_039_resume_recovery.md), [042](steps/STEP_042_mvp_e2e_integration.md) | Step 094 | [045](steps/STEP_045_phase2_exit_m2.md), [087](steps/STEP_087_sandbox_windows.md) |
| [005](steps/STEP_005_research_tool_interface_edit.md) T3 tool & edit format | — | — | [010](steps/STEP_010_contracts_v1_config_format.md), [013](steps/STEP_013_phase1_exit_review.md), [025](steps/STEP_025_text_tool_calling.md), [061](steps/STEP_061_edit_format_final.md) |
| [008](steps/STEP_008_research_provider_tool_calling.md) T7 provider & tool calling | [002](steps/STEP_002_owner_decisions.md) | — | [012](steps/STEP_012_baseline_and_thresholds.md), [013](steps/STEP_013_phase1_exit_review.md), [025](steps/STEP_025_text_tool_calling.md) |
| [009](steps/STEP_009_research_evaluation_method.md) T2 phương pháp eval | — | — | [011](steps/STEP_011_eval_v0_dataset.md), [012](steps/STEP_012_baseline_and_thresholds.md), [013](steps/STEP_013_phase1_exit_review.md), [044](steps/STEP_044_metrics_eval_runner.md), [085](steps/STEP_085_terminal_bench.md) |
| [010](steps/STEP_010_contracts_v1_config_format.md) Contracts v1 | [002](steps/STEP_002_owner_decisions.md), [003](steps/STEP_003_http_api_design.md), [004](steps/STEP_004_research_agent_loop_state.md), [005](steps/STEP_005_research_tool_interface_edit.md) | Step 043 | [013](steps/STEP_013_phase1_exit_review.md) |
| [011](steps/STEP_011_eval_v0_dataset.md) Eval v0 dataset | [002](steps/STEP_002_owner_decisions.md), [009](steps/STEP_009_research_evaluation_method.md) | Step 043 | [012](steps/STEP_012_baseline_and_thresholds.md), [013](steps/STEP_013_phase1_exit_review.md), [044](steps/STEP_044_metrics_eval_runner.md), [084](steps/STEP_084_eval_v1.md) |
| [012](steps/STEP_012_baseline_and_thresholds.md) Baseline + ngưỡng | [002](steps/STEP_002_owner_decisions.md), [008](steps/STEP_008_research_provider_tool_calling.md), [009](steps/STEP_009_research_evaluation_method.md), [011](steps/STEP_011_eval_v0_dataset.md) | Step 043 | [013](steps/STEP_013_phase1_exit_review.md), [045](steps/STEP_045_phase2_exit_m2.md) |
| [013](steps/STEP_013_phase1_exit_review.md) Tài liệu v1 (M1) | [001](steps/STEP_001_docs_reconciliation.md), [002](steps/STEP_002_owner_decisions.md), [003](steps/STEP_003_http_api_design.md), [004](steps/STEP_004_research_agent_loop_state.md), [005](steps/STEP_005_research_tool_interface_edit.md), [007](steps/STEP_007_research_security_windows.md), [008](steps/STEP_008_research_provider_tool_calling.md), [009](steps/STEP_009_research_evaluation_method.md), [010](steps/STEP_010_contracts_v1_config_format.md), [011](steps/STEP_011_eval_v0_dataset.md), [012](steps/STEP_012_baseline_and_thresholds.md) | Step 043 | [045](steps/STEP_045_phase2_exit_m2.md) |
| [025](steps/STEP_025_text_tool_calling.md) Text tool calling | [005](steps/STEP_005_research_tool_interface_edit.md), [008](steps/STEP_008_research_provider_tool_calling.md), [022](steps/STEP_022_adapter_openai_compatible.md) | Step 043 | [045](steps/STEP_045_phase2_exit_m2.md) |
| [035](steps/STEP_035_evaluation_engine_v0.md) Evaluation v0 | [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [028](steps/STEP_028_process_runner_windows.md), [029](steps/STEP_029_workspace_path_checkpoint.md), [030](steps/STEP_030_permission_gate.md), [037](steps/STEP_037_agent_core_v0.md) | Step 043 | [045](steps/STEP_045_phase2_exit_m2.md), [059](steps/STEP_059_workflow_engine_small_task.md), [065](steps/STEP_065_baseline_regression_gates.md), [066](steps/STEP_066_failure_memory_no_progress.md), [069](steps/STEP_069_review_gate.md), [075](steps/STEP_075_merge_integration_gate.md) |
| [044](steps/STEP_044_metrics_eval_runner.md) Metrics + eval runner | [009](steps/STEP_009_research_evaluation_method.md), [011](steps/STEP_011_eval_v0_dataset.md), [019](steps/STEP_019_session_store.md), [040](steps/STEP_040_http_api_v0.md) | Step 043 | [045](steps/STEP_045_phase2_exit_m2.md), [057](steps/STEP_057_phase3_exit_m3.md), [060](steps/STEP_060_context_compaction.md), [061](steps/STEP_061_edit_format_final.md), [064](steps/STEP_064_phase4_exit_m4.md), [070](steps/STEP_070_skill_library_v1.md), [071](steps/STEP_071_phase5_exit_m5.md), [083](steps/STEP_083_phase6_exit_m6.md), [084](steps/STEP_084_eval_v1.md) |
| [045](steps/STEP_045_phase2_exit_m2.md) Kết thúc D (M2) | [012](steps/STEP_012_baseline_and_thresholds.md), [013](steps/STEP_013_phase1_exit_review.md), [015](steps/STEP_015_ci_and_checks.md), [023](steps/STEP_023_adapter_anthropic.md), [024](steps/STEP_024_adapter_gemini.md), [025](steps/STEP_025_text_tool_calling.md), [035](steps/STEP_035_evaluation_engine_v0.md), [039](steps/STEP_039_resume_recovery.md), [042](steps/STEP_042_mvp_e2e_integration.md), [043](steps/STEP_043_security_test_suite.md), [044](steps/STEP_044_metrics_eval_runner.md) | Step 043 | — |
| [006](steps/STEP_006_research_context_large_repo.md) T4 context & repo lớn | [002](steps/STEP_002_owner_decisions.md) | — | [060](steps/STEP_060_context_compaction.md), [062](steps/STEP_062_code_intel.md) |
| [049](steps/STEP_049_mcp_runtime.md) MCP runtime | [017](steps/STEP_017_secrets_redaction_logging.md), [028](steps/STEP_028_process_runner_windows.md), [047](steps/STEP_047_plugin_loader.md) | Step 045 | [056](steps/STEP_056_external_plugin_sample_guide.md), [081](steps/STEP_081_tools_database_mcp.md), [082](steps/STEP_082_tools_browser.md) |
| [055](steps/STEP_055_tools_package.md) Tools package | [030](steps/STEP_030_permission_gate.md), [034](steps/STEP_034_tools_shell_run.md), [047](steps/STEP_047_plugin_loader.md) | Step 045 | [057](steps/STEP_057_phase3_exit_m3.md) |
| [056](steps/STEP_056_external_plugin_sample_guide.md) Plugin C# mẫu + guide | [049](steps/STEP_049_mcp_runtime.md), [050](steps/STEP_050_plugin_conformance.md) | Step 045 | [057](steps/STEP_057_phase3_exit_m3.md), [090](steps/STEP_090_documentation.md) |
| [057](steps/STEP_057_phase3_exit_m3.md) Mốc P3 (M3) | [044](steps/STEP_044_metrics_eval_runner.md), [048](steps/STEP_048_tool_discovery.md), [050](steps/STEP_050_plugin_conformance.md), [051](steps/STEP_051_hook_bus.md), [052](steps/STEP_052_skills_system.md), [053](steps/STEP_053_tools_build_test.md), [054](steps/STEP_054_background_processes.md), [055](steps/STEP_055_tools_package.md), [056](steps/STEP_056_external_plugin_sample_guide.md) | Step 045 | — |
| [058](steps/STEP_058_planning_artifacts.md) Planning artifacts | [016](steps/STEP_016_contracts_as_code.md), [019](steps/STEP_019_session_store.md), [031](steps/STEP_031_tool_registry.md) | Step 057 | [059](steps/STEP_059_workflow_engine_small_task.md), [074](steps/STEP_074_parallel_scheduler.md) |
| [059](steps/STEP_059_workflow_engine_small_task.md) Workflow small_task | [035](steps/STEP_035_evaluation_engine_v0.md), [038](steps/STEP_038_agent_runtime_v0.md), [058](steps/STEP_058_planning_artifacts.md) | Step 057 | [064](steps/STEP_064_phase4_exit_m4.md), [068](steps/STEP_068_escalation_flow.md), [077](steps/STEP_077_pm_agent_orchestration.md), [078](steps/STEP_078_workflow_large_project.md) |
| [060](steps/STEP_060_context_compaction.md) Context compaction | [006](steps/STEP_006_research_context_large_repo.md), [026](steps/STEP_026_model_registry.md), [036](steps/STEP_036_context_manager_v0.md), [044](steps/STEP_044_metrics_eval_runner.md) | Step 057 | [064](steps/STEP_064_phase4_exit_m4.md) |
| [061](steps/STEP_061_edit_format_final.md) Chốt định dạng edit | [005](steps/STEP_005_research_tool_interface_edit.md), [032](steps/STEP_032_tools_operating_system.md), [044](steps/STEP_044_metrics_eval_runner.md) | Step 057 | [064](steps/STEP_064_phase4_exit_m4.md) |
| [062](steps/STEP_062_code_intel.md) code_intel | [006](steps/STEP_006_research_context_large_repo.md), [031](steps/STEP_031_tool_registry.md), [047](steps/STEP_047_plugin_loader.md) | Step 057 | [064](steps/STEP_064_phase4_exit_m4.md), [067](steps/STEP_067_test_selection.md) |
| [063](steps/STEP_063_undo_and_commit_policy.md) Undo + commit policy | [029](steps/STEP_029_workspace_path_checkpoint.md), [030](steps/STEP_030_permission_gate.md), [033](steps/STEP_033_tools_search_git_read.md), [040](steps/STEP_040_http_api_v0.md) | Step 057 | [064](steps/STEP_064_phase4_exit_m4.md) |
| [064](steps/STEP_064_phase4_exit_m4.md) Mốc P4 (M4) | [044](steps/STEP_044_metrics_eval_runner.md), [059](steps/STEP_059_workflow_engine_small_task.md), [060](steps/STEP_060_context_compaction.md), [061](steps/STEP_061_edit_format_final.md), [062](steps/STEP_062_code_intel.md), [063](steps/STEP_063_undo_and_commit_policy.md) | Step 057 | — |
| [065](steps/STEP_065_baseline_regression_gates.md) Baseline + regression | [035](steps/STEP_035_evaluation_engine_v0.md), [053](steps/STEP_053_tools_build_test.md) | Step 064 | [066](steps/STEP_066_failure_memory_no_progress.md), [067](steps/STEP_067_test_selection.md), [071](steps/STEP_071_phase5_exit_m5.md) |
| [066](steps/STEP_066_failure_memory_no_progress.md) Failure memory + no_progress | [035](steps/STEP_035_evaluation_engine_v0.md), [036](steps/STEP_036_context_manager_v0.md), [037](steps/STEP_037_agent_core_v0.md), [065](steps/STEP_065_baseline_regression_gates.md) | Step 064 | [068](steps/STEP_068_escalation_flow.md), [071](steps/STEP_071_phase5_exit_m5.md), [078](steps/STEP_078_workflow_large_project.md), [088](steps/STEP_088_long_term_memory.md) |
| [067](steps/STEP_067_test_selection.md) Test selection | [053](steps/STEP_053_tools_build_test.md), [062](steps/STEP_062_code_intel.md), [065](steps/STEP_065_baseline_regression_gates.md) | Step 064 | [071](steps/STEP_071_phase5_exit_m5.md) |
| [068](steps/STEP_068_escalation_flow.md) Escalation flow | [038](steps/STEP_038_agent_runtime_v0.md), [040](steps/STEP_040_http_api_v0.md), [059](steps/STEP_059_workflow_engine_small_task.md), [066](steps/STEP_066_failure_memory_no_progress.md) | Step 064 | [071](steps/STEP_071_phase5_exit_m5.md), [078](steps/STEP_078_workflow_large_project.md) |
| [069](steps/STEP_069_review_gate.md) Review gate | [026](steps/STEP_026_model_registry.md), [035](steps/STEP_035_evaluation_engine_v0.md), [037](steps/STEP_037_agent_core_v0.md) | Step 064 | [071](steps/STEP_071_phase5_exit_m5.md) |
| [070](steps/STEP_070_skill_library_v1.md) Skill library v1 | [044](steps/STEP_044_metrics_eval_runner.md), [052](steps/STEP_052_skills_system.md) | Step 064 | [071](steps/STEP_071_phase5_exit_m5.md) |
| [071](steps/STEP_071_phase5_exit_m5.md) Mốc P5 (M5) | [044](steps/STEP_044_metrics_eval_runner.md), [065](steps/STEP_065_baseline_regression_gates.md), [066](steps/STEP_066_failure_memory_no_progress.md), [067](steps/STEP_067_test_selection.md), [068](steps/STEP_068_escalation_flow.md), [069](steps/STEP_069_review_gate.md), [070](steps/STEP_070_skill_library_v1.md) | Step 064 | — |
| [072](steps/STEP_072_delegate_subjobs.md) delegate + job con | [016](steps/STEP_016_contracts_as_code.md), [027](steps/STEP_027_budget_manager.md), [030](steps/STEP_030_permission_gate.md), [037](steps/STEP_037_agent_core_v0.md), [038](steps/STEP_038_agent_runtime_v0.md), [039](steps/STEP_039_resume_recovery.md), [093](steps/STEP_093_delegate_single_level.md) | Step 071 | [073](steps/STEP_073_worktree_lifecycle.md), [074](steps/STEP_074_parallel_scheduler.md) |
| [073](steps/STEP_073_worktree_lifecycle.md) Worktree | [029](steps/STEP_029_workspace_path_checkpoint.md), [039](steps/STEP_039_resume_recovery.md), [072](steps/STEP_072_delegate_subjobs.md) | Step 071 | [074](steps/STEP_074_parallel_scheduler.md), [075](steps/STEP_075_merge_integration_gate.md) |
| [074](steps/STEP_074_parallel_scheduler.md) Scheduler song song | [058](steps/STEP_058_planning_artifacts.md), [072](steps/STEP_072_delegate_subjobs.md), [073](steps/STEP_073_worktree_lifecycle.md) | Step 071 | [075](steps/STEP_075_merge_integration_gate.md) |
| [075](steps/STEP_075_merge_integration_gate.md) Merge + integration gate | [035](steps/STEP_035_evaluation_engine_v0.md), [073](steps/STEP_073_worktree_lifecycle.md), [074](steps/STEP_074_parallel_scheduler.md) | Step 071 | [078](steps/STEP_078_workflow_large_project.md), [083](steps/STEP_083_phase6_exit_m6.md) |
| [077](steps/STEP_077_pm_agent_orchestration.md) PM agent | [026](steps/STEP_026_model_registry.md), [059](steps/STEP_059_workflow_engine_small_task.md), [076](steps/STEP_076_team_registry_plugins.md) | Step 071 | [078](steps/STEP_078_workflow_large_project.md), [079](steps/STEP_079_model_routing.md) |
| [078](steps/STEP_078_workflow_large_project.md) Workflow large_project | [059](steps/STEP_059_workflow_engine_small_task.md), [066](steps/STEP_066_failure_memory_no_progress.md), [068](steps/STEP_068_escalation_flow.md), [075](steps/STEP_075_merge_integration_gate.md), [076](steps/STEP_076_team_registry_plugins.md), [077](steps/STEP_077_pm_agent_orchestration.md) | Step 071 | [083](steps/STEP_083_phase6_exit_m6.md), [090](steps/STEP_090_documentation.md) |
| [079](steps/STEP_079_model_routing.md) Model routing | [026](steps/STEP_026_model_registry.md), [076](steps/STEP_076_team_registry_plugins.md), [077](steps/STEP_077_pm_agent_orchestration.md) | Step 071 | [083](steps/STEP_083_phase6_exit_m6.md) |
| [080](steps/STEP_080_tools_web_fetch.md) Tools web | [030](steps/STEP_030_permission_gate.md), [036](steps/STEP_036_context_manager_v0.md), [047](steps/STEP_047_plugin_loader.md), [050](steps/STEP_050_plugin_conformance.md) | Step 071 | — |
| [081](steps/STEP_081_tools_database_mcp.md) Tools database | [030](steps/STEP_030_permission_gate.md), [049](steps/STEP_049_mcp_runtime.md), [050](steps/STEP_050_plugin_conformance.md) | Step 071 | — |
| [082](steps/STEP_082_tools_browser.md) Tools browser | [030](steps/STEP_030_permission_gate.md), [049](steps/STEP_049_mcp_runtime.md), [050](steps/STEP_050_plugin_conformance.md), [054](steps/STEP_054_background_processes.md) | Step 071 | — |
| [083](steps/STEP_083_phase6_exit_m6.md) Mốc P6 (M6) | [044](steps/STEP_044_metrics_eval_runner.md), [075](steps/STEP_075_merge_integration_gate.md), [078](steps/STEP_078_workflow_large_project.md), [079](steps/STEP_079_model_routing.md) | Step 071 | — |
| [084](steps/STEP_084_eval_v1.md) Eval v1 | [011](steps/STEP_011_eval_v0_dataset.md), [044](steps/STEP_044_metrics_eval_runner.md) | Step 083 | [085](steps/STEP_085_terminal_bench.md), [086](steps/STEP_086_cost_cache_registry_calibration.md), [088](steps/STEP_088_long_term_memory.md), [089](steps/STEP_089_core_language_decision.md), [091](steps/STEP_091_release_v1_m7.md) |
| [085](steps/STEP_085_terminal_bench.md) Terminal-Bench 2.0 | [009](steps/STEP_009_research_evaluation_method.md), [084](steps/STEP_084_eval_v1.md) | Step 083 | — |
| [086](steps/STEP_086_cost_cache_registry_calibration.md) Cache, chi phí, registry | [023](steps/STEP_023_adapter_anthropic.md), [026](steps/STEP_026_model_registry.md), [048](steps/STEP_048_tool_discovery.md), [084](steps/STEP_084_eval_v1.md) | Step 083 | [089](steps/STEP_089_core_language_decision.md), [091](steps/STEP_091_release_v1_m7.md) |
| [087](steps/STEP_087_sandbox_windows.md) Sandbox Windows | [007](steps/STEP_007_research_security_windows.md), [028](steps/STEP_028_process_runner_windows.md), [043](steps/STEP_043_security_test_suite.md) | Step 083 | — |
| [088](steps/STEP_088_long_term_memory.md) Long-term memory | [036](steps/STEP_036_context_manager_v0.md), [066](steps/STEP_066_failure_memory_no_progress.md), [084](steps/STEP_084_eval_v1.md) | Step 083 | — |
| [089](steps/STEP_089_core_language_decision.md) OQ-20 ngôn ngữ lõi | [084](steps/STEP_084_eval_v1.md), [086](steps/STEP_086_cost_cache_registry_calibration.md) | Step 083 | [091](steps/STEP_091_release_v1_m7.md) |
| [090](steps/STEP_090_documentation.md) Documentation | [015](steps/STEP_015_ci_and_checks.md), [040](steps/STEP_040_http_api_v0.md), [056](steps/STEP_056_external_plugin_sample_guide.md), [078](steps/STEP_078_workflow_large_project.md) | Step 083 | [091](steps/STEP_091_release_v1_m7.md) |
| [091](steps/STEP_091_release_v1_m7.md) Release v1.0 (M7) | [084](steps/STEP_084_eval_v1.md), [086](steps/STEP_086_cost_cache_registry_calibration.md), [089](steps/STEP_089_core_language_decision.md), [090](steps/STEP_090_documentation.md) | Step 083 | — |
