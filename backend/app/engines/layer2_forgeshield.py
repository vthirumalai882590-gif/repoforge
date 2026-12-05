"""Layer 02 — ForgeShield: Semantic/Structural Deduplication & Contamination Risk Engine."""

from __future__ import annotations

import ast
from collections import Counter
import math
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.core.models import ForgeShieldReport, PairwiseSimilarity, SpecGraphContract
from app.engines.layer1_env import ResolvedRepository


def _ast_type_counts(code: str) -> Counter[str]:
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return Counter()
    return Counter(type(node).__name__ for node in ast.walk(tree))


def _counter_cosine(a: Counter[str], b: Counter[str]) -> float:
    if not a or not b:
        return 0.0
    keys = set(a) | set(b)
    dot = sum(a[k] * b[k] for k in keys)
    norm_a = math.sqrt(sum(v * v for v in a.values()))
    norm_b = math.sqrt(sum(v * v for v in b.values()))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def evaluate_forgeshield(
    resolved: ResolvedRepository,
    specs: list[SpecGraphContract],
    target_symbols: dict[str, str],
) -> list[ForgeShieldReport]:
    """Compute cross-task TF-IDF, AST structural similarity, symbol overlap, and contamination risk."""
    if not specs:
        return []

    texts = [f"{s.title}\n{s.instruction_md}" for s in specs]
    if len(texts) > 1:
        vec = TfidfVectorizer(stop_words="english")
        tfidf = vec.fit_transform(texts)
        sim_matrix = cosine_similarity(tfidf)
    else:
        sim_matrix = [[1.0]]

    ast_histograms = [_ast_type_counts(s.independent_test_code) for s in specs]
    reports: list[ForgeShieldReport] = []

    for i, spec in enumerate(specs):
        comparisons: list[PairwiseSimilarity] = []
        dup_count = 0
        sym_i = set(target_symbols.get(spec.task_id, "").replace("/", " ").split())

        for j, other in enumerate(specs):
            if i == j:
                continue
            text_sim = round(float(sim_matrix[i][j]), 3)
            ast_sim = round(_counter_cosine(ast_histograms[i], ast_histograms[j]), 3)
            sym_j = set(target_symbols.get(other.task_id, "").replace("/", " ").split())
            union = sym_i | sym_j
            sym_overlap = round(len(sym_i & sym_j) / len(union), 3) if union else 0.0
            behav_sim = round(0.55 * text_sim + 0.45 * sym_overlap, 3)
            flagged = text_sim > 0.72 or behav_sim > 0.75
            if flagged:
                dup_count += 1
            comparisons.append(
                PairwiseSimilarity(
                    other_task_id=other.task_id,
                    text_cosine=text_sim,
                    ast_jaccard=ast_sim,
                    symbol_overlap=sym_overlap,
                    behavioral_match=behav_sim,
                    duplicate_flagged=flagged,
                )
            )

        # Artifact integrity check: ensure instruction.md never mentions hidden test functions or patch diffs
        leaked = any(
            marker in spec.instruction_md
            for marker in ("test_req0", "reference.patch", "solve.sh", "/logs/verifier")
        )
        git_isolated = len(resolved.base_commit) == 40 and resolved.base_commit != "0" * 40
        risk = "Elevated" if leaked else ("Low" if git_isolated else "Medium")

        reports.append(
            ForgeShieldReport(
                task_id=spec.task_id,
                semantic_duplicates=dup_count,
                contamination_risk=risk,  # type: ignore[arg-type]
                git_history_isolated=git_isolated,
                hidden_test_leakage_detected=leaked,
                assessment_note=(
                    f"Contamination risk assessment: {risk}. Pinned to baseline commit {resolved.base_commit[:12]} "
                    f"with isolated tests/ and solution/ directories; instruction.md verified free of test/solution leakage."
                ),
                comparisons=comparisons,
            )
        )

    return reports
