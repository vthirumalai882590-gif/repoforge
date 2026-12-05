import { useState, type KeyboardEvent } from "react";
import {
  ArrowRight,
  BadgeCheck,
  Check,
  Cpu,
  Flag,
  GitBranch,
  Lock,
  PackageCheck,
  ScanSearch,
  Server,
  ShieldCheck,
  TerminalSquare,
} from "lucide-react";
import {
  ARCHITECTURE_LAYERS,
  EIGHT_ENGINES,
  EXISTING_BENCHMARKS,
  ILLUSTRATIVE_FUNNEL,
  ROADMAP_LEVELS,
  TWELVE_PROBLEMS,
} from "../data/blueprintData";
import { VerifierMatrixCard } from "./VerifierMatrixCard";

export function ShowcasePage({
  onLaunchFactory,
}: {
  onLaunchFactory: (repoId?: string, gapId?: string) => void;
}) {
  const [activeLayer, setActiveLayer] = useState(0);
  const [activeEngine, setActiveEngine] = useState(EIGHT_ENGINES[2].id);
  const [problemFilter, setProblemFilter] = useState<"All" | "Critical" | "High">("All");

  // Interactive Verifier Improvement Experiment Calculator (Section 7 of spec)
  const [totalIncorrect, setTotalIncorrect] = useState<number>(10);
  const [ordinaryRejected, setOrdinaryRejected] = useState<number>(6);
  const [repoforgeRejected, setRepoforgeRejected] = useState<number>(9);
  const [totalCostUsd, setTotalCostUsd] = useState<number>(8.55);
  const [acceptedTasksCount, setAcceptedTasksCount] = useState<number>(5);

  const safeTotal = Math.max(1, totalIncorrect);
  const safeOrd = Math.min(safeTotal, Math.max(0, ordinaryRejected));
  const safeRf = Math.min(safeTotal, Math.max(0, repoforgeRejected));
  const ordinaryPct = (safeOrd / safeTotal) * 100;
  const repoforgePct = (safeRf / safeTotal) * 100;
  const liftPp = repoforgePct - ordinaryPct;
  const costPerAccepted = totalCostUsd / Math.max(1, acceptedTasksCount);

  const selectedEngineObj =
    EIGHT_ENGINES.find((e) => e.id === activeEngine) ?? EIGHT_ENGINES[0];

  const filteredProblems = TWELVE_PROBLEMS.filter(
    (p) => problemFilter === "All" || p.priority === problemFilter
  );

  const layerIcons = [Server, ScanSearch, Lock, Flag, BadgeCheck];

  function handleLayerKeyDown(e: KeyboardEvent<HTMLButtonElement>, idx: number) {
    let nextIdx: number | null = null;
    if (e.key === "ArrowRight") {
      nextIdx = (idx + 1) % ARCHITECTURE_LAYERS.length;
    } else if (e.key === "ArrowLeft") {
      nextIdx = (idx - 1 + ARCHITECTURE_LAYERS.length) % ARCHITECTURE_LAYERS.length;
    }
    if (nextIdx !== null) {
      e.preventDefault();
      setActiveLayer(nextIdx);
      document.getElementById(`layer-tab-${ARCHITECTURE_LAYERS[nextIdx].code}`)?.focus();
    }
  }

  function handleEngineKeyDown(e: KeyboardEvent<HTMLButtonElement>, idx: number) {
    let nextIdx: number | null = null;
    if (e.key === "ArrowDown" || e.key === "ArrowRight") {
      nextIdx = (idx + 1) % EIGHT_ENGINES.length;
    } else if (e.key === "ArrowUp" || e.key === "ArrowLeft") {
      nextIdx = (idx - 1 + EIGHT_ENGINES.length) % EIGHT_ENGINES.length;
    }
    if (nextIdx !== null) {
      e.preventDefault();
      const nextId = EIGHT_ENGINES[nextIdx].id;
      setActiveEngine(nextId);
      document.getElementById(`engine-tab-${nextId}`)?.focus();
    }
  }

  return (
    <main>
      {/* HERO: Approved Comp 1 Cleanroom Metrology Sheet */}
      <section className="hero-section">
        <div className="container">
          <div className="hero-grid">
            <div>
              <h1 className="hero-title">Test the tests themselves</h1>
              <p className="hero-subtitle">
                Autonomous SWE benchmark factory for Innodata Track 1: transform{" "}
                <span className="mono">pallets/click</span>,{" "}
                <span className="mono">colinhacks/zod</span>, or{" "}
                <span className="mono">jsoncpp</span> at verified release commits into
                five original, adversarially validated{" "}
                <span className="mono">Harbor v0.25.x</span> feature-development tasks.
              </p>

              <div className="hero-cta-row">
                <button
                  type="button"
                  className="btn btn-primary"
                  onClick={() => onLaunchFactory("pallets_click")}
                >
                  Launch Live Factory
                  <ArrowRight size={16} />
                </button>
                <a href="#verifier-proof" className="btn btn-secondary">
                  Inspect Verifier Proof
                </a>
              </div>

              <div className="hero-repo-strip" aria-label="Innodata Track 1 compulsory starter repositories">
                <span>Compulsory Track 1 targets:</span>
                <button
                  type="button"
                  className="repo-chip"
                  style={{ cursor: "pointer" }}
                  onClick={() => onLaunchFactory("pallets_click")}
                >
                  <GitBranch size={13} />
                  pallets/click@8.5.1
                </button>
                <button
                  type="button"
                  className="repo-chip"
                  style={{ cursor: "pointer" }}
                  onClick={() => onLaunchFactory("colinhacks_zod")}
                >
                  <GitBranch size={13} />
                  colinhacks/zod@v4.6.7
                </button>
                <button
                  type="button"
                  className="repo-chip"
                  style={{ cursor: "pointer" }}
                  onClick={() => onLaunchFactory("open-source-parsers_jsoncpp")}
                >
                  <GitBranch size={13} />
                  jsoncpp@1.9.6
                </button>
              </div>
            </div>

            <VerifierMatrixCard
              onOpenWorkbench={(gapId) => onLaunchFactory("pallets_click", gapId)}
            />
          </div>
        </div>

        {/* Fold Anchor Strip (Comp 1 Bottom Yield Bar) */}
        <div className="fold-strip">
          <div className="container">
            <div className="fold-strip-grid">
              <div className="fold-cell">
                <span className="fold-cell-title">01 GapGraph</span>
                <span className="fold-cell-meta">AST &amp; baseline probe discovery</span>
              </div>
              <div className="fold-cell">
                <span className="fold-cell-title">02 SpecGraph</span>
                <span className="fold-cell-meta">100% REQ-to-test contracts</span>
              </div>
              <div className="fold-cell">
                <span className="fold-cell-title">03 ForgeArena</span>
                <span className="fold-cell-meta">7-patch adversarial challenge</span>
              </div>
              <div className="fold-cell">
                <span className="fold-cell-title">04 CounterForge</span>
                <span className="fold-cell-meta">Permutation &amp; mutant repair</span>
              </div>
              <div className="fold-cell">
                <span className="fold-cell-title">05 Harbor v0.25.x</span>
                <span className="fold-cell-meta">NOP=0 · Oracle=1 · F2P/P2P</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* SECTION 2: Comp 2 Horizontal 5-Layer Architecture Schematic */}
      <section className="rf-section" id="architecture">
        <div className="container">
          <div className="section-header">
            <div>
              <h2 className="section-title">RepoForge 3.0 — Five-Layer Manufacturing Architecture</h2>
              <p className="section-lead">
                Instead of generating fragile prompts one-by-one, RepoForge manufactures auditable
                benchmark packages from pinned 40-character commits through progressive validation gates.
              </p>
            </div>
            <button
              type="button"
              className="btn btn-spec btn-sm"
              onClick={() => onLaunchFactory("pallets_click")}
            >
              Execute Live Pipeline
            </button>
          </div>

          <div className="schematic-shell">
            <div className="yield-bus" aria-label="Progressive Candidate Yield Bus">
              <span className="mono yield-bus-label">YIELD BUS // 20 &rarr; 14 &rarr; 10 &rarr; 8 &rarr; 6 &rarr; 5</span>
              <div className="yield-bus-track">
                <div className="yield-bus-seg" style={{ flex: 20 }}><span>20</span></div>
                <div className="yield-bus-seg" style={{ flex: 14 }}><span>14</span></div>
                <div className="yield-bus-seg" style={{ flex: 10 }}><span>10</span></div>
                <div className="yield-bus-seg" style={{ flex: 8 }}><span>8</span></div>
                <div className="yield-bus-seg" style={{ flex: 6 }}><span>6</span></div>
                <div className="yield-bus-seg final" style={{ flex: 5 }}><span>5</span></div>
              </div>
            </div>

            <div className="schematic-bar" role="tablist" aria-label="Pipeline Layers">
              {ARCHITECTURE_LAYERS.map((layer, idx) => {
                const Icon = layerIcons[idx];
                const accent =
                  idx === 2
                    ? "var(--signal-spec)"
                    : idx === 3
                      ? "var(--signal-defect)"
                      : idx === 4
                        ? "var(--signal-pass)"
                        : "var(--ink-primary)";
                return (
                  <button
                    key={layer.code}
                    type="button"
                    role="tab"
                    id={`layer-tab-${layer.code}`}
                    aria-controls="layer-detail-panel"
                    aria-selected={activeLayer === idx}
                    className={`schematic-node ${activeLayer === idx ? "active" : ""}`}
                    onClick={() => setActiveLayer(idx)}
                    onKeyDown={(e) => handleLayerKeyDown(e, idx)}
                  >
                    <span className="schematic-code" style={{ color: accent }}>
                      <span>{layer.code}</span>
                      <Icon size={14} color={accent} />
                    </span>
                    <span className="schematic-name">{layer.name}</span>
                    <ul className="schematic-modules">
                      {layer.modules.map((m) => (
                        <li key={m}>{m}</li>
                      ))}
                    </ul>
                  </button>
                );
              })}
            </div>

            <div
              className="schematic-detail"
              id="layer-detail-panel"
              role="tabpanel"
              aria-labelledby={`layer-tab-${ARCHITECTURE_LAYERS[activeLayer].code}`}
            >
              <div style={{ maxWidth: "74ch" }}>
                <strong className="mono" style={{ color: "#7ae2bf", marginRight: "10px" }}>
                  {ARCHITECTURE_LAYERS[activeLayer].code}
                </strong>
                <span>{ARCHITECTURE_LAYERS[activeLayer].summary}</span>
              </div>
              <span className="mono" style={{ fontSize: "0.78rem", color: "#a6b0bd" }}>
                ForgeOptimizer: Caching · Checkpoints · Cost Budget
              </span>
            </div>
          </div>
        </div>
      </section>

      {/* SECTION 3: Interactive Verifier Calculator + Comp 3 ForgeOptimizer Yield Funnel */}
      <section className="rf-section rf-section-alt" id="experiment-lab">
        <div className="container">
          <div className="section-header">
            <div>
              <h2 className="section-title">Make Superiority &amp; Manufacturing Cost Measurable</h2>
              <p className="section-lead">
                Interactive planning calculator paired with the progressive candidate validation funnel.
                Live measurements against <span className="mono">pallets/click</span> execute in the Factory Workbench.
              </p>
            </div>
          </div>

          <div className="two-col-asymmetric">
            <div className="panel-sheet">
              <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: "14px" }}>
                <h3 style={{ margin: 0, fontSize: "1.1rem" }}>Verifier Improvement Experiment</h3>
                <span className="badge badge-neutral">Illustrative Planning Model</span>
              </div>

              <div className="calc-inputs">
                <label className="field-label">
                  Incorrect mutants
                  <input
                    type="number"
                    min={1}
                    max={500}
                    className="field-input"
                    value={totalIncorrect}
                    onChange={(e) => setTotalIncorrect(Number(e.target.value) || 1)}
                  />
                </label>
                <label className="field-label">
                  Ordinary caught
                  <input
                    type="number"
                    min={0}
                    max={totalIncorrect}
                    className="field-input"
                    value={ordinaryRejected}
                    onChange={(e) => setOrdinaryRejected(Number(e.target.value) || 0)}
                  />
                </label>
                <label className="field-label">
                  RepoForge caught
                  <input
                    type="number"
                    min={0}
                    max={totalIncorrect}
                    className="field-input"
                    value={repoforgeRejected}
                    onChange={(e) => setRepoforgeRejected(Number(e.target.value) || 0)}
                  />
                </label>
              </div>

              <div className="calc-outputs" style={{ marginBottom: "18px" }}>
                <div className="stat-box">
                  <div className="stat-label">Ordinary verifier</div>
                  <div className="stat-value tabular">{ordinaryPct.toFixed(1)}%</div>
                </div>
                <div className="stat-box">
                  <div className="stat-label">RepoForge verifier</div>
                  <div className="stat-value tabular" style={{ color: "var(--signal-pass)" }}>
                    {repoforgePct.toFixed(1)}%
                  </div>
                </div>
                <div className="stat-box">
                  <div className="stat-label">Detection lift</div>
                  <div className="stat-value tabular" style={{ color: "var(--signal-spec)" }}>
                    {liftPp >= 0 ? "+" : ""}
                    {liftPp.toFixed(1)} pp
                  </div>
                </div>
              </div>

              <div style={{ borderTop: "1px solid var(--border-hairline)", paddingTop: "16px" }}>
                <div className="calc-inputs" style={{ gridTemplateColumns: "1fr 1fr 1fr", marginBottom: 0 }}>
                  <label className="field-label">
                    Total run cost ($)
                    <input
                      type="number"
                      step="0.25"
                      min={0}
                      className="field-input"
                      value={totalCostUsd}
                      onChange={(e) => setTotalCostUsd(Number(e.target.value) || 0)}
                    />
                  </label>
                  <label className="field-label">
                    Accepted packages
                    <input
                      type="number"
                      min={1}
                      max={50}
                      className="field-input"
                      value={acceptedTasksCount}
                      onChange={(e) => setAcceptedTasksCount(Number(e.target.value) || 1)}
                    />
                  </label>
                  <div className="stat-box">
                    <div className="stat-label">Cost / accepted task</div>
                    <div className="stat-value tabular" style={{ fontSize: "1.35rem" }}>
                      ${costPerAccepted.toFixed(2)}
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Comp 3 ForgeOptimizer Progressive Funnel */}
            <div className="arena-specimen">
              <div className="arena-specimen-head">
                <div>
                  <h3 className="arena-specimen-title">ForgeOptimizer Progressive Validation Funnel</h3>
                  <p className="arena-specimen-sub">
                    Cheap AST &amp; novelty checks filter candidates before adversarial mutation or Harbor runs
                  </p>
                </div>
                <span className="badge badge-neutral" style={{ background: "#232830", color: "#d6dde6", borderColor: "#3a424f" }}>
                  Illustrative Yield (20 &rarr; 5)
                </span>
              </div>

              <div className="funnel-stack">
                {ILLUSTRATIVE_FUNNEL.map((row, idx) => {
                  const isFinal = idx === ILLUSTRATIVE_FUNNEL.length - 1;
                  return (
                    <div key={row.stage} className="funnel-row">
                      <span style={{ color: "#e8ecf2", fontWeight: 500 }}>{row.stage}</span>
                      <div className="funnel-track">
                        <div
                          className={`funnel-fill ${isFinal ? "final" : ""}`}
                          style={{ width: `${row.widthPct}%` }}
                        />
                        <span className="funnel-note">{row.note}</span>
                      </div>
                      <span className="mono" style={{ textAlign: "right", fontWeight: 700, color: isFinal ? "#7ae2bf" : "#ffffff" }}>
                        {row.count}
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* SECTION 4: 8 Core Engines & 12 Solved Problems */}
      <section className="rf-section" id="engines">
        <div className="container">
          <div className="section-header">
            <div>
              <h2 className="section-title">Eight Specialized Engines Solving Twelve Production Failures</h2>
              <p className="section-lead">
                Implemented as clean modular Python components inside one unified FastAPI backend.
              </p>
            </div>
          </div>

          <div className="engine-layout" style={{ marginBottom: "44px" }}>
            <div className="engine-list" role="tablist" aria-label="Eight Core Engines">
              {EIGHT_ENGINES.map((engine, idx) => (
                <button
                  key={engine.id}
                  type="button"
                  role="tab"
                  id={`engine-tab-${engine.id}`}
                  aria-controls="engine-detail-panel"
                  aria-selected={activeEngine === engine.id}
                  className={`engine-btn ${activeEngine === engine.id ? "active" : ""}`}
                  onClick={() => setActiveEngine(engine.id)}
                  onKeyDown={(e) => handleEngineKeyDown(e, idx)}
                >
                  <span className="mono" style={{ fontSize: "0.73rem", opacity: 0.78 }}>
                    {engine.layer}
                  </span>
                  <span style={{ fontWeight: 700, fontSize: "0.98rem" }}>{engine.id}</span>
                </button>
              ))}
            </div>

            <div
              className="panel-sheet"
              id="engine-detail-panel"
              role="tabpanel"
              aria-labelledby={`engine-tab-${selectedEngineObj.id}`}
            >
              <h3 style={{ margin: "0 0 8px 0", fontSize: "1.45rem" }}>{selectedEngineObj.headline}</h3>
              <div style={{ display: "flex", alignItems: "center", gap: "10px", marginBottom: "14px", flexWrap: "wrap" }}>
                <span className="badge badge-spec">{selectedEngineObj.id}</span>
                <span className="mono" style={{ fontSize: "0.8rem", color: "var(--ink-secondary)" }}>
                  {selectedEngineObj.layer}
                </span>
              </div>
              <p style={{ margin: "0 0 16px 0", fontSize: "1rem", color: "var(--ink-secondary)" }}>
                {selectedEngineObj.mechanism}
              </p>
              <div
                style={{
                  padding: "12px 14px",
                  background: "var(--bg-paper)",
                  border: "1px solid var(--border-hairline)",
                  borderRadius: "4px",
                  fontSize: "0.86rem",
                }}
              >
                <strong style={{ marginRight: "8px" }}>Implementation:</strong>
                <span className="mono">{selectedEngineObj.implementation}</span>
              </div>
            </div>
          </div>

          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", flexWrap: "wrap", gap: "12px", marginBottom: "14px" }}>
            <h3 style={{ margin: 0, fontSize: "1.25rem" }}>The 12 Practical Engineering Problems</h3>
            <div style={{ display: "flex", gap: "8px" }}>
              {(["All", "Critical", "High"] as const).map((tier) => (
                <button
                  key={tier}
                  type="button"
                  className={`task-pill ${problemFilter === tier ? "active" : ""}`}
                  onClick={() => setProblemFilter(tier)}
                >
                  {tier}
                </button>
              ))}
            </div>
          </div>

          <div className="ledger-wrap">
            <table className="ledger-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Production Failure</th>
                  <th>RepoForge Solution</th>
                  <th>Engine</th>
                  <th>Priority</th>
                </tr>
              </thead>
              <tbody>
                {filteredProblems.map((row) => (
                  <tr key={row.id}>
                    <td className="mono">{row.id}</td>
                    <td>{row.problem}</td>
                    <td>{row.solution}</td>
                    <td>
                      <span className="repo-chip">{row.engine}</span>
                    </td>
                    <td>
                      <span className={`badge ${row.priority === "Critical" ? "badge-caught" : "badge-neutral"}`}>
                        {row.priority}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>

      {/* SECTION 5: Six Reference Projects Comparison */}
      <section className="rf-section rf-section-alt">
        <div className="container">
          <div className="section-header">
            <div>
              <h2 className="section-title">Built on Lessons From Six Benchmark Systems</h2>
              <p className="section-lead">
                Combining standardized Harbor grading, SWE-bench F2P/P2P splits, and Mini-SWE-Agent evaluation
                while supplying original feature synthesis and adversarial verifier defense.
              </p>
            </div>
          </div>

          <div className="ledger-wrap">
            <table className="ledger-table">
              <thead>
                <tr>
                  <th>Reference Project</th>
                  <th>Existing Strength</th>
                  <th>Source Insight</th>
                  <th>RepoForge Opportunity</th>
                </tr>
              </thead>
              <tbody>
                {EXISTING_BENCHMARKS.map((row) => (
                  <tr key={row.project}>
                    <td style={{ fontWeight: 700 }}>{row.project}</td>
                    <td>{row.strength}</td>
                    <td className="mono" style={{ fontSize: "0.8rem", color: "var(--ink-secondary)" }}>
                      {row.sourceNote}
                    </td>
                    <td>{row.opportunity}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </section>

      {/* SECTION 6: 21-Item Roadmap & Final Call to Action */}
      <section className="rf-section" id="roadmap">
        <div className="container">
          <div className="section-header">
            <div>
              <h2 className="section-title">Three-Level Implementation Matrix (21/21 Active)</h2>
              <p className="section-lead">
                Every core factory capability, adversarial verifier layer, and Harbor v0.25.x export gate is
                implemented and inspectable live in the workbench.
              </p>
            </div>
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => onLaunchFactory("pallets_click")}
            >
              <TerminalSquare size={16} />
              Open Factory Workbench
            </button>
          </div>

          <div className="roadmap-grid">
            {ROADMAP_LEVELS.map((col) => (
              <div key={col.level} className="roadmap-col">
                <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: "8px" }}>
                  <h3 style={{ margin: 0, fontSize: "1rem" }}>{col.level}</h3>
                  <span className="badge badge-pass">
                    {col.items.length}/{col.items.length}
                  </span>
                </div>
                <ul className="roadmap-list">
                  {col.items.map((item) => (
                    <li key={item.label} className="roadmap-item">
                      <Check size={16} color="var(--signal-pass)" style={{ flexShrink: 0, marginTop: "2px" }} />
                      <span>{item.label}</span>
                    </li>
                  ))}
                </ul>
              </div>
            ))}
          </div>

          <div
            className="arena-specimen"
            style={{
              marginTop: "36px",
              display: "flex",
              flexWrap: "wrap",
              alignItems: "center",
              justifyContent: "space-between",
              gap: "18px",
            }}
          >
            <div>
              <h3 style={{ margin: "0 0 6px 0", fontSize: "1.3rem" }}>
                Ready to inspect real Harbor v0.25.x packages on pallets/click 8.5.1?
              </h3>
              <p style={{ margin: 0, color: "var(--ink-inverse-muted)", fontSize: "0.92rem" }}>
                Run AST discovery, trigger live pytest CounterForge repair, inspect F2P/P2P manifests,
                and export compliant Harbor bundles.
              </p>
            </div>
            <div style={{ display: "flex", gap: "10px", flexWrap: "wrap" }}>
              <button
                type="button"
                className="btn btn-defect"
                onClick={() => onLaunchFactory("pallets_click", "GAP-01")}
              >
                <Cpu size={16} />
                Run pallets/click Pipeline
              </button>
              <button
                type="button"
                className="btn btn-spec"
                onClick={() => onLaunchFactory("colinhacks_zod")}
              >
                <PackageCheck size={16} />
                Inspect Zod &amp; JsonCpp Harbor Specs
              </button>
            </div>
          </div>
        </div>
      </section>

      <footer className="rf-footer">
        <div className="container" style={{ display: "flex", flexWrap: "wrap", justifyContent: "space-between", alignItems: "center", gap: "12px", fontSize: "0.84rem" }}>
          <div style={{ display: "flex", alignItems: "center", gap: "10px" }}>
            <ShieldCheck size={18} color="#7ae2bf" />
            <span>
              <strong>RepoForge 3.0</strong> · Repository-aware · Contract-driven · Adversarially validated · Cost-optimized
            </span>
          </div>
          <span className="mono" style={{ color: "var(--ink-inverse-muted)" }}>
            Harbor v0.25.x · Innodata Track 1 Factory
          </span>
        </div>
      </footer>
    </main>
  );
}
