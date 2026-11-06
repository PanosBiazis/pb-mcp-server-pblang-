# Συμφιλίωση με το ενσωματωμένο αντίγραφο της pblang (6 Νοεμβρίου 2026)

Από την pblang 1.3.0 το pbAI και ο pb-mcp-server δεν είναι πια ενσωματωμένα στην pblang. Πριν από την αφαίρεση, κάθε αρχείο του ενσωματωμένου αντιγράφου συγκρίθηκε με αυτό το αποθετήριο.

- **Κανόνας:** βάση συγχώνευσης = το πιο πρόσφατο κοινό blob στα δύο ιστορικά. Αν άλλαξε μόνο η μία πλευρά, κρατήθηκε αυτή. Αν άλλαξαν και οι δύο, έγινε `git merge-file`· όπου υπήρχε σύγκρουση ή δεν υπήρχε κοινή βάση, **κρατήθηκε η έκδοση αυτού του αποθετηρίου** και η εκδοχή της pblang παραμένει ανακτήσιμη.
- **Ανάκτηση της εκδοχής της pblang:** στο αποθετήριο pblang, `git show embedded-pbai-mcp-final:<διαδρομή>` (το tag δείχνει το τελευταίο commit με το ενσωματωμένο αντίγραφο).

## m_mcp

