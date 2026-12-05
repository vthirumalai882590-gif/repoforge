"""Isolated temporary worktree runner for real pytest and behavioral probe execution."""

from __future__ import annotations

from dataclasses import dataclass
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import time


@dataclass
class PytestRunResult:
    passed: int
    failed: int
    errors: int
    exit_code: int
    duration_ms: int
    output: str

    @property
    def all_passed(self) -> bool:
        return self.exit_code == 0 and self.failed == 0 and self.errors == 0


def _parse_pytest_counts(output: str, exit_code: int) -> tuple[int, int, int]:
    passed = 0
    failed = 0
    errors = 0
    m_pass = re.search(r"(\d+)\s+passed", output)
    m_fail = re.search(r"(\d+)\s+failed", output)
    m_err = re.search(r"(\d+)\s+error", output)
    if m_pass:
        passed = int(m_pass.group(1))
    if m_fail:
        failed = int(m_fail.group(1))
    if m_err:
        errors = int(m_err.group(1))
    if exit_code != 0 and failed == 0 and errors == 0:
        errors = 1
    return passed, failed, errors


def _copy_repo_to_temp(
    repo_root: Path,
    temp_dir: Path,
    test_targets: list[str] | None = None,
) -> Path:
    dest = temp_dir / "repo"
    if (repo_root / "src").exists() and (repo_root / "tests").exists():
        dest.mkdir(parents=True, exist_ok=True)
        shutil.copytree(
            repo_root / "src",
            dest / "src",
            ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"),
        )
        for cfg in ("pyproject.toml", "setup.cfg", "setup.py", "pytest.ini"):
            if (repo_root / cfg).exists():
                shutil.copy2(repo_root / cfg, dest / cfg)

        if test_targets:
            (dest / "tests").mkdir(parents=True, exist_ok=True)
            conftest = repo_root / "tests" / "conftest.py"
            if conftest.exists():
                shutil.copy2(conftest, dest / "tests" / "conftest.py")
            for target in test_targets:
                rel_file = target.split("::")[0]
                src_item = repo_root / rel_file
                if src_item.is_file():
                    out_item = dest / rel_file
                    out_item.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copy2(src_item, out_item)
                elif src_item.is_dir():
                    shutil.copytree(
                        src_item,
                        dest / rel_file,
                        dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"),
                    )
        else:
            shutil.copytree(
                repo_root / "tests",
                dest / "tests",
                ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"),
            )
        return dest

    shutil.copytree(
        repo_root,
        dest,
        ignore=shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", ".venv", "venv", "node_modules", "docs"),
    )
    return dest


def _apply_overlays(work_repo: Path, overlay_files: dict[str, str] | None) -> None:
    if not overlay_files:
        return
    for rel_path, content in overlay_files.items():
        target = (work_repo / rel_path).resolve()
        if not str(target).startswith(str(work_repo.resolve())):
            raise ValueError(f"Unsafe overlay path: {rel_path}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")


def _isolated_env(work_repo: Path) -> dict[str, str]:
    env = os.environ.copy()
    src_dir = work_repo / "src"
    py_paths = [str(work_repo)]
    if src_dir.exists():
        py_paths.insert(0, str(src_dir))
    env["PYTHONPATH"] = os.pathsep.join(py_paths)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTEST_DISABLE_PLUGIN_AUTOLOAD"] = "1"
    return env


def run_pytest_isolated(
    repo_root: Path,
    overlay_files: dict[str, str] | None = None,
    test_targets: list[str] | None = None,
    timeout_sec: int = 25,
) -> PytestRunResult:
    """Run pytest inside an isolated temp copy with optional patched/test overlay files."""
    t0 = time.perf_counter()
    with tempfile.TemporaryDirectory(prefix="repoforge_work_") as tmp:
        work_repo = _copy_repo_to_temp(repo_root, Path(tmp), test_targets=test_targets)
        _apply_overlays(work_repo, overlay_files)
        cmd = [sys.executable, "-m", "pytest", "-q", "--tb=short"]
        if test_targets:
            cmd.extend(test_targets)

        try:
            proc = subprocess.run(
                cmd,
                cwd=str(work_repo),
                env=_isolated_env(work_repo),
                capture_output=True,
                text=True,
                timeout=timeout_sec,
            )
            combined = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
            exit_code = proc.returncode
        except subprocess.TimeoutExpired as exc:
            combined = f"TimeoutExpired after {timeout_sec}s: {exc}"
            exit_code = 124

    duration_ms = int((time.perf_counter() - t0) * 1000)
    passed, failed, errors = _parse_pytest_counts(combined, exit_code)
    return PytestRunResult(
        passed=passed,
        failed=failed,
        errors=errors,
        exit_code=exit_code,
        duration_ms=duration_ms,
        output=combined.strip(),
    )


