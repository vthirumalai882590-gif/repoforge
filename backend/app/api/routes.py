"""FastAPI endpoints for RepoForge 3.0 Benchmark Factory."""

from __future__ import annotations

from datetime import datetime, timezone
import json
import time
import uuid

from fastapi import APIRouter, HTTPException, Response

from app.catalog.click_tasks import CLICK_TASKS
from app.core.config import JOBS_DIR, get_settings
from app.core.models import (
    ChallengeMatrixRequest,
    ForgeArenaResult,
    PipelineRunRequest,
    PipelineRunResponse,
    RepoInspectRequest,
    RepoInspectionResult,
)
from app.engines.layer1_env import OFFICIAL_REPO_CATALOG, resolve_repository
from app.engines.layer2_forgeshield import evaluate_forgeshield
from app.engines.layer2_gapgraph import discover_capability_gaps
from app.engines.layer3_specgraph import build_specgraph_contracts
from app.engines.layer4_forgearena import run_forge_arena
from app.engines.layer4_repoguard import run_repoguard
from app.engines.layer5_harbor import build_harbor_and_metrics, package_harbor_zip

router = APIRouter(prefix="/api")

_JOB_STORE: dict[str, PipelineRunResponse] = {}


@router.get("/health")
def health() -> dict:
    settings = get_settings()
    return {
        "status": "ok",
        "service": "repoforge-3.0",
        "harbor_version": settings.harbor_version,
        "engine_mode": settings.default_llm_provider,
        "llm_available": settings.llm_available,
    }


@router.get("/repos")
def list_repositories() -> dict:
    return {"repositories": OFFICIAL_REPO_CATALOG}


@router.post("/repos/inspect", response_model=RepoInspectionResult)
def inspect_repository(req: RepoInspectRequest) -> RepoInspectionResult:
    try:
        resolved = resolve_repository(
            repo_id=req.repo_id,
            local_path=req.local_path,
            github_url=req.github_url,
            snippet_filename=req.snippet_filename,
            snippet_code=req.snippet_code,
        )
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    nodes, edges, gaps = discover_capability_gaps(resolved)
    settings = get_settings()

    return RepoInspectionResult(
        repo_id=resolved.repo_id,
        repo_name=resolved.repo_name,
        repo_url=resolved.repo_url,
        release_tag=resolved.release_tag,
        base_commit=resolved.base_commit,
        language=resolved.language,
        test_runner=resolved.test_runner,
        live_executable=resolved.live_executable,
        source_type=resolved.source_type,  # type: ignore[arg-type]
        root_path=str(resolved.root_path) if resolved.root_path else resolved.repo_url,
        tree_hash=resolved.tree_hash,
        cache_hit=resolved.cache_hit,
        cache_saved_ms=resolved.cache_saved_ms,
        python_files=resolved.python_files[:40],
        test_files=resolved.test_files[:40],
        baseline_tests_passed=resolved.baseline_pytest.passed,
        baseline_tests_failed=resolved.baseline_pytest.failed + resolved.baseline_pytest.errors,
        baseline_duration_ms=resolved.baseline_pytest.duration_ms,
        ast_nodes=nodes,
        ast_edges=edges,
        discovered_gaps=gaps,
        mode_used=settings.default_llm_provider,
    )


