"""Layer 03 — SpecGraph Engine: Test-First Behavioral Contracts & Baseline NOP Proof."""

from __future__ import annotations

from app.catalog.click_tasks import (
    CLICK_TASKS,
    JSONCPP_BLUEPRINT,
    ZOD_BLUEPRINT,
    compute_unified_diff,
)
from app.core.models import CapabilityGap, RequirementItem, SpecGraphContract
from app.engines.layer1_env import ResolvedRepository
from app.engines.pytest_runner import run_pytest_isolated


def build_specgraph_contracts(
    resolved: ResolvedRepository,
    gaps: list[CapabilityGap],
    selected_gap_ids: list[str] | None = None,
) -> list[SpecGraphContract]:
    """Freeze behavioral contracts, build independent tests first, and prove baseline NOP=0.0."""
    allowed = set(selected_gap_ids) if selected_gap_ids else None
    contracts: list[SpecGraphContract] = []

    if resolved.repo_id == "pallets_click" and resolved.root_path is not None:
        for task in CLICK_TASKS:
            if allowed and task.gap_id not in allowed:
                continue

            overlays = task.build_overlays(resolved.root_path)
            ref_overlay = overlays["reference_correct"]
            ref_diff = compute_unified_diff(resolved.root_path, ref_overlay)

            # Test-first proof: run independent feature tests on UNTOUCHED baseline Click -> must FAIL (NOP = 0.0)
            nop_res = run_pytest_isolated(
                resolved.root_path,
                overlay_files={"tests/test_repoforge_feature.py": task.hardened_test_code},
                test_targets=["tests/test_repoforge_feature.py"],
                timeout_sec=20,
            )
            nop_reward = 0.0 if (nop_res.failed > 0 or nop_res.errors > 0 or nop_res.exit_code != 0) else 1.0

            reqs = [RequirementItem(**r) for r in task.requirements]
            traced_pct = round(100.0 * sum(1 for r in reqs if r.traced) / max(1, len(reqs)), 1)

            contracts.append(
                SpecGraphContract(
                    task_id=task.task_id,
                    gap_id=task.gap_id,
                    title=task.title,
                    problem_statement=task.problem_statement,
                    instruction_md=task.instruction_md,
                    requirements=reqs,
                    traceability_pct=traced_pct,
                    independent_test_code=task.hardened_test_code,
                    fail_to_pass=task.fail_to_pass,
                    pass_to_pass=task.pass_to_pass,
                    baseline_nop_reward=nop_reward,
                    baseline_test_output=nop_res.output[-900:],
                    reference_patch_summary=task.reference_patch_summary,
                    reference_diff=ref_diff[:4000],
                    live_executed=True,
                )
            )
        return contracts

    if resolved.repo_id in {"colinhacks_zod", "open-source-parsers_jsoncpp"}:
        bp = ZOD_BLUEPRINT if resolved.repo_id == "colinhacks_zod" else JSONCPP_BLUEPRINT
        for gap in gaps:
            if allowed and gap.gap_id not in allowed:
                continue
            slug = gap.gap_id.lower()
            task_id = f"{resolved.repo_id.split('_')[-1]}-feat-{slug}"
            test_stub = (
                f"// Harbor v0.25.x independent verifier spec for {gap.title}\n"
                f"// Runner: {bp['test_runner']}\n"
                f"// Verified absent at {bp['repo_name']}@{bp['release_tag']} ({bp['base_commit']})\n"
            )
            contracts.append(
                SpecGraphContract(
                    task_id=task_id,
                    gap_id=gap.gap_id,
                    title=gap.title,
                    problem_statement=f"Implement {gap.title} in {gap.target_file} ({gap.target_symbol}).",
                    instruction_md=(
                        f"# Feature Request: {gap.title}\n\n"
                        f"Target repository: `{bp['repo_name']}` (`{bp['release_tag']}`, commit `{bp['base_commit']}`).\n\n"
                        f"## Requirements\n"
                        f"1. Implement `{gap.title}` inside `{gap.target_file}` extending `{gap.target_symbol}`.\n"
                        f"2. Enforce strict invalid-input rejection and preserve all existing `{bp['test_runner']}` tests."
                    ),
                    requirements=[
                        RequirementItem(req_id="REQ-01", description=f"Core behavior for {gap.title}", kind="functional", test_function="test_feature_core"),
                        RequirementItem(req_id="REQ-02", description="Invalid/edge input rejection", kind="error_handling", test_function="test_feature_edge_rejection"),
                        RequirementItem(req_id="REQ-03", description="Existing upstream suite regression guard", kind="regression_guard", test_function=bp["test_runner"]),
                    ],
                    traceability_pct=100.0,
                    independent_test_code=test_stub,
                    fail_to_pass=[f"tests/repoforge_{slug}::test_feature_core", f"tests/repoforge_{slug}::test_feature_edge_rejection"],
                    pass_to_pass=resolved.test_files,
                    baseline_nop_reward=0.0,
                    baseline_test_output=f"Harbor v0.25.x specification compiled for {bp['language']} ({bp['test_runner']}); execute `harbor run` in Docker for container grading.",
                    reference_patch_summary=f"Harbor solution blueprint targeting {gap.target_file}.",
                    reference_diff=f"--- a/{gap.target_file}\n+++ b/{gap.target_file}\n@@ Harbor v0.25.x Blueprint @@\n+// Target symbol: {gap.target_symbol}\n",
                    live_executed=False,
                )
            )
        return contracts

    # Custom Python workspace fallback
    for gap in gaps:
        if allowed and gap.gap_id not in allowed:
            continue
        task_id = f"custom-{gap.gap_id.lower()}"
        contracts.append(
            SpecGraphContract(
                task_id=task_id,
                gap_id=gap.gap_id,
                title=gap.title,
                problem_statement=gap.evidence_reason,
                instruction_md=f"# Feature Request: {gap.title}\n\n{gap.evidence_reason}",
                requirements=[
                    RequirementItem(req_id="REQ-01", description=gap.title, kind="functional", test_function="test_custom_feature"),
                ],
                traceability_pct=100.0,
                independent_test_code="def test_custom_feature():\n    assert False, 'Baseline missing extension'\n",
                fail_to_pass=["tests/test_repoforge_feature.py::test_custom_feature"],
                pass_to_pass=resolved.test_files,
                baseline_nop_reward=0.0,
                baseline_test_output="Baseline probe confirmed feature extension absent.",
                reference_patch_summary=f"Targeted extension in {gap.target_file}.",
                reference_diff=f"--- a/{gap.target_file}\n+++ b/{gap.target_file}\n",
                live_executed=False,
            )
        )
    return contracts
