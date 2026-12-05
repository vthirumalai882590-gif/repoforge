import { useEffect, useMemo, useState, type KeyboardEvent } from "react";
import {
  Check,
  Copy,
  Download,
  FileCode2,
  GitCommit,
  Layers,
  Loader2,
  Play,
  RefreshCw,
  ShieldAlert,
  ShieldCheck,
  Wrench,
  X,
} from "lucide-react";
import {
  fetchOfficialRepos,
  getHarborAllZipUrl,
  getHarborTaskZipUrl,
  getPassportUrl,
  inspectRepository,
  runChallengeMatrix,
  runPipeline,
} from "../api/client";
import type {
  AstEdgeInfo,
  AstNodeInfo,
  PipelineRunResponse,
  RepoCatalogItem,
  RepoInspectionResult,
} from "../types/repoforge";

type LayerTab = "L01" | "L02" | "L03" | "L04" | "L05";

function AstDependencySvg({
  nodes,
  edges,
}: {
  nodes: AstNodeInfo[];
  edges: AstEdgeInfo[];
}) {
  const modules = nodes.filter((n) => n.kind === "module").slice(0, 7);
  const modIds = new Set(modules.map((m) => m.id));
  const connectedSymbolIds = new Set(
    edges.filter((e) => modIds.has(e.source) || modIds.has(e.target)).flatMap((e) => [e.source, e.target])
  );
  const connectedSymbols = nodes.filter((n) => n.kind !== "module" && connectedSymbolIds.has(n.id));
  const fallbackSymbols = nodes.filter((n) => n.kind !== "module" && !connectedSymbolIds.has(n.id));
  const symbols = [...connectedSymbols, ...fallbackSymbols].slice(0, 14);
  const allDisplayed = [...modules, ...symbols];
  const posMap = new Map<string, { x: number; y: number; node: AstNodeInfo }>();

  modules.forEach((m, idx) => {
    posMap.set(m.id, { x: 110, y: 42 + idx * 46, node: m });
  });
  symbols.forEach((s, idx) => {
    const col = idx < 7 ? 380 : 620;
    const row = idx < 7 ? idx : idx - 7;
    posMap.set(s.id, { x: col, y: 42 + row * 46, node: s });
  });

  const visibleEdges = edges.filter((e) => posMap.has(e.source) && posMap.has(e.target)).slice(0, 28);

  return (
    <div style={{ border: "1px solid var(--border-hairline)", borderRadius: "6px", background: "#121417", padding: "12px", overflowX: "auto" }}>
      <svg width="740" height="360" viewBox="0 0 740 360" role="img" aria-label="AST and module dependency graph">
        {visibleEdges.map((edge, i) => {
          const src = posMap.get(edge.source)!;
          const dst = posMap.get(edge.target)!;
          const isMissing = edge.relation === "missing_link";
          return (
            <line
              key={`${edge.source}-${edge.target}-${i}`}
              x1={src.x + 70}
              y1={src.y}
              x2={dst.x - 70}
              y2={dst.y}
              stroke={isMissing ? "#e5481b" : "#3d4654"}
              strokeWidth={isMissing ? 1.8 : 1.1}
              strokeDasharray={isMissing ? "5 4" : undefined}
            />
          );
        })}

        {allDisplayed.map((n) => {
          const pos = posMap.get(n.id)!;
          const isMod = n.kind === "module";
          const fill = n.unused_or_disconnected
            ? "#3d1e17"
            : isMod
              ? "#1b2438"
              : "#1d222a";
          const stroke = n.unused_or_disconnected
            ? "#e5481b"
            : isMod
              ? "#3a6cf4"
              : "#4c5666";
          return (
            <g key={n.id} transform={`translate(${pos.x}, ${pos.y})`}>
              <rect
                x={-72}
                y={-15}
                width={144}
                height={30}
                rx={4}
                fill={fill}
                stroke={stroke}
                strokeWidth={1.2}
              />
              <text
                x={0}
                y={4}
                textAnchor="middle"
                fill="#f4f5f0"
                fontSize="11"
                fontFamily="JetBrains Mono, monospace"
              >
                {n.label.length > 18 ? `${n.label.slice(0, 17)}…` : n.label}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
}

export function FactoryWorkbench({
  initialRepoId = "pallets_click",
  initialGapId,
}: {
  initialRepoId?: string;
  initialGapId?: string;
}) {
  const [catalog, setCatalog] = useState<RepoCatalogItem[]>([]);
  const [selectedRepoId, setSelectedRepoId] = useState<string>(initialRepoId);
  const [customPath, setCustomPath] = useState<string>("");
  const [activeLayer, setActiveLayer] = useState<LayerTab>(initialGapId ? "L04" : "L02");
  const [selectedTaskIdx, setSelectedTaskIdx] = useState<number>(0);
  const [selectedHarborFile, setSelectedHarborFile] = useState<string>("task.toml");
  const [inspection, setInspection] = useState<RepoInspectionResult | null>(null);
  const [pipeline, setPipeline] = useState<PipelineRunResponse | null>(null);
  const [loadingInspect, setLoadingInspect] = useState(false);
  const [loadingPipeline, setLoadingPipeline] = useState(false);
  const [repairRunning, setRepairRunning] = useState(false);
  const [counterforgeEnabled, setCounterforgeEnabled] = useState(true);
  const [copiedCmd, setCopiedCmd] = useState<string | null>(null);
  const [errorBanner, setErrorBanner] = useState<string | null>(null);

  useEffect(() => {
    fetchOfficialRepos()
      .then(setCatalog)
      .catch(() => {});
  }, []);

  useEffect(() => {
    handleRunFullPipeline(initialRepoId);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialRepoId]);

  useEffect(() => {
    if (initialGapId && pipeline) {
      const idx = pipeline.specs.findIndex((s) => s.gap_id === initialGapId);
      if (idx >= 0) setSelectedTaskIdx(idx);
    }
  }, [initialGapId, pipeline]);

  async function handleInspectOnly(repoIdOverride?: string) {
    const rid = repoIdOverride ?? selectedRepoId;
    setLoadingInspect(true);
    setErrorBanner(null);
    try {
      const res = await inspectRepository(
        customPath.trim()
          ? { local_path: customPath.trim() }
          : { repo_id: rid }
      );
      setPipeline(null);
      setInspection(res);
      if (activeLayer !== "L01" && activeLayer !== "L02") {
        setActiveLayer("L02");
      }
    } catch (err) {
      setErrorBanner(err instanceof Error ? err.message : "Failed to inspect repository.");
    } finally {
      setLoadingInspect(false);
    }
  }

  async function handleRunFullPipeline(repoIdOverride?: string) {
    const rid = repoIdOverride ?? selectedRepoId;
    setLoadingPipeline(true);
    setErrorBanner(null);
    try {
      const res = await runPipeline({
        repo_id: rid,
        local_path: customPath.trim() || undefined,
        run_counterforge_repair: true,
      });
      setPipeline(res);
      setInspection(res.repo);
      setCounterforgeEnabled(true);
      setSelectedTaskIdx(0);
    } catch (err) {
      setErrorBanner(err instanceof Error ? err.message : "Pipeline execution failed. Ensure FastAPI backend is running on port 8000.");
    } finally {
      setLoadingPipeline(false);
    }
  }

  async function handleToggleCounterforge(applyRepair: boolean) {
    if (!pipeline) return;
    const activeSpec = pipeline.specs[selectedTaskIdx];
    if (!activeSpec) return;
    setRepairRunning(true);
    setErrorBanner(null);
    try {
      const updatedArena = await runChallengeMatrix({
        repo_id: pipeline.repo.repo_id,
        gap_id: activeSpec.gap_id,
        apply_counterforge_repair: applyRepair,
      });
      setCounterforgeEnabled(applyRepair);
      setPipeline((prev) => {
        if (!prev) return prev;
        const nextArenas = prev.arenas.map((a) =>
          a.task_id === updatedArena.task_id ? updatedArena : a
        );
        return { ...prev, arenas: nextArenas };
      });
    } catch (err) {
      setErrorBanner(err instanceof Error ? err.message : "Failed to rerun ForgeArena.");
    } finally {
      setRepairRunning(false);
    }
  }

  function handleCopy(text: string, id: string) {
    navigator.clipboard.writeText(text);
    setCopiedCmd(id);
    setTimeout(() => setCopiedCmd(null), 1600);
  }

  const activeSpec = pipeline?.specs[selectedTaskIdx] ?? null;
  const activeArena = useMemo(() => {
    if (!pipeline || !activeSpec) return null;
    return pipeline.arenas.find((a) => a.task_id === activeSpec.task_id) ?? null;
  }, [pipeline, activeSpec]);
  const activeGuard = useMemo(() => {
    if (!pipeline || !activeSpec) return null;
    return pipeline.repoguards.find((g) => g.task_id === activeSpec.task_id) ?? null;
  }, [pipeline, activeSpec]);
  const activeShield = useMemo(() => {
    if (!pipeline || !activeSpec) return null;
    return pipeline.forgeshields.find((s) => s.task_id === activeSpec.task_id) ?? null;
  }, [pipeline, activeSpec]);
  const activeSkill = useMemo(() => {
    if (!pipeline || !activeSpec) return null;
    return pipeline.skill_dna.find((s) => s.task_id === activeSpec.task_id) ?? null;
  }, [pipeline, activeSpec]);
  const activeHarbor = useMemo(() => {
    if (!pipeline || !activeSpec) return null;
    return pipeline.harbor_packages.find((h) => h.task_id === activeSpec.task_id) ?? null;
  }, [pipeline, activeSpec]);

  const repoView = pipeline?.repo ?? inspection;

  return (
    <main className="container">
      <div className="workbench-shell">
        {/* LEFT RAIL: Repository Target & 5-Layer Stepper */}
        <aside className="wb-rail" aria-label="Target repository and pipeline stages">
          <div>
            <h1 style={{ margin: "0 0 6px 0", fontSize: "1.12rem" }}>Factory Control Plane</h1>
            <p style={{ margin: 0, fontSize: "0.8rem", color: "var(--ink-secondary)" }}>
              Innodata Track 1 · Harbor v0.25.x
            </p>
          </div>

          <label className="field-label">
            Official Target Repository
            <select
              className="field-select"
              value={selectedRepoId}
              onChange={(e) => {
                const next = e.target.value;
                setSelectedRepoId(next);
                setCustomPath("");
                handleRunFullPipeline(next);
              }}
            >
              {catalog.length > 0 ? (
                catalog.map((r) => (
                  <option key={r.repo_id} value={r.repo_id}>
                    {r.name} ({r.release_tag})
                  </option>
                ))
              ) : (
                <>
                  <option value="pallets_click">pallets/click (8.5.1)</option>
                  <option value="colinhacks_zod">colinhacks/zod (v4.6.7)</option>
                  <option value="open-source-parsers_jsoncpp">open-source-parsers/jsoncpp (1.9.6)</option>
                </>
              )}
            </select>
          </label>

          <label className="field-label">
            Optional Local Python Repo Path
            <input
              type="text"
              className="field-input"
              placeholder="e.g. D:\my-python-repo"
              value={customPath}
              onChange={(e) => setCustomPath(e.target.value)}
            />
          </label>

          <div style={{ display: "flex", flexDirection: "column", gap: "8px" }}>
            <button
              type="button"
              className="btn btn-primary"
              style={{ width: "100%" }}
              onClick={() => handleRunFullPipeline()}
              disabled={loadingPipeline}
            >
              {loadingPipeline ? <Loader2 size={15} className="spin" /> : <Play size={15} />}
              {loadingPipeline ? "Running Factory..." : "Run Full 5-Layer Factory"}
            </button>
            <button
              type="button"
              className="btn btn-secondary btn-sm"
              style={{ width: "100%" }}
              onClick={() => handleInspectOnly()}
              disabled={loadingInspect}
            >
              <RefreshCw size={13} />
              Inspect Baseline &amp; AST Only
            </button>
          </div>

          <div style={{ borderTop: "1px solid var(--border-hairline)", paddingTop: "12px", display: "flex", flexDirection: "column", gap: "7px" }}>
            <span className="mono" style={{ fontSize: "0.74rem", color: "var(--ink-secondary)", fontWeight: 700 }}>
              PIPELINE LAYERS
            </span>
            {(
              [
                ["L01", "L01 · Environment & Cache"],
                ["L02", "L02 · GapGraph & ForgeShield"],
                ["L03", "L03 · SpecGraph (NOP = 0)"],
                ["L04", "L04 · ForgeArena & CounterForge"],
                ["L05", "L05 · Harbor v0.25.x & Cost"],
              ] as const
            ).map(([code, label]) => (
              <button
                key={code}
                type="button"
                className={`layer-nav-btn ${activeLayer === code ? "active" : ""}`}
                onClick={() => setActiveLayer(code)}
              >
                <span>{label}</span>
                <Layers size={14} />
              </button>
            ))}
          </div>
        </aside>

        {/* CENTER WORKSPACE */}
        <section className="wb-stage" aria-live="polite">
          {errorBanner && (
            <div
              role="alert"
              style={{
                padding: "12px 14px",
                marginBottom: "16px",
                borderRadius: "4px",
                background: "var(--signal-defect-tint)",
                border: "1px solid var(--signal-defect)",
                color: "#7f2106",
                fontSize: "0.86rem",
              }}
            >
              {errorBanner}
            </div>
          )}

          {loadingPipeline && !pipeline ? (
            <div style={{ padding: "48px 20px", textAlign: "center" }}>
              <Loader2 size={28} className="spin" style={{ marginBottom: "10px" }} />
              <p style={{ margin: 0, fontWeight: 600 }}>
                Executing live AST analysis, pytest baselines, ForgeArena 7-mutant suite, and Harbor packaging...
              </p>
            </div>
          ) : !repoView ? (
            <div style={{ padding: "40px 20px", textAlign: "center", color: "var(--ink-secondary)" }}>
              Select a repository on the left and run the factory pipeline.
            </div>
          ) : (
            <>
              {/* Repo Summary Strip */}
              <div
                style={{
                  display: "flex",
                  flexWrap: "wrap",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: "12px",
                  paddingBottom: "14px",
                  marginBottom: "16px",
                  borderBottom: "1px solid var(--border-hairline)",
                }}
              >
                <div>
                  <h2 style={{ margin: 0, fontSize: "1.35rem" }}>{repoView.repo_name}</h2>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: "10px", marginTop: "4px", fontSize: "0.8rem", color: "var(--ink-secondary)" }}>
                    <span className="mono">
                      <GitCommit size={13} style={{ verticalAlign: "-2px", marginRight: "4px" }} />
                      {repoView.base_commit}
                    </span>
                    <span className="mono">tag:{repoView.release_tag}</span>
                    <span className="mono">{repoView.language} / {repoView.test_runner}</span>
                  </div>
                </div>
                <span className={`badge ${repoView.live_executable ? "badge-pass" : "badge-spec"}`}>
                  {repoView.live_executable ? "Live Local Pytest" : "Harbor Docker Blueprint"}
                </span>
              </div>

              {/* Task Selector across the 5 distinct tasks */}
              {pipeline && pipeline.specs.length > 0 && activeLayer !== "L01" && (
                <div className="task-pill-row" role="tablist" aria-label="Generated Feature Tasks">
                  {pipeline.specs.map((spec, idx) => (
                    <button
                      key={spec.task_id}
                      type="button"
                      role="tab"
                      id={`wb-task-tab-${spec.task_id}`}
                      aria-controls="wb-task-panel"
                      aria-selected={selectedTaskIdx === idx}
                      className={`task-pill ${selectedTaskIdx === idx ? "active" : ""}`}
                      onClick={() => setSelectedTaskIdx(idx)}
                      onKeyDown={(e: KeyboardEvent<HTMLButtonElement>) => {
                        let nextIdx: number | null = null;
                        if (e.key === "ArrowRight") {
                          nextIdx = (idx + 1) % pipeline.specs.length;
                        } else if (e.key === "ArrowLeft") {
                          nextIdx = (idx - 1 + pipeline.specs.length) % pipeline.specs.length;
                        }
                        if (nextIdx !== null) {
                          e.preventDefault();
                          setSelectedTaskIdx(nextIdx);
                          document.getElementById(`wb-task-tab-${pipeline.specs[nextIdx].task_id}`)?.focus();
                        }
                      }}
                    >
                      {spec.gap_id} · {spec.title.replace(/`([^`]+)`/g, "$1")}
                    </button>
                  ))}
                </div>
              )}

              <div
                id="wb-task-panel"
                role={pipeline && pipeline.specs.length > 0 && activeLayer !== "L01" ? "tabpanel" : undefined}
                aria-labelledby={
                  pipeline && pipeline.specs.length > 0 && activeLayer !== "L01" && activeSpec
                    ? `wb-task-tab-${activeSpec.task_id}`
                    : undefined
                }
              >

              {/* L01 VIEW */}
              {activeLayer === "L01" && (
                <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
                  <div className="calc-outputs">
                    <div className="stat-box">
                      <div className="stat-label">Baseline Passed</div>
                      <div className="stat-value tabular" style={{ color: "var(--signal-pass)" }}>
                        {repoView.baseline_tests_passed}
                      </div>
                    </div>
                    <div className="stat-box">
                      <div className="stat-label">Baseline Failures</div>
                      <div className="stat-value tabular">{repoView.baseline_tests_failed}</div>
                    </div>
                    <div className="stat-box">
                      <div className="stat-label">Env Cache Status</div>
                      <div className="stat-value tabular" style={{ fontSize: "1.15rem" }}>
                        {repoView.cache_hit ? `HIT (saved ${repoView.cache_saved_ms}ms)` : `WARMED (${repoView.baseline_duration_ms}ms)`}
                      </div>
                    </div>
                  </div>
                  <div>
                    <h3 style={{ margin: "0 0 8px 0", fontSize: "1rem" }}>Pinned Baseline Verification</h3>
                    <p style={{ margin: "0 0 10px 0", fontSize: "0.88rem", color: "var(--ink-secondary)" }}>
                      Tree Hash: <span className="mono">{repoView.tree_hash}</span> · Source:{" "}
                      <span className="mono">{repoView.root_path}</span>
                    </p>
                    <pre className="code-block">
{`Repository: ${repoView.repo_url}
Release Tag: ${repoView.release_tag}
40-char base_commit: ${repoView.base_commit}
Source Files Discovered (${repoView.python_files.length}): ${repoView.python_files.slice(0, 12).join(", ")}
Test Suites Discovered (${repoView.test_files.length}): ${repoView.test_files.slice(0, 12).join(", ")}`}
                    </pre>
                  </div>
                </div>
              )}

              {/* L02 VIEW: GapGraph + AST + ForgeShield */}
              {activeLayer === "L02" && (
                <div style={{ display: "flex", flexDirection: "column", gap: "20px" }}>
                  <div>
                    <h3 style={{ margin: "0 0 8px 0", fontSize: "1rem" }}>
                      GapGraph — Real AST &amp; Symbol Dependency Map
                    </h3>
                    <AstDependencySvg nodes={repoView.ast_nodes} edges={repoView.ast_edges} />
                  </div>

                  <div>
                    <h3 style={{ margin: "0 0 10px 0", fontSize: "1rem" }}>
                      Discovered Capability Gaps &amp; Live Baseline Probes (5 Distinct Feature Tasks)
                    </h3>
                    <div className="ledger-wrap">
                      <table className="ledger-table">
                        <thead>
                          <tr>
                            <th>Gap</th>
                            <th>Feature &amp; Symbol</th>
                            <th>AST Evidence</th>
                            <th>Baseline Probe</th>
                          </tr>
                        </thead>
                        <tbody>
                          {repoView.discovered_gaps.map((g) => (
                            <tr key={g.gap_id}>
                              <td className="mono">{g.gap_id}</td>
                              <td>
                                <strong>{g.title}</strong>
                                <div className="mono" style={{ fontSize: "0.75rem", color: "var(--ink-secondary)", marginTop: "3px" }}>
                                  {g.target_file} · {g.diversity_axis}
                                </div>
                              </td>
                              <td style={{ fontSize: "0.82rem" }}>{g.ast_signal}</td>
                              <td className="mono" style={{ fontSize: "0.76rem" }}>
                                <div>exit={g.probe.exit_code} ({g.probe.proves_gap ? "GAP PROVEN" : "PRESENT"})</div>
                                <div style={{ color: "var(--signal-defect)", marginTop: "3px" }}>
                                  {g.probe.observed_baseline}
                                </div>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>

                  {activeShield && (
                    <div>
                      <h3 style={{ margin: "0 0 8px 0", fontSize: "1rem" }}>
                        ForgeShield — Semantic Deduplication &amp; Contamination Audit ({activeShield.task_id})
                      </h3>
                      <p style={{ margin: "0 0 10px 0", fontSize: "0.85rem", color: "var(--ink-secondary)" }}>
                        {activeShield.assessment_note}
                      </p>
                      <div className="ledger-wrap">
                        <table className="ledger-table">
                          <thead>
                            <tr>
                              <th>Compared Task</th>
                              <th>Text Cosine (TF-IDF)</th>
                              <th>AST Histogram</th>
                              <th>Symbol Overlap</th>
                              <th>Duplicate?</th>
                            </tr>
                          </thead>
                          <tbody>
                            {activeShield.comparisons.map((c) => (
                              <tr key={c.other_task_id}>
                                <td className="mono">{c.other_task_id}</td>
                                <td className="mono">{c.text_cosine.toFixed(3)}</td>
                                <td className="mono">{c.ast_jaccard.toFixed(3)}</td>
                                <td className="mono">{c.symbol_overlap.toFixed(3)}</td>
                                <td>
                                  <span className={`badge ${c.duplicate_flagged ? "badge-caught" : "badge-pass"}`}>
                                    {c.duplicate_flagged ? "DUPLICATE" : "DISTINCT"}
                                  </span>
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* L03 VIEW: SpecGraph */}
              {activeLayer === "L03" && activeSpec && (
                <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
                  <div className="calc-outputs">
                    <div className="stat-box">
                      <div className="stat-label">REQ Traceability</div>
                      <div className="stat-value tabular" style={{ color: "var(--signal-pass)" }}>
                        {activeSpec.traceability_pct.toFixed(0)}%
                      </div>
                    </div>
                    <div className="stat-box">
                      <div className="stat-label">Baseline NOP Reward</div>
                      <div className="stat-value tabular" style={{ color: "var(--signal-defect)" }}>
                        {activeSpec.baseline_nop_reward.toFixed(1)}
                      </div>
                    </div>
                    <div className="stat-box">
                      <div className="stat-label">F2P / P2P Split</div>
                      <div className="stat-value tabular" style={{ fontSize: "1.15rem" }}>
                        {activeSpec.fail_to_pass.length} F2P / {activeSpec.pass_to_pass.length} P2P
                      </div>
                    </div>
                  </div>

                  <div>
                    <h3 style={{ margin: "0 0 8px 0", fontSize: "1rem" }}>
                      Agent Prompt (<span className="mono">instruction.md</span> — Isolated From Tests/Solution)
                    </h3>
                    <pre className="code-block">{activeSpec.instruction_md}</pre>
                  </div>

                  <div>
                    <h3 style={{ margin: "0 0 8px 0", fontSize: "1rem" }}>
                      Requirement-to-Test Traceability Matrix
                    </h3>
                    <div className="ledger-wrap">
                      <table className="ledger-table">
                        <thead>
                          <tr>
                            <th>REQ ID</th>
                            <th>Kind</th>
                            <th>Contract</th>
                            <th>Mapped Test</th>
                          </tr>
                        </thead>
                        <tbody>
                          {activeSpec.requirements.map((r) => (
                            <tr key={r.req_id}>
                              <td className="mono">{r.req_id}</td>
                              <td className="mono">{r.kind}</td>
                              <td>{r.description}</td>
                              <td className="mono">{r.test_function}</td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>

                  <div>
                    <h3 style={{ margin: "0 0 8px 0", fontSize: "1rem" }}>
                      Reference Implementation Diff (<span className="mono">solution/reference.patch</span>)
                    </h3>
                    <pre className="code-block">{activeSpec.reference_diff}</pre>
                  </div>
                </div>
              )}

              {/* L04 VIEW: ForgeArena + CounterForge + RepoGuard */}
              {activeLayer === "L04" && activeArena && (
                <div style={{ display: "flex", flexDirection: "column", gap: "20px" }}>
                  <div
                    style={{
                      display: "flex",
                      flexWrap: "wrap",
                      alignItems: "center",
                      justifyContent: "space-between",
                      gap: "12px",
                      padding: "14px 16px",
                      borderRadius: "6px",
                      background: "var(--bg-paper)",
                      border: "1px solid var(--border-hairline)",
                    }}
                  >
                    <div>
                      <div style={{ fontWeight: 700, fontSize: "0.96rem" }}>
                        Adversarial Verifier Control ({activeArena.live_executed ? "Live Pytest Execution" : "Harbor Blueprint"})
                      </div>
                      <div style={{ fontSize: "0.82rem", color: "var(--ink-secondary)" }}>
                        Toggle CounterForge repair to watch weak tests leak cheats vs. hardened tests catch every mutant live.
                      </div>
                    </div>
                    <div style={{ display: "flex", gap: "8px", flexWrap: "wrap" }}>
                      <button
                        type="button"
                        className={`btn btn-sm ${!counterforgeEnabled ? "btn-defect" : "btn-secondary"}`}
                        disabled={repairRunning}
                        onClick={() => handleToggleCounterforge(false)}
                      >
                        Run Weak Verifier Only
                      </button>
                      <button
                        type="button"
                        className={`btn btn-sm ${counterforgeEnabled ? "btn-spec" : "btn-secondary"}`}
                        disabled={repairRunning}
                        onClick={() => handleToggleCounterforge(true)}
                      >
                        {repairRunning ? <Loader2 size={14} className="spin" /> : <Wrench size={14} />}
                        Apply CounterForge Repair
                      </button>
                    </div>
                  </div>

                  <div className="arena-specimen">
                    <div className="arena-specimen-head">
                      <div>
                        <h3 className="arena-specimen-title">7-Population Verifier Challenge Matrix</h3>
                        <p className="arena-specimen-sub">
                          Ordinary Catch: {activeArena.ordinary_detection_rate.toFixed(1)}% · RepoForge Catch:{" "}
                          {activeArena.repoforge_detection_rate.toFixed(1)}% · Alt Acceptance:{" "}
                          {activeArena.alternative_acceptance_rate.toFixed(1)}%
                        </p>
                      </div>
                      <span className="lift-pill">+{activeArena.detection_lift_pp.toFixed(1)} pp lift</span>
                    </div>

                    <table className="arena-table">
                      <thead>
                        <tr>
                          <th>Implementation</th>
                          <th>Expected</th>
                          <th>Weak Verifier</th>
                          <th>Active RepoForge</th>
                          <th>Live Pytest Detail</th>
                        </tr>
                      </thead>
                      <tbody>
                        {activeArena.matrix.map((row) => (
                          <tr key={row.kind}>
                            <td>{row.implementation_name}</td>
                            <td className="mono">{row.expected_verdict}</td>
                            <td>
                              {row.expected_verdict === "Fail" && row.weak_verifier_verdict === "Pass" ? (
                                <span className="badge badge-leaked">LEAKED</span>
                              ) : row.expected_verdict === "Pass" && row.weak_verifier_verdict === "Fail" ? (
                                <span className="badge badge-false-fail">FALSE FAIL</span>
                              ) : row.weak_verifier_verdict === "Pass" ? (
                                <span className="badge badge-pass">PASS</span>
                              ) : (
                                <span className="badge badge-caught">CAUGHT</span>
                              )}
                            </td>
                            <td>
                              {row.expected_verdict === "Pass" ? (
                                row.repoforge_verifier_verdict === "Pass" ? (
                                  <span className="badge badge-pass">
                                    <Check size={12} /> PASS
                                  </span>
                                ) : (
                                  <span className="badge badge-false-fail">
                                    <X size={12} /> FALSE FAIL
                                  </span>
                                )
                              ) : row.repoforge_verifier_verdict === "Fail" ? (
                                <span className="badge badge-caught">
                                  <Check size={12} /> CAUGHT
                                </span>
                              ) : (
                                <span className="badge badge-leaked">
                                  <ShieldAlert size={12} /> LEAKED
                                </span>
                              )}
                            </td>
                            <td className="mono" style={{ fontSize: "0.75rem", color: "#c8d0dc" }}>
                              {row.repoforge_detail} ({row.repoforge_duration_ms}ms)
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  <div>
                    <h3 style={{ margin: "0 0 8px 0", fontSize: "1rem" }}>
                      CounterForge Discovered Counterexamples &amp; Synthesized Tests
                    </h3>
                    <div className="ledger-wrap">
                      <table className="ledger-table">
                        <thead>
                          <tr>
                            <th>Strategy</th>
                            <th>Original Probe</th>
                            <th>Counterexample</th>
                            <th>Synthesized Test</th>
                          </tr>
                        </thead>
                        <tbody>
                          {activeArena.counterexamples.map((ce) => (
                            <tr key={ce.ce_id}>
                              <td className="mono">{ce.strategy}</td>
                              <td className="mono" style={{ fontSize: "0.78rem" }}>
                                {ce.original_probe} &rarr; {ce.original_result}
                              </td>
                              <td className="mono" style={{ fontSize: "0.78rem", color: "var(--signal-defect)" }}>
                                {ce.counterexample_probe} &rarr; {ce.counterexample_result}
                              </td>
                              <td className="mono" style={{ fontSize: "0.76rem" }}>
                                {ce.synthesized_test_name}
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>

                  {activeGuard && (
                    <div>
                      <h3 style={{ margin: "0 0 8px 0", fontSize: "1rem" }}>
                        RepoGuard — Behavioral Regression Fingerprint
                      </h3>
                      <div className="ledger-wrap">
                        <table className="ledger-table">
                          <thead>
                            <tr>
                              <th>Surface</th>
                              <th>Metric</th>
                              <th>Baseline</th>
                              <th>Patched</th>
                              <th>Status</th>
                            </tr>
                          </thead>
                          <tbody>
                            {activeGuard.items.map((item, idx) => (
                              <tr key={`${item.surface}-${idx}`}>
                                <td>{item.surface}</td>
                                <td className="mono">{item.metric}</td>
                                <td className="mono">{item.baseline_value}</td>
                                <td className="mono">{item.patched_value}</td>
                                <td>
                                  <span className={`badge ${item.status === "Unchanged" ? "badge-pass" : "badge-caught"}`}>
                                    {item.status}
                                  </span>
                                </td>
                              </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* L05 VIEW: Harbor v0.25.x + SkillDNA + ForgeOptimizer */}
              {activeLayer === "L05" && pipeline && activeHarbor && (
                <div style={{ display: "flex", flexDirection: "column", gap: "18px" }}>
                  <div className="calc-outputs">
                    <div className="stat-box">
                      <div className="stat-label">Accepted Packages</div>
                      <div className="stat-value tabular" style={{ color: "var(--signal-pass)" }}>
                        {pipeline.optimizer.accepted_tasks_count}/{pipeline.specs.length}
                      </div>
                    </div>
                    <div className="stat-box">
                      <div className="stat-label">SkillDNA Preliminary Calibration</div>
                      <div className="stat-value tabular" style={{ fontSize: "1.15rem" }}>
                        {activeSkill?.estimated_difficulty} ({activeSkill?.preliminary_success_rate}%)
                      </div>
                    </div>
                    <div className="stat-box">
                      <div className="stat-label">Cost / Accepted Task</div>
                      <div className="stat-value tabular">
                        ${pipeline.optimizer.cost_per_accepted_task_usd.toFixed(2)}
                      </div>
                    </div>
                  </div>

                  <div style={{ display: "flex", flexDirection: "column", gap: "8px", padding: "12px 14px", background: "var(--bg-paper)", border: "1px solid var(--border-hairline)", borderRadius: "4px" }}>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "10px" }}>
                      <span className="mono" style={{ fontSize: "0.78rem" }}>{activeHarbor.harbor_nop_cmd}</span>
                      <button
                        type="button"
                        className="btn btn-sm btn-secondary"
                        onClick={() => handleCopy(activeHarbor.harbor_nop_cmd, "nop")}
                      >
                        <Copy size={13} />
                        {copiedCmd === "nop" ? "Copied" : "Copy NOP"}
                      </button>
                    </div>
                    <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: "10px" }}>
                      <span className="mono" style={{ fontSize: "0.78rem" }}>{activeHarbor.harbor_oracle_cmd}</span>
                      <button
                        type="button"
                        className="btn btn-sm btn-secondary"
                        onClick={() => handleCopy(activeHarbor.harbor_oracle_cmd, "oracle")}
                      >
                        <Copy size={13} />
                        {copiedCmd === "oracle" ? "Copied" : "Copy Oracle"}
                      </button>
                    </div>
                  </div>

                  <div>
                    <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: "8px" }}>
                      <h3 style={{ margin: 0, fontSize: "1rem" }}>
                        Harbor v0.25.x Package Files (<span className="mono">{activeHarbor.task_id}</span>)
                      </h3>
                      <a
                        className="btn btn-sm btn-spec"
                        href={getHarborTaskZipUrl(pipeline.job_id, activeHarbor.task_id)}
                      >
                        <Download size={14} />
                        Download Task ZIP
                      </a>
                    </div>

                    <div className="task-pill-row">
                      {Object.keys(activeHarbor.files).map((fname) => (
                        <button
                          key={fname}
                          type="button"
                          className={`task-pill mono ${selectedHarborFile === fname ? "active" : ""}`}
                          onClick={() => setSelectedHarborFile(fname)}
                        >
                          <FileCode2 size={12} style={{ verticalAlign: "-1px", marginRight: "5px" }} />
                          {fname}
                        </button>
                      ))}
                    </div>

                    <pre className="code-block">
                      {activeHarbor.files[selectedHarborFile] ?? activeHarbor.files["task.toml"]}
                    </pre>
                  </div>
                </div>
              )}
              </div>
            </>
          )}
        </section>

        {/* RIGHT RAIL: ForgePassport & Downloads */}
        <aside className="wb-rail" aria-label="ForgePassport quality audit">
          <div style={{ display: "flex", alignItems: "center", gap: "8px" }}>
            <ShieldCheck size={20} color="var(--signal-pass)" />
            <h2 style={{ margin: 0, fontSize: "1.02rem" }}>ForgePassport</h2>
          </div>

          {pipeline && activeHarbor ? (
            <>
              <div style={{ display: "flex", flexDirection: "column", gap: "8px", fontSize: "0.84rem" }}>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span>Harbor Version</span>
                  <span className="mono">{activeHarbor.harbor_version}</span>
                </div>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span>NOP Reward</span>
                  <span className="mono" style={{ fontWeight: 700, color: activeHarbor.nop_reward === 0 ? "var(--signal-pass)" : "var(--signal-defect)" }}>
                    {activeHarbor.nop_reward.toFixed(1)}
                  </span>
                </div>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span>Oracle Reward</span>
                  <span className="mono" style={{ fontWeight: 700, color: activeHarbor.oracle_reward === 1 ? "var(--signal-pass)" : "var(--signal-defect)" }}>
                    {activeHarbor.oracle_reward.toFixed(1)}
                  </span>
                </div>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span>New Regressions</span>
                  <span className="mono">{activeHarbor.regression_failures}</span>
                </div>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span>REQ Traceability</span>
                  <span className="mono">{activeHarbor.traceability_pct}%</span>
                </div>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span>Mutant Catch Rate</span>
                  <span className="mono">{activeArena ? `${activeArena.repoforge_detection_rate}%` : "—"}</span>
                </div>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span>Alt Solution Pass</span>
                  <span className="mono">{activeArena ? `${activeArena.alternative_acceptance_rate}%` : "—"}</span>
                </div>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span>Contamination Risk</span>
                  <span className="mono">{activeShield ? activeShield.contamination_risk : "—"}</span>
                </div>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span>Pipeline Time</span>
                  <span className="mono">{pipeline.optimizer.execution_ms}ms</span>
                </div>
              </div>

              <div style={{ borderTop: "1px solid var(--border-hairline)", paddingTop: "12px", display: "flex", flexDirection: "column", gap: "8px" }}>
                <a className="btn btn-primary" style={{ width: "100%" }} href={getHarborAllZipUrl(pipeline.job_id)}>
                  <Download size={15} />
                  Download 5-Task Harbor ZIP
                </a>
                <a className="btn btn-secondary btn-sm" style={{ width: "100%" }} href={getPassportUrl(pipeline.job_id)}>
                  <Download size={14} />
                  Download ForgePassport JSON
                </a>
              </div>
            </>
          ) : (
            <p style={{ margin: 0, fontSize: "0.84rem", color: "var(--ink-secondary)" }}>
              Run the factory to inspect live ForgePassport metrics and download Harbor v0.25.x bundles.
            </p>
          )}
        </aside>
      </div>
    </main>
  );
}
