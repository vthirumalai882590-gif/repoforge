export const EXISTING_BENCHMARKS = [
  {
    project: "SWE-smith",
    strength: "Large-scale synthetic bug generation",
    sourceNote: "bug_gen & harness: multiple generation strategies + validation/repair workflows",
    opportunity: "Discover genuinely new feature functionality instead of introducing bugs",
  },
  {
    project: "SWE-rebench V2",
    strength: "Automated task collection, annotation & container eval",
    sourceNote: "annotation_script.py & eval.py: structured prompt templates & golden container reports",
    opportunity: "Generate original feature requirements without relying on historical PR solutions",
  },
  {
    project: "Harbor (v0.25.x)",
    strength: "Standardized sandboxed task execution & reward grading",
    sourceNote: "task.toml, instruction.md, Dockerfile, solve.sh, test.sh, F2P/P2P verification",
    opportunity: "Automatically manufacture adversarially verified task packages targeting Harbor",
  },
  {
    project: "SWE-bench",
    strength: "Realistic repository-level evaluation & F2P/P2P grading",
    sourceNote: "grading.py: FAIL_TO_PASS and PASS_TO_PASS regression classification",
    opportunity: "Produce original tasks on demand with independently hardened behavioral tests",
  },
  {
    project: "OpenHands Benchmarks",
    strength: "Standardized agent evaluation & inference outputs",
    sourceNote: "eval_infer.py: reproducible agent scoring schemas",
    opportunity: "Automate dataset quality control and reject weak verifiers upstream",
  },
  {
    project: "Mini-SWE-Agent",
    strength: "Autonomous task solving & trajectory capture",
    sourceNote: "agents/default.py: environment interaction & trajectory telemetry",
    opportunity: "Calibrate empirical task difficulty using independent agent runs",
  },
];

export const TWELVE_PROBLEMS = [
  { id: "P01", problem: "AI generates functionality that already exists", solution: "Capability Gap Discovery", engine: "GapGraph", priority: "Critical" },
  { id: "P02", problem: "AI generates unrealistic features", solution: "Repository-grounded feasibility analysis", engine: "GapGraph", priority: "Critical" },
  { id: "P03", problem: "Tasks contain ambiguous requirements", solution: "Executable behavioral contracts", engine: "SpecGraph", priority: "Critical" },
  { id: "P04", problem: "Incorrect solutions pass weak tests", solution: "Adversarial solution testing", engine: "ForgeArena", priority: "Critical" },
  { id: "P05", problem: "Correct alternative solutions fail tests", solution: "Implementation-independent verification", engine: "ForgeArena", priority: "Critical" },
  { id: "P06", problem: "New features break existing functionality", solution: "Behavioral regression protection", engine: "RepoGuard", priority: "Critical" },
  { id: "P07", problem: "AI repeatedly generates similar tasks", solution: "Semantic & structural deduplication", engine: "ForgeShield", priority: "High" },
  { id: "P08", problem: "Task difficulty is unreliable", solution: "Empirical difficulty calibration", engine: "SkillDNA", priority: "High" },
  { id: "P09", problem: "Public solutions contaminate evaluation", solution: "Contamination risk detection", engine: "ForgeShield", priority: "High" },
  { id: "P10", problem: "Docker & dependency failures waste resources", solution: "Shared environment caching", engine: "Layer 01 Cache", priority: "High" },
  { id: "P11", problem: "Manual review becomes expensive", solution: "Evidence-driven review prioritization", engine: "ForgePassport", priority: "High" },
  { id: "P12", problem: "Generation pipelines become costly at scale", solution: "Cost-aware adaptive orchestration", engine: "ForgeOptimizer", priority: "High" },
];

export const EIGHT_ENGINES = [
  {
    id: "GapGraph",
    layer: "Layer 02 · Discovery",
    headline: "Repository Capability Gap Discovery",
    mechanism: "Parses Python AST, call/import edges, and disconnected config/API stubs, then runs live behavioral probes proving each gap exists at the pinned baseline commit.",
    implementation: "Python AST, dependency graph, BM25/symbol scoring, live subprocess probes",
  },
  {
    id: "SpecGraph",
    layer: "Layer 03 · Contracts",
    headline: "Test-First Frozen Behavioral Contracts",
    mechanism: "Assigns unique REQ-IDs before implementation, synthesizes independent tests mapped 100% to requirements, and proves NOP = 0.0 on the unmodified repo.",
    implementation: "Frozen contract schema, FAIL_TO_PASS / PASS_TO_PASS manifests, NOP proof",
  },
  {
    id: "ForgeArena",
    layer: "Layer 04 · Flagship",
    headline: "Test the Tests Themselves",
    mechanism: "Grades 7 competing implementations—reference, alternative correct, hardcoded cheat, partial, edge-case bug, regression patch, and baseline—to eliminate false passes & false rejections.",
    implementation: "Isolated temp worktrees, parallel pytest grading, 7-row challenge matrix",
  },
  {
    id: "CounterForge",
    layer: "Layer 04 · Repair",
    headline: "Automatic Counterexample Discovery",
    mechanism: "Replaces vague 'improve tests' prompts with precise counterexamples from argument permutations and boundary inputs, appending targeted regression tests automatically.",
    implementation: "Order permutation probes, boundary/metamorphic inputs, deterministic test synthesis",
  },
  {
    id: "RepoGuard",
    layer: "Layer 04 · Safety",
    headline: "Behavioral Regression Fingerprinting",
    mechanism: "Snapshots CLI --help output, to_info_dict schemas, default resolution, and exit codes before and after patching to catch side effects missed by unit tests.",
    implementation: "Normalized JSON behavioral snapshots & diff classification",
  },
  {
    id: "ForgeShield",
    layer: "Layer 02 · Integrity",
    headline: "Deduplication & Contamination Risk Audit",
    mechanism: "Measures pairwise TF-IDF cosine, AST node-type Jaccard, and changed-symbol overlap across all 5 tasks while enforcing Git commit and hidden-test isolation.",
    implementation: "scikit-learn TF-IDF, AST histograms, artifact leak scanner",
  },
  {
    id: "SkillDNA",
    layer: "Layer 05 · Calibration",
    headline: "Empirical Difficulty & Diversity Profiling",
    mechanism: "Tracks task diversity axes and preliminary calibration signals (success rate, runtime, token budget) to prevent ambiguous 0%-pass tasks from entering datasets.",
    implementation: "5-axis portfolio spread & preliminary difficulty calibration",
  },
  {
    id: "ForgeOptimizer",
    layer: "Layer 01–05 · Economics",
    headline: "Cost-Aware Progressive Validation Funnel",
    mechanism: "Runs cheap AST/novelty checks before expensive mutation/Harbor builds (20 -> 14 -> 10 -> 8 -> 6 -> 5) and tracks Cost per Accepted Task directly.",
    implementation: "SHA256 env caching, bounded repair, progressive cost accounting",
  },
];