| Ενέργεια | Αρχείο pblang | Αρχείο εδώ |
|---|---|---|
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/main.sapp` | `main.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/README.md` | `README.md` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/agent_tools.sapp` | `src/agent_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/app_tools.sapp` | `src/app_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/catalog.sapp` | `src/catalog.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/chart_tools.sapp` | `src/chart_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/codebase_tools.sapp` | `src/codebase_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/code_index_tools.sapp` | `src/code_index_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/completion_tools.sapp` | `src/completion_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/consensus_tools.sapp` | `src/consensus_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/context_tools.sapp` | `src/context_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/convert_tools.sapp` | `src/convert_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/core_tools.sapp` | `src/core_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/debug_tools.sapp` | `src/debug_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/file_tools.sapp` | `src/file_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/git_tools.sapp` | `src/git_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/history_tools.sapp` | `src/history_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/ide_tools.sapp` | `src/ide_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/log_tools.sapp` | `src/log_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/mcp_tools.sapp` | `src/mcp_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/media_tools.sapp` | `src/media_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/ml_tools.sapp` | `src/ml_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/net_iot_tools.sapp` | `src/net_iot_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/project_tools.sapp` | `src/project_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/protect_tools.sapp` | `src/protect_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/quantum_tools.sapp` | `src/quantum_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/re_tools.sapp` | `src/re_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/review_tools.sapp` | `src/review_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/router.sapp` | `src/router.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/sandbox_tools.sapp` | `src/sandbox_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/security.sapp` | `src/security.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/server.sapp` | `src/server.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/system_tools.sapp` | `src/system_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/terminal_tools.sapp` | `src/terminal_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/text_tools.sapp` | `src/text_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/wait_tools.sapp` | `src/wait_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/web_tools.sapp` | `src/web_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/src/workspace_tools.sapp` | `src/workspace_tools.sapp` |
| CONFLICT | `editors/ide/tools/mcpservers/pb-mcp-server/tests/semantics/pb_mcp_port_test.sapp` | `tests/semantics/pb_mcp_port_test.sapp` |
| KEEP_EXT | `editors/ide/tools/mcpservers/pb-mcp-server/src/e8_leech_v38_tools.sapp` | `src/e8_leech_v38_tools.sapp` |
| KEEP_EXT | `editors/ide/tools/mcpservers/pb-mcp-server/src/llm_cognition_tools.sapp` | `src/llm_cognition_tools.sapp` |
| KEEP_EXT | `editors/ide/tools/mcpservers/pb-mcp-server/src/runtime_tools.sapp` | `src/runtime_tools.sapp` |
| KEEP_EXT | `editors/ide/tools/mcpservers/pb-mcp-server/src/shell_tools.sapp` | `src/shell_tools.sapp` |
| KEEP_EXT | `editors/ide/tools/mcpservers/pb-mcp-server/src/thinking_tools.sapp` | `src/thinking_tools.sapp` |
| KEEP_EXT (catalog/router parity) | `editors/ide/tools/mcpservers/pb-mcp-server/src/ai_tools.sapp` | `src/ai_tools.sapp` |
| KEEP_EXT (catalog/router parity) | `editors/ide/tools/mcpservers/pb-mcp-server/src/algorithm_tools.sapp` | `src/algorithm_tools.sapp` |
| KEEP_EXT (catalog/router parity) | `editors/ide/tools/mcpservers/pb-mcp-server/src/generated_catalog.sapp` | `src/generated_catalog.sapp` |
| KEEP_EXT (catalog/router parity) | `editors/ide/tools/mcpservers/pb-mcp-server/src/watcher_tools.sapp` | `src/watcher_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/agent_coordination_tools.sapp` | `src/agent_coordination_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/agent_knowledge.sapp` | `src/agent_knowledge.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/agent_memory.sapp` | `src/agent_memory.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/app_access.sapp` | `src/app_access.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/biological_living_brain_and_ontogenetic_tools.sapp` | `src/biological_living_brain_and_ontogenetic_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/browser_image.sapp` | `src/browser_image.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/browser_inspection.sapp` | `src/browser_inspection.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/browser_protocol.sapp` | `src/browser_protocol.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/browser_response_implementation.sapp` | `src/browser_response_implementation.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/browser_session.sapp` | `src/browser_session.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/browser_visit.sapp` | `src/browser_visit.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/catalog_changes.sapp` | `src/catalog_changes.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/catalog_snapshot_tools.sapp` | `src/catalog_snapshot_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/category_subcategory_submodel_swarm_v15_tools.sapp` | `src/category_subcategory_submodel_swarm_v15_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/client_acceptance.sapp` | `src/client_acceptance.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/client_acceptance_tools.sapp` | `src/client_acceptance_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/compiler_verification_and_transpiler_tools.sapp` | `src/compiler_verification_and_transpiler_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/connectivity_live.sapp` | `src/connectivity_live.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/content_signal_tools.sapp` | `src/content_signal_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/council_memory_and_ide_copilot_tools.sapp` | `src/council_memory_and_ide_copilot_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/cron_audit_tools.sapp` | `src/cron_audit_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/data_tools.sapp` | `src/data_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/dependency_audit.sapp` | `src/dependency_audit.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/desktop_enrollment_gtk.sapp` | `src/desktop_enrollment_gtk.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/desktop_operator_gtk.sapp` | `src/desktop_operator_gtk.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/desktop_operator.sapp` | `src/desktop_operator.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/desktop_stream.sapp` | `src/desktop_stream.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/desktop_target.sapp` | `src/desktop_target.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/desktop_text_target.sapp` | `src/desktop_text_target.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/desktop_trust.sapp` | `src/desktop_trust.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/desktop_worker.sapp` | `src/desktop_worker.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/documentation_protocol.sapp` | `src/documentation_protocol.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/documentation_tools.sapp` | `src/documentation_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/dual_readiness.sapp` | `src/dual_readiness.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/firewall_tools.sapp` | `src/firewall_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/functional_registry.sapp` | `src/functional_registry.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/graph_jacobi_760_tools.sapp` | `src/graph_jacobi_760_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/hierarchical_multimodel_orchestrator_v15_tools.sapp` | `src/hierarchical_multimodel_orchestrator_v15_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/holo_524k_theorem_tools.sapp` | `src/holo_524k_theorem_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/http_executor.sapp` | `src/http_executor.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/http_worker_auth.sapp` | `src/http_worker_auth.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/http_worker_core.sapp` | `src/http_worker_core.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/http_worker_runtime_recovery.sapp` | `src/http_worker_runtime_recovery.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/http_worker.sapp` | `src/http_worker.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/http_worker_shard_runtime.sapp` | `src/http_worker_shard_runtime.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/hybrid_multi_paradigm_and_ideal_nn_training_tools.sapp` | `src/hybrid_multi_paradigm_and_ideal_nn_training_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/hyper_speed_reason_tools.sapp` | `src/hyper_speed_reason_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/identity_tools.sapp` | `src/identity_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/integrity_tools.sapp` | `src/integrity_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/knowledge_compute_tools.sapp` | `src/knowledge_compute_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/malware_scan_tools.sapp` | `src/malware_scan_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/mcp_2026_streaming_rollback_and_search_tools.sapp` | `src/mcp_2026_streaming_rollback_and_search_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/mcp_protocol.sapp` | `src/mcp_protocol.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/n8n_protocol.sapp` | `src/n8n_protocol.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/network_anomaly_tools.sapp` | `src/network_anomaly_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/offline_distance.sapp` | `src/offline_distance.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/offline_frequency.sapp` | `src/offline_frequency.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/offline_line_analysis.sapp` | `src/offline_line_analysis.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/offline_protocol.sapp` | `src/offline_protocol.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/offline_similarity.sapp` | `src/offline_similarity.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/offline_structure.sapp` | `src/offline_structure.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/offline_text_tools.sapp` | `src/offline_text_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/omnimodal_codegen_and_benchmark_tools.sapp` | `src/omnimodal_codegen_and_benchmark_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/omni_world_synth_tools.sapp` | `src/omni_world_synth_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/pbremote_desktop_bridge.sapp` | `src/pbremote_desktop_bridge.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/polymath_domain_and_device_matrix_tools.sapp` | `src/polymath_domain_and_device_matrix_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/process_anomaly_tools.sapp` | `src/process_anomaly_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/project_architect_cegis_and_concolic_tools.sapp` | `src/project_architect_cegis_and_concolic_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/protocol_worker_and_pbide_tools.sapp` | `src/protocol_worker_and_pbide_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/quad_ecosystem_and_neuro_symbolic_v14_tools.sapp` | `src/quad_ecosystem_and_neuro_symbolic_v14_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/quarantine_tools.sapp` | `src/quarantine_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/release_inputs.sapp` | `src/release_inputs.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/rootkit_check_tools.sapp` | `src/rootkit_check_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/sandbox_exec.sapp` | `src/sandbox_exec.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/sandbox_network.sapp` | `src/sandbox_network.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/search_tools.sapp` | `src/search_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/security_tools.sapp` | `src/security_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/self_play_pareto_and_pqc_sovereign_v14_tools.sapp` | `src/self_play_pareto_and_pqc_sovereign_v14_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/sensory_tools.sapp` | `src/sensory_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/service_projection_implementation.sapp` | `src/service_projection_implementation.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/services_protocol.sapp` | `src/services_protocol.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/skill_catalog.sapp` | `src/skill_catalog.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/smart_idle_model_and_moe_governor_tools.sapp` | `src/smart_idle_model_and_moe_governor_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/sqlite_tools.sapp` | `src/sqlite_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/ssh_key_audit_tools.sapp` | `src/ssh_key_audit_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/system_resource_and_hardware_telemetry_tools.sapp` | `src/system_resource_and_hardware_telemetry_tools.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/table_order.sapp` | `src/table_order.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/vector_search.sapp` | `src/vector_search.sapp` |
| NOBASE | `editors/ide/tools/mcpservers/pb-mcp-server/src/zero_hallucination_and_sovereign_runtime_tools.sapp` | `src/zero_hallucination_and_sovereign_runtime_tools.sapp` |

Επιπλέον μεταφέρθηκαν αρχεία που υπήρχαν μόνο στην pblang (βλ. commit). Τα αρχεία `target/` (cache build) δεν μεταφέρθηκαν.
