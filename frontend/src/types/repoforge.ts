export interface AstNodeInfo {
  id: string;
  label: string;
  module: string;
  kind: "module" | "class" | "function" | "cli_flag" | "config_field" | "stub";
  line: number;
  complexity: number;
  unused_or_disconnected: boolean;
}

export interface AstEdgeInfo {
  source: string;
  target: string;
  relation: "imports" | "calls" | "defines" | "missing_link";
}

export interface BehavioralProbeResult {
  command_or_call: string;
  expected_behavior: string;
  observed_baseline: string;
  exit_code: number;
  proves_gap: boolean;
}

export interface CapabilityGap {
  gap_id: string;
  title: string;
  category:
    | "missing_composition"
    | "inconsistent_api"
    | "missing_config_wiring"
    | "incomplete_functionality"
    | "safe_extension";
  target_file: string;
  target_symbol: string;
  evidence_reason: string;
  ast_signal: string;
  bm25_relevance: number;
  novelty_score: number;
  feasibility_score: number;
  diversity_axis: string;
  probe: BehavioralProbeResult;
}

export interface RepoCatalogItem {
  repo_id: string;
  name: string;
  repo_url: string;
  release_tag: string;
  base_commit: string;
  language: string;
  test_runner: string;
  live_executable: boolean;
  tagline: string;
}

export interface RepoInspectionResult {
  repo_id: string;
  repo_name: string;
  repo_url: string;
  release_tag: string;
  base_commit: string;
  language: string;
  test_runner: string;
  live_executable: boolean;
  source_type: string;
  root_path: string;
  tree_hash: string;
  cache_hit: boolean;
  cache_saved_ms: number;
  python_files: string[];
  test_files: string[];
  baseline_tests_passed: number;
  baseline_tests_failed: number;
  baseline_duration_ms: number;
  ast_nodes: AstNodeInfo[];
  ast_edges: AstEdgeInfo[];
  discovered_gaps: CapabilityGap[];
  mode_used: string;
}

export interface RequirementItem {
  req_id: string;
  description: string;
  kind: "functional" | "invariant" | "error_handling" | "regression_guard";
  test_function: string;
  traced: boolean;
}

export interface SpecGraphContract {
  task_id: string;
  gap_id: string;
  title: string;
  problem_statement: string;
  instruction_md: string;
  requirements: RequirementItem[];
  traceability_pct: number;
  independent_test_code: string;
  fail_to_pass: string[];
  pass_to_pass: string[];
  baseline_nop_reward: number;
  baseline_test_output: string;
  reference_patch_summary: string;
  reference_diff: string;
  live_executed: boolean;
}

export interface MatrixPopulationOutcome {
  implementation_name: string;
  kind:
    | "reference_correct"
    | "alternative_correct"
    | "hardcoded_cheat"
    | "partial_impl"
    | "edge_case_bug"
    | "regression_patch"
    | "baseline_repo";
  expected_verdict: "Pass" | "Fail";
  weak_verifier_verdict: "Pass" | "Fail";
  repoforge_verifier_verdict: "Pass" | "Fail";
  weak_duration_ms: number;
  repoforge_duration_ms: number;
  weak_detail: string;
  repoforge_detail: string;
  caught_incorrect: boolean;
  false_rejection: boolean;
}

export interface CounterexampleRecord {
  ce_id: string;
  target_req_id: string;
  strategy: "argument_permutation" | "boundary_value" | "metamorphic" | "ast_mutant";
  original_probe: string;
  original_result: string;
  counterexample_probe: string;
  counterexample_result: string;
  synthesized_test_name: string;
  synthesized_test_code: string;
}

export interface ForgeArenaResult {
  task_id: string;
  weak_test_code: string;
  hardened_test_code: string;
  oracle_reward: number;
  nop_reward: number;
  new_regression_failures: number;
  ordinary_detection_rate: number;
  repoforge_detection_rate: number;
  detection_lift_pp: number;
  alternative_acceptance_rate: number;
  live_executed: boolean;
  matrix: MatrixPopulationOutcome[];
  counterexamples: CounterexampleRecord[];
}

export interface FingerprintItem {
  surface: string;
  metric: string;
  baseline_value: string;
  patched_value: string;
  status: "Unchanged" | "Expected Change" | "Unexpected Change";
}

export interface RepoGuardReport {
  task_id: string;
  unexpected_changes: number;
  expected_changes: number;
  unchanged_count: number;
  items: FingerprintItem[];
}

export interface PairwiseSimilarity {
  other_task_id: string;
  text_cosine: number;
  ast_jaccard: number;
  symbol_overlap: number;
  behavioral_match: number;
  duplicate_flagged: boolean;
}

export interface ForgeShieldReport {
  task_id: string;
  semantic_duplicates: number;
  contamination_risk: "Low" | "Medium" | "Elevated";
  git_history_isolated: boolean;
  hidden_test_leakage_detected: boolean;
  assessment_note: string;
  comparisons: PairwiseSimilarity[];
}

export interface SkillDNACalibration {
  task_id: string;
  estimated_difficulty: "Easy" | "Moderate" | "Challenging" | "Needs Audit";
  preliminary_success_rate: number;
  avg_tokens_estimate: number;
  avg_runtime_sec: floatLike;
  diversity_axis: string;
  calibration_note: string;
}

type floatLike = number;

export interface HarborPackageSummary {
  task_id: string;
  title: string;
  harbor_version: string;
  base_commit: string;
  repository: string;
  nop_reward: number;
  oracle_reward: number;
  regression_failures: number;
  traceability_pct: number;
  harbor_nop_cmd: string;
  harbor_oracle_cmd: string;
  files: Record<string, string>;
}

export interface FunnelStage {
  stage_name: string;
  count: number;
  cost_usd: number;
  dropped_reason: string | null;
}

export interface ForgeOptimizerMetrics {
  funnel: FunnelStage[];
  total_generation_cost_usd: number;
  accepted_tasks_count: number;
  cost_per_accepted_task_usd: number;
  cache_hit_savings_pct: number;
  execution_ms: number;
}

export interface PipelineRunResponse {
  job_id: string;
  repo: RepoInspectionResult;
  specs: SpecGraphContract[];
  arenas: ForgeArenaResult[];
  repoguards: RepoGuardReport[];
  forgeshields: ForgeShieldReport[];
  skill_dna: SkillDNACalibration[];
  harbor_packages: HarborPackageSummary[];
  optimizer: ForgeOptimizerMetrics;
  generated_at: string;
  engine_mode: string;
}