_ARENA_PAIR_DRIVER = """
import contextlib, io, json, sys, time, pytest

reg_target = sys.argv[1]
results = {}
for key, test_file in [("weak", "tests/test_rf_weak.py"), ("hard", "tests/test_rf_hard.py"), ("reg", reg_target)]:
    buf = io.StringIO()
    t0 = time.perf_counter()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        rc = int(pytest.main(["-q", "--tb=no", "-p", "no:cacheprovider", test_file]))
    ms = int((time.perf_counter() - t0) * 1000)
    results[key] = {"rc": rc, "ms": ms, "out": buf.getvalue()}
print("__REPOFORGE_JSON__" + json.dumps(results))
"""


def run_arena_pair_isolated(
    repo_root: Path,
    patch_overlay: dict[str, str],
    weak_test_code: str,
    hardened_test_code: str,
    regression_target: str,
    timeout_sec: int = 30,
) -> tuple[PytestRunResult, PytestRunResult]:
    """Run weak, hardened, and regression suites in one isolated worktree subprocess."""
    with tempfile.TemporaryDirectory(prefix="repoforge_arena_") as tmp:
        work_repo = _copy_repo_to_temp(repo_root, Path(tmp), test_targets=[regression_target])
        combined_overlay = {
            **patch_overlay,
            "tests/test_rf_weak.py": weak_test_code,
            "tests/test_rf_hard.py": hardened_test_code,
        }
        _apply_overlays(work_repo, combined_overlay)
        try:
            proc = subprocess.run(
                [sys.executable, "-c", _ARENA_PAIR_DRIVER, regression_target],
                cwd=str(work_repo),
                env=_isolated_env(work_repo),
                capture_output=True,
                text=True,
                timeout=timeout_sec,
            )
            marker = "__REPOFORGE_JSON__"
            idx = proc.stdout.rfind(marker)
            if idx == -1:
                err = PytestRunResult(0, 0, 1, proc.returncode, 0, proc.stdout + proc.stderr)
                return err, err
            payload = json.loads(proc.stdout[idx + len(marker):].strip())
        except subprocess.TimeoutExpired as exc:
            err = PytestRunResult(0, 0, 1, 124, timeout_sec * 1000, str(exc))
            return err, err

    reg_entry = payload["reg"]
    reg_p, reg_f, reg_e = _parse_pytest_counts(reg_entry["out"], reg_entry["rc"])

    def _to_res(entry: dict) -> PytestRunResult:
        p, f, e = _parse_pytest_counts(entry["out"], entry["rc"])
        tot_rc = entry["rc"] if entry["rc"] != 0 else reg_entry["rc"]
        return PytestRunResult(
            passed=p + reg_p,
            failed=f + reg_f,
            errors=e + reg_e,
            exit_code=tot_rc,
            duration_ms=entry["ms"] + reg_entry["ms"],
            output=(entry["out"] + "\n" + reg_entry["out"]).strip(),
        )

    return _to_res(payload["weak"]), _to_res(payload["hard"])


def run_python_probe_isolated(
    repo_root: Path,
    script_body: str,
    overlay_files: dict[str, str] | None = None,
    timeout_sec: int = 10,
) -> tuple[int, str]:
    """Execute a small Python behavioral probe script in an isolated copy of the repo."""
    with tempfile.TemporaryDirectory(prefix="repoforge_probe_") as tmp:
        work_repo = _copy_repo_to_temp(repo_root, Path(tmp), test_targets=[])
        _apply_overlays(work_repo, overlay_files)
        try:
            proc = subprocess.run(
                [sys.executable, "-c", script_body],
                cwd=str(work_repo),
                env=_isolated_env(work_repo),
                capture_output=True,
                text=True,
                timeout=timeout_sec,
            )
            out = ((proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")).strip()
            return proc.returncode, out
        except subprocess.TimeoutExpired:
            return 124, f"Probe timed out after {timeout_sec}s"