export const ARCHITECTURE_LAYERS = [
  {
    code: "L01",
    name: "Environment Foundation",
    modules: ["Repository Manager", "40-Char Commit Pinning", "SHA256 Env Cache"],
    summary: "Resolves official Innodata Track 1 repositories (pallets/click, colinhacks/zod, jsoncpp) at verified release commits and caches baseline test snapshots.",
  },
  {
    code: "L02",
    name: "Repository Intelligence",
    modules: ["AST Dependency Graph", "GapGraph Probes", "ForgeShield Audit"],
    summary: "Extracts real symbol graphs and runs baseline probes to surface 5 distinct non-bug-fix feature gaps with zero semantic duplicates.",
  },
  {
    code: "L03",
    name: "Task Engineering",
    modules: ["SpecGraph Contracts", "Independent Test Agent", "Reference Oracle Patch"],
    summary: "Freezes REQ-IDs, writes independent tests first, proves baseline NOP = 0.0, and synthesizes clean reference + alternative implementations.",
  },
  {
    code: "L04",
    name: "Quality Engineering",
    modules: ["ForgeArena Matrix", "CounterForge Repair", "RepoGuard Fingerprint"],
    summary: "Tests the tests across hardcoded cheats, partial stubs, edge-case bugs, and regressions; captures counterexamples and repairs weak suites live.",
  },
  {
    code: "L05",
    name: "Harbor v0.25.x & Passport",
    modules: ["Harbor Packager", "SkillDNA & DiversityMax", "ForgePassport Export"],
    summary: "Outputs Harbor v0.25.x task directories (task.toml, instruction.md, Dockerfile, solve.sh, test.sh, F2P/P2P JSON) ready for `harbor run`.",
  },
];

export const ROADMAP_LEVELS = [
  {
    level: "Level 1 — Mandatory Working Factory",
    items: [
      { label: "Verified baseline checkout (pallets/click 8.5.1 · 40-char SHA)", done: true },
      { label: "Reproducible Docker environment specification", done: true },
      { label: "Repository AST analysis (src/click/*.py)", done: true },
      { label: "Automated feature discovery (5 distinct non-bug-fix gaps)", done: true },
      { label: "Five substantively distinct task specifications", done: true },
      { label: "Reference patches & independent feature tests", done: true },
      { label: "Harbor v0.25.x packaging (F2P/P2P JSON + solve.sh + test.sh)", done: true },
      { label: "NOP = 0.0, Oracle = 1.0, and regression validation", done: true },
    ],
  },
  {
    level: "Level 2 — Winning Technical Differentiators",
    items: [
      { label: "Evidence-backed capability gap probes (GapGraph)", done: true },
      { label: "100% requirement-to-test traceability (SpecGraph)", done: true },
      { label: "Adversarial incorrect implementations (ForgeArena)", done: true },
      { label: "Independent alternative correct solutions (0% false rejection)", done: true },
      { label: "Counterexample-guided test repair (CounterForge)", done: true },
      { label: "Behavioral regression fingerprints (RepoGuard)", done: true },
      { label: "Quality Passports with real pytest execution logs (ForgePassport)", done: true },
    ],
  },
  {
    level: "Level 3 — Advanced Commercial Capabilities",
    items: [
      { label: "Preliminary difficulty calibration (SkillDNA)", done: true },
      { label: "Skill-diverse 5-axis portfolio selection (DiversityMax)", done: true },
      { label: "TF-IDF & AST contamination risk assessment (ForgeShield)", done: true },
      { label: "Environment & baseline snapshot caching (Layer 01)", done: true },
      { label: "Cost-aware progressive pipeline orchestration (ForgeOptimizer)", done: true },
      { label: "Downloadable Harbor v0.25.x ZIP & Passport JSON artifacts", done: true },
    ],
  },
];

export const ILLUSTRATIVE_FUNNEL = [
  { stage: "Candidate discovery", count: 20, widthPct: 100, note: "AST & dependency gaps" },
  { stage: "Novelty & feasibility checks", count: 14, widthPct: 76, note: "Filter upstream & duplicates" },
  { stage: "Spec & baseline probes", count: 10, widthPct: 58, note: "Prove NOP = 0.0" },
  { stage: "Reference implementation", count: 8, widthPct: 47, note: "Oracle synthesis" },
  { stage: "Adversarial validation", count: 6, widthPct: 36, note: "ForgeArena + CounterForge" },
  { stage: "Accepted Harbor packages", count: 5, widthPct: 28, note: "Final Innodata dataset" },
];