@router.post("/pipeline/run", response_model=PipelineRunResponse)
def run_full_pipeline(req: PipelineRunRequest) -> PipelineRunResponse:
    t0 = time.perf_counter()
    try:
        resolved = resolve_repository(repo_id=req.repo_id, local_path=req.local_path, github_url=req.github_url)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    nodes, edges, gaps = discover_capability_gaps(resolved)
    specs = build_specgraph_contracts(resolved, gaps, req.selected_gap_ids)
    arenas = run_forge_arena(resolved, specs, apply_counterforge_repair=req.run_counterforge_repair)
    repoguards = run_repoguard(resolved, specs)

    symbol_map = {
        f"click-feat-0{i + 1}-" + task.task_id.split("-", 3)[-1]: task.target_symbol
        for i, task in enumerate(CLICK_TASKS)
    }
    for s in specs:
        matching = next((g for g in gaps if g.gap_id == s.gap_id), None)
        if matching:
            symbol_map[s.task_id] = f"{matching.target_file} {matching.target_symbol}"

    forgeshields = evaluate_forgeshield(resolved, specs, symbol_map)
    total_ms = int((time.perf_counter() - t0) * 1000)
    job_id = f"rf-{uuid.uuid4().hex[:8]}"

    packages, skill_dna, optimizer = build_harbor_and_metrics(
        job_id=job_id,
        resolved=resolved,
        specs=specs,
        arenas=arenas,
        repoguards=repoguards,
        forgeshields=forgeshields,
        total_ms=total_ms,
    )

    settings = get_settings()
    repo_summary = RepoInspectionResult(
        repo_id=resolved.repo_id,
        repo_name=resolved.repo_name,
        repo_url=resolved.repo_url,
        release_tag=resolved.release_tag,
        base_commit=resolved.base_commit,
        language=resolved.language,
        test_runner=resolved.test_runner,
        live_executable=resolved.live_executable,
        source_type=resolved.source_type,  # type: ignore[arg-type]
        root_path=str(resolved.root_path) if resolved.root_path else resolved.repo_url,
        tree_hash=resolved.tree_hash,
        cache_hit=resolved.cache_hit,
        cache_saved_ms=resolved.cache_saved_ms,
        python_files=resolved.python_files[:40],
        test_files=resolved.test_files[:40],
        baseline_tests_passed=resolved.baseline_pytest.passed,
        baseline_tests_failed=resolved.baseline_pytest.failed + resolved.baseline_pytest.errors,
        baseline_duration_ms=resolved.baseline_pytest.duration_ms,
        ast_nodes=nodes,
        ast_edges=edges,
        discovered_gaps=gaps,
        mode_used=req.llm_provider or settings.default_llm_provider,
    )

    resp = PipelineRunResponse(
        job_id=job_id,
        repo=repo_summary,
        specs=specs,
        arenas=arenas,
        repoguards=repoguards,
        forgeshields=forgeshields,
        skill_dna=skill_dna,
        harbor_packages=packages,
        optimizer=optimizer,
        generated_at=datetime.now(timezone.utc).isoformat(),
        engine_mode=req.llm_provider or settings.default_llm_provider,
    )
    _JOB_STORE[job_id] = resp
    (JOBS_DIR / job_id / "run_summary.json").write_text(resp.model_dump_json(indent=2), encoding="utf-8")
    return resp


@router.post("/forge-arena/challenge", response_model=ForgeArenaResult)
def run_single_challenge(req: ChallengeMatrixRequest) -> ForgeArenaResult:
    """Execute live ForgeArena + CounterForge repair on a single task for crisp instant stage demos."""
    try:
        resolved = resolve_repository(repo_id=req.repo_id)
    except (ValueError, RuntimeError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    _, _, gaps = discover_capability_gaps(resolved)
    specs = build_specgraph_contracts(resolved, gaps, [req.gap_id])
    arenas = run_forge_arena(
        resolved,
        specs,
        apply_counterforge_repair=req.apply_counterforge_repair,
        use_cache=False,
    )
    if not arenas:
        raise HTTPException(status_code=404, detail=f"Task not found for gap_id {req.gap_id}")
    return arenas[0]


@router.get("/jobs/{job_id}")
def get_job(job_id: str) -> PipelineRunResponse:
    if job_id in _JOB_STORE:
        return _JOB_STORE[job_id]
    summary = JOBS_DIR / job_id / "run_summary.json"
    if summary.exists():
        return PipelineRunResponse.model_validate_json(summary.read_text(encoding="utf-8"))
    raise HTTPException(status_code=404, detail=f"Job not found: {job_id}")


@router.get("/jobs/{job_id}/harbor/download")
def download_all_harbor(job_id: str) -> Response:
    try:
        data = package_harbor_zip(job_id, task_id=None)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return Response(
        content=data,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="repoforge-{job_id}-harbor-0.25.x.zip"'},
    )


@router.get("/jobs/{job_id}/harbor/{task_id}/download")
def download_task_harbor(job_id: str, task_id: str) -> Response:
    try:
        data = package_harbor_zip(job_id, task_id=task_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return Response(
        content=data,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{task_id}-harbor.zip"'},
    )


@router.get("/jobs/{job_id}/passport")
def download_passport(job_id: str) -> Response:
    job = get_job(job_id)
    payload = {
        "repoforge": "3.0",
        "job_id": job.job_id,
        "repository": job.repo.repo_url,
        "base_commit": job.repo.base_commit,
        "release_tag": job.repo.release_tag,
        "optimizer": job.optimizer.model_dump(),
        "tasks": [
            {
                "task_id": pkg.task_id,
                "nop_reward": pkg.nop_reward,
                "oracle_reward": pkg.oracle_reward,
                "regression_failures": pkg.regression_failures,
                "traceability_pct": pkg.traceability_pct,
                "forge_passport": json.loads(pkg.files["forge_passport.json"]),
            }
            for pkg in job.harbor_packages
        ],
    }
    return Response(
        content=json.dumps(payload, indent=2),
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="forge-passport-{job_id}.json"'},
    )
