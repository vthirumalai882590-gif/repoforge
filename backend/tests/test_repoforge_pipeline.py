"""End-to-end backend tests verifying real pallets/click ForgeArena execution and Harbor v0.25.x compliance."""

from pathlib import Path
import sys
import zipfile
import io

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_and_official_repo_list():
    h = client.get("/api/health")
    assert h.status_code == 200
    assert h.json()["harbor_version"] == "0.25.x"

    repos = client.get("/api/repos").json()["repositories"]
    ids = [r["repo_id"] for r in repos]
    assert ids == ["pallets_click", "colinhacks_zod", "open-source-parsers_jsoncpp"]


def test_inspect_pallets_click_live_ast_and_probes():
    res = client.post("/api/repos/inspect", json={"repo_id": "pallets_click"})
    assert res.status_code == 200
    data = res.json()
    assert data["repo_name"] == "pallets/click"
    assert len(data["base_commit"]) == 40
    assert data["baseline_tests_passed"] > 0
    assert data["baseline_tests_failed"] == 0
    assert len(data["discovered_gaps"]) == 5
    assert all(g["probe"]["proves_gap"] is True for g in data["discovered_gaps"])
    assert len(data["ast_nodes"]) > 10


def test_forge_arena_all_five_click_tasks_and_counterforge_lift():
    for gap_id in ["GAP-01", "GAP-02", "GAP-03", "GAP-04", "GAP-05"]:
        res = client.post(
            "/api/forge-arena/challenge",
            json={"repo_id": "pallets_click", "gap_id": gap_id, "apply_counterforge_repair": True},
        )
        assert res.status_code == 200, f"{gap_id} failed: {res.text}"
        arena = res.json()
        assert arena["live_executed"] is True
        assert arena["nop_reward"] == 0.0, f"{gap_id} NOP was {arena['nop_reward']}"
        assert arena["oracle_reward"] == 1.0, f"{gap_id} Oracle was {arena['oracle_reward']}"
        assert arena["new_regression_failures"] == 0
        assert arena["alternative_acceptance_rate"] == 100.0
        assert arena["repoforge_detection_rate"] == 100.0
        assert arena["detection_lift_pp"] > 0, f"{gap_id} expected positive CounterForge lift!"
        by_kind = {m["kind"]: m for m in arena["matrix"]}
        assert by_kind["reference_correct"]["repoforge_verifier_verdict"] == "Pass"
        assert by_kind["alternative_correct"]["repoforge_verifier_verdict"] == "Pass"
        assert by_kind["hardcoded_cheat"]["repoforge_verifier_verdict"] == "Fail"
        assert by_kind["partial_impl"]["repoforge_verifier_verdict"] == "Fail"
        assert by_kind["edge_case_bug"]["repoforge_verifier_verdict"] == "Fail"
        assert by_kind["regression_patch"]["repoforge_verifier_verdict"] == "Fail"
        assert by_kind["baseline_repo"]["repoforge_verifier_verdict"] == "Fail"


def test_full_pipeline_harbor_v025_package_and_zip_download():
    res = client.post(
        "/api/pipeline/run",
        json={
            "repo_id": "pallets_click",
            "selected_gap_ids": ["GAP-01", "GAP-02", "GAP-03", "GAP-04", "GAP-05"],
            "run_counterforge_repair": True,
        },
    )
    assert res.status_code == 200
    body = res.json()
    assert len(body["harbor_packages"]) == 5
    assert body["optimizer"]["accepted_tasks_count"] == 5
    assert all(s["semantic_duplicates"] == 0 for s in body["forgeshields"])
    assert all(g["unexpected_changes"] == 0 for g in body["repoguards"])

    pkg = body["harbor_packages"][0]
    assert len(pkg["base_commit"]) == 40
    for required_file in [
        "task.toml",
        "instruction.md",
        "environment/Dockerfile",
        "solution/solve.sh",
        "solution/reference.patch",
        "tests/test.sh",
        "tests/fail_to_pass.json",
        "tests/pass_to_pass.json",
        "tests/test_repoforge_feature.py",
        "forge_passport.json",
    ]:
        assert required_file in pkg["files"], f"Missing Harbor file {required_file}"
    assert pkg["base_commit"] in pkg["files"]["task.toml"]
    assert "/logs/verifier/reward.txt" in pkg["files"]["tests/test.sh"]

    dl = client.get(f"/api/jobs/{body['job_id']}/harbor/{pkg['task_id']}/download")
    assert dl.status_code == 200
    with zipfile.ZipFile(io.BytesIO(dl.content), "r") as zf:
        names = zf.namelist()
        assert any(n.endswith("task.toml") for n in names)
        assert any(n.endswith("tests/fail_to_pass.json") for n in names)
        assert any(n.endswith("tests/pass_to_pass.json") for n in names)


def test_zod_and_jsoncpp_harbor_blueprints():
    for rid in ["colinhacks_zod", "open-source-parsers_jsoncpp"]:
        res = client.post("/api/pipeline/run", json={"repo_id": rid})
        assert res.status_code == 200
        body = res.json()
        assert len(body["harbor_packages"]) == 5
        assert len(body["repo"]["base_commit"]) == 40
