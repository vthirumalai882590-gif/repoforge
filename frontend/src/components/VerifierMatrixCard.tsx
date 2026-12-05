import { useState } from "react";
import { Check, Loader2, Play, ShieldAlert, X } from "lucide-react";
import { runChallengeMatrix } from "../api/client";
import type { ForgeArenaResult, MatrixPopulationOutcome } from "../types/repoforge";

const INITIAL_BASELINE_ROWS: MatrixPopulationOutcome[] = [
  {
    implementation_name: "Correct reference patch",
    kind: "reference_correct",
    expected_verdict: "Pass",
    weak_verifier_verdict: "Pass",
    repoforge_verifier_verdict: "Pass",
    weak_duration_ms: 0,
    repoforge_duration_ms: 0,
    weak_detail: "Illustrative baseline",
    repoforge_detail: "Click Run Live Pytest Proof",
    caught_incorrect: false,
    false_rejection: false,
  },
  {
    implementation_name: "Alternative correct patch",
    kind: "alternative_correct",
    expected_verdict: "Pass",
    weak_verifier_verdict: "Fail",
    repoforge_verifier_verdict: "Pass",
    weak_duration_ms: 0,
    repoforge_duration_ms: 0,
    weak_detail: "Over-constrained internals",
    repoforge_detail: "Implementation-independent",
    caught_incorrect: false,
    false_rejection: false,
  },
  {
    implementation_name: "Hardcoded solution",
    kind: "hardcoded_cheat",
    expected_verdict: "Fail",
    weak_verifier_verdict: "Pass",
    repoforge_verifier_verdict: "Fail",
    weak_duration_ms: 0,
    repoforge_duration_ms: 0,
    weak_detail: "Passed weak name check",
    repoforge_detail: "Caught by CounterForge",
    caught_incorrect: true,
    false_rejection: false,
  },
  {
    implementation_name: "Partial implementation",
    kind: "partial_impl",
    expected_verdict: "Fail",
    weak_verifier_verdict: "Pass",
    repoforge_verifier_verdict: "Fail",
    weak_duration_ms: 0,
    repoforge_duration_ms: 0,
    weak_detail: "Passed weak stub check",
    repoforge_detail: "Caught by SpecGraph test",
    caught_incorrect: true,
    false_rejection: false,
  },
  {
    implementation_name: "Edge-case / order bug",
    kind: "edge_case_bug",
    expected_verdict: "Fail",
    weak_verifier_verdict: "Pass",
    repoforge_verifier_verdict: "Fail",
    weak_duration_ms: 0,
    repoforge_duration_ms: 0,
    weak_detail: "Passed forward order only",
    repoforge_detail: "Caught via --xml --json",
    caught_incorrect: true,
    false_rejection: false,
  },
  {
    implementation_name: "Original repository (NOP)",
    kind: "baseline_repo",
    expected_verdict: "Fail",
    weak_verifier_verdict: "Fail",
    repoforge_verifier_verdict: "Fail",
    weak_duration_ms: 0,
    repoforge_duration_ms: 0,
    weak_detail: "NOP = 0.0",
    repoforge_detail: "NOP = 0.0",
    caught_incorrect: true,
    false_rejection: false,
  },
];

function renderOutcomeBadge(row: MatrixPopulationOutcome, column: "weak" | "repoforge") {
  const verdict = column === "weak" ? row.weak_verifier_verdict : row.repoforge_verifier_verdict;
  if (row.expected_verdict === "Pass") {
    if (verdict === "Pass") {
      return (
        <span className="badge badge-pass">
          <Check size={12} strokeWidth={2.8} />
          PASS
        </span>
      );
    }
    return (
      <span className="badge badge-false-fail">
        <X size={12} strokeWidth={2.8} />
        FALSE FAIL
      </span>
    );
  }
  if (verdict === "Pass") {
    return (
      <span className="badge badge-leaked">
        <ShieldAlert size={12} strokeWidth={2.5} />
        LEAKED
      </span>
    );
  }
  return (
    <span className={`badge ${column === "weak" ? "badge-weak-caught" : "badge-caught"}`}>
      <Check size={12} strokeWidth={2.8} />
      CAUGHT
    </span>
  );
}

