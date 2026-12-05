"""Pydantic data contracts for RepoForge 3.0 across all 5 layers and 8 engines."""

from __future__ import annotations

from typing import Literal
from pydantic import BaseModel


class AstNodeInfo(BaseModel):
    id: str
    label: str
    module: str
    kind: Literal["module", "class", "function", "cli_flag", "config_field", "stub"]
    line: int
    complexity: int = 1
    unused_or_disconnected: bool = False


class AstEdgeInfo(BaseModel):
    source: str
    target: str
    relation: Literal["imports", "calls", "defines", "missing_link"]


class BehavioralProbeResult(BaseModel):
    command_or_call: str
    expected_behavior: str
    observed_baseline: str
    exit_code: int
    proves_gap: bool


class CapabilityGap(BaseModel):
    gap_id: str
    title: str
    category: Literal[
        "missing_composition",
        "inconsistent_api",
        "missing_config_wiring",
        "incomplete_functionality",
        "safe_extension",
    ]
    target_file: str
    target_symbol: str
    evidence_reason: str
    ast_signal: str
    bm25_relevance: float
    novelty_score: float
    feasibility_score: float
    diversity_axis: str
    probe: BehavioralProbeResult


class RepoInspectionResult(BaseModel):
    repo_id: str
    repo_name: str
    repo_url: str
    release_tag: str
    base_commit: str
    language: str
    test_runner: str
    live_executable: bool
    source_type: Literal["official_compulsory", "local_path", "github_url", "snippet"]
    root_path: str
    tree_hash: str
    cache_hit: bool
    cache_saved_ms: int
    python_files: list[str]
    test_files: list[str]
    baseline_tests_passed: int
    baseline_tests_failed: int
    baseline_duration_ms: int
    ast_nodes: list[AstNodeInfo]
    ast_edges: list[AstEdgeInfo]
    discovered_gaps: list[CapabilityGap]
    mode_used: str = "deterministic_ast"


class RequirementItem(BaseModel):
    req_id: str
    description: str
    kind: Literal["functional", "invariant", "error_handling", "regression_guard"]
    test_function: str
    traced: bool = True


class SpecGraphContract(BaseModel):
    task_id: str
    gap_id: str
    title: str
    problem_statement: str
    instruction_md: str
    requirements: list[RequirementItem]
    traceability_pct: float
    independent_test_code: str
    fail_to_pass: list[str]
    pass_to_pass: list[str]
    baseline_nop_reward: float
    baseline_test_output: str
    reference_patch_summary: str
    reference_diff: str
    live_executed: bool


class MatrixPopulationOutcome(BaseModel):
    implementation_name: str
    kind: Literal[
        "reference_correct",
        "alternative_correct",
        "hardcoded_cheat",
        "partial_impl",
        "edge_case_bug",
        "regression_patch",
        "baseline_repo",
    ]
    expected_verdict: Literal["Pass", "Fail"]
    weak_verifier_verdict: Literal["Pass", "Fail"]
    repoforge_verifier_verdict: Literal["Pass", "Fail"]
    weak_duration_ms: int
    repoforge_duration_ms: int
    weak_detail: str
    repoforge_detail: str
    caught_incorrect: bool
    false_rejection: bool


class CounterexampleRecord(BaseModel):
    ce_id: str
    target_req_id: str
    strategy: Literal["argument_permutation", "boundary_value", "metamorphic", "ast_mutant"]
    original_probe: str
    original_result: str
    counterexample_probe: str
    counterexample_result: str
    synthesized_test_name: str
    synthesized_test_code: str


class ForgeArenaResult(BaseModel):
    task_id: str
    weak_test_code: str
    hardened_test_code: str
    oracle_reward: float
    nop_reward: float
    new_regression_failures: int
    ordinary_detection_rate: float
    repoforge_detection_rate: float
    detection_lift_pp: float
    alternative_acceptance_rate: float
    live_executed: bool
    matrix: list[MatrixPopulationOutcome]
    counterexamples: list[CounterexampleRecord]


class FingerprintItem(BaseModel):
    surface: str
    metric: str
    baseline_value: str
    patched_value: str
    status: Literal["Unchanged", "Expected Change", "Unexpected Change"]


class RepoGuardReport(BaseModel):
    task_id: str
    unexpected_changes: int
    expected_changes: int
    unchanged_count: int
    items: list[FingerprintItem]


class PairwiseSimilarity(BaseModel):
    other_task_id: str
    text_cosine: float
    ast_jaccard: float
    symbol_overlap: float
    behavioral_match: float
    duplicate_flagged: bool


class ForgeShieldReport(BaseModel):
    task_id: str
    semantic_duplicates: int
    contamination_risk: Literal["Low", "Medium", "Elevated"]
    git_history_isolated: bool
    hidden_test_leakage_detected: bool
    assessment_note: str
    comparisons: list[PairwiseSimilarity]


class SkillDNACalibration(BaseModel):
    task_id: str
    estimated_difficulty: Literal["Easy", "Moderate", "Challenging", "Needs Audit"]
    preliminary_success_rate: float
    avg_tokens_estimate: int
    avg_runtime_sec: float
    diversity_axis: str
    calibration_note: str


class HarborPackageSummary(BaseModel):
    task_id: str
    title: str
    harbor_version: str = "0.25.x"
    base_commit: str
    repository: str
    nop_reward: float
    oracle_reward: float
    regression_failures: int
    traceability_pct: float
    harbor_nop_cmd: str
    harbor_oracle_cmd: str
    files: dict[str, str]


class FunnelStage(BaseModel):
    stage_name: str
    count: int
    cost_usd: float
    dropped_reason: str | None = None


class ForgeOptimizerMetrics(BaseModel):
    funnel: list[FunnelStage]
    total_generation_cost_usd: float
    accepted_tasks_count: int
    cost_per_accepted_task_usd: float
    cache_hit_savings_pct: float
    execution_ms: int


class PipelineRunRequest(BaseModel):
    repo_id: str = "pallets_click"
    local_path: str | None = None
    github_url: str | None = None
    selected_gap_ids: list[str] | None = None
    run_counterforge_repair: bool = True
    llm_provider: str | None = None


class PipelineRunResponse(BaseModel):
    job_id: str
    repo: RepoInspectionResult
    specs: list[SpecGraphContract]
    arenas: list[ForgeArenaResult]
    repoguards: list[RepoGuardReport]
    forgeshields: list[ForgeShieldReport]
    skill_dna: list[SkillDNACalibration]
    harbor_packages: list[HarborPackageSummary]
    optimizer: ForgeOptimizerMetrics
    generated_at: str
    engine_mode: str


class RepoInspectRequest(BaseModel):
    repo_id: str | None = None
    local_path: str | None = None
    github_url: str | None = None
    snippet_filename: str | None = None
    snippet_code: str | None = None


class ChallengeMatrixRequest(BaseModel):
    repo_id: str = "pallets_click"
    gap_id: str = "GAP-01"
    apply_counterforge_repair: bool = True