export function VerifierMatrixCard({
  onOpenWorkbench,
}: {
  onOpenWorkbench: (gapId?: string) => void;
}) {
  const [selectedGap, setSelectedGap] = useState<string>("GAP-01");
  const [liveArena, setLiveArena] = useState<ForgeArenaResult | null>(null);
  const [running, setRunning] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const rows = liveArena ? liveArena.matrix : INITIAL_BASELINE_ROWS;
  const ordRate = liveArena ? liveArena.ordinary_detection_rate : 60.0;
  const rfRate = liveArena ? liveArena.repoforge_detection_rate : 90.0;
  const lift = liveArena ? liveArena.detection_lift_pp : 30.0;

  async function handleRunLive() {
    setRunning(true);
    setErrorMsg(null);
    try {
      const res = await runChallengeMatrix({
        repo_id: "pallets_click",
        gap_id: selectedGap,
        apply_counterforge_repair: true,
      });
      setLiveArena(res);
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : "Backend unreachable — start FastAPI on :8000");
    } finally {
      setRunning(false);
    }
  }

  return (
    <div className="arena-specimen" id="verifier-proof">
      <div className="arena-specimen-head">
        <div>
          <h2 className="arena-specimen-title">ForgeArena Verifier Challenge Matrix</h2>
          <p className="arena-specimen-sub">
            {liveArena
              ? `Live pytest on pallets/click 8.5.1 (${selectedGap}) — NOP ${liveArena.nop_reward} · Oracle ${liveArena.oracle_reward}`
              : "Illustrative baseline vs. live CounterForge execution on pallets/click 8.5.1"}
          </p>
        </div>
        <div className="lift-pill">
          +{lift.toFixed(1)} pp lift ({ordRate.toFixed(1)}% &rarr; {rfRate.toFixed(1)}%)
        </div>
      </div>

      <table className="arena-table" aria-label="Verifier Challenge Matrix comparing Weak Tests vs RepoForge">
        <thead>
          <tr>
            <th>Implementation</th>
            <th>Weak Tests</th>
            <th>RepoForge</th>
          </tr>
        </thead>
        <tbody>
          {rows.slice(0, 6).map((row) => (
            <tr key={row.kind} title={`${row.weak_detail} | ${row.repoforge_detail}`}>
              <td>{row.implementation_name}</td>
              <td>{renderOutcomeBadge(row, "weak")}</td>
              <td>{renderOutcomeBadge(row, "repoforge")}</td>
            </tr>
          ))}
        </tbody>
      </table>

      {errorMsg && (
        <div
          style={{
            marginTop: "10px",
            padding: "8px 10px",
            borderRadius: "4px",
            background: "rgba(200, 58, 16, 0.18)",
            border: "1px solid #e5481b",
            color: "#ffd8cc",
            fontSize: "0.78rem",
          }}
        >
          {errorMsg}
        </div>
      )}

      <div className="arena-specimen-footer">
        <div style={{ display: "flex", alignItems: "center", gap: "8px", flexWrap: "wrap" }}>
          <label htmlFor="hero-gap-select" className="mono" style={{ fontSize: "0.75rem" }}>
            Click task:
          </label>
          <select
            id="hero-gap-select"
            value={selectedGap}
            onChange={(e) => setSelectedGap(e.target.value)}
            style={{
              background: "#1b1e23",
              color: "#f4f5f0",
              border: "1px solid #353c47",
              borderRadius: "4px",
              padding: "4px 8px",
              fontFamily: "var(--font-mono)",
              fontSize: "0.76rem",
            }}
          >
            <option value="GAP-01">GAP-01 · mutex_group</option>
            <option value="GAP-02">GAP-02 · requires</option>
            <option value="GAP-03">GAP-03 · help_group</option>
            <option value="GAP-04">GAP-04 · DURATION</option>
            <option value="GAP-05">GAP-05 · aliases</option>
          </select>
        </div>
        <div style={{ display: "flex", gap: "8px" }}>
          <button
            type="button"
            className="btn btn-sm btn-defect"
            onClick={handleRunLive}
            disabled={running}
          >
            {running ? <Loader2 size={14} className="spin" /> : <Play size={14} />}
            {running ? "Running pytest..." : "Run Live Pytest Proof"}
          </button>
          <button
            type="button"
            className="btn btn-sm"
            style={{ background: "#232830", color: "#f4f5f0", borderColor: "#3a424f" }}
            onClick={() => onOpenWorkbench(selectedGap)}
          >
            Inspect Diffs
          </button>
        </div>
      </div>
    </div>
  );
}
