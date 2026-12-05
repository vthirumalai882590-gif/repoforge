# RepoForge 3.0 — Autonomous Software Engineering Benchmark Factory

**Repository-aware · Contract-driven · Adversarially validated · Cost-optimized**

RepoForge 3.0 is an automated coding-task manufacturing factory built for **Innodata AI Hackathon Track 1** (`Harbor v0.25.x`). Instead of synthesizing bugs (`SWE-smith`) or scraping historical pull requests (`SWE-bench`, `SWE-rebench V2`), RepoForge turns designated starting repositories at verified release commits into **five substantively distinct, original, adversarially hardened feature-development task packages** conforming to Harbor `v0.25.x`.

> **Core Thesis:** Ordinary automated pipelines test the candidate code once and ship. RepoForge **tests the tests themselves**—proving baseline failure (`NOP = 0.0`), reference pass (`Oracle = 1.0`), zero regressions (`RepoGuard`), zero false rejections of alternative implementations, and resistance against hardcoded, partial, and order-dependent cheats (`ForgeArena` + `CounterForge`).

---

## Table of Contents

1. [Compulsory Innodata Track 1 Repositories](#1-compulsory-innodata-track-1-repositories)
2. [How RepoForge Works — 5-Layer Manufacturing Architecture](#2-how-repoforge-works--5-layer-manufacturing-architecture)
3. [The 8 Core Backend Engines](#3-the-8-core-backend-engines)
4. [The 5 Generated Feature Tasks on `pallets/click` 8.5.1](#4-the-5-generated-feature-tasks-on-palletsclick-851)
5. [Harbor `v0.25.x` Package Layout & Grading Contract](#5-harbor-v025x-package-layout--grading-contract)
6. [How to Run Locally (Quickstart & Hybrid LLM Mode)](#6-how-to-run-locally-quickstart--hybrid-llm-mode)
7. [API Reference](#7-api-reference)
8. [Verification & Observed Test Evidence](#8-verification--observed-test-evidence)
9. [Project Structure](#9-project-structure)

---

## 1. Compulsory Innodata Track 1 Repositories

RepoForge enforces Innodata Track 1's designated starter repositories and pins exact **40-character baseline release commits** (`base_commit` in `task.toml`):

| Repository | Language | Release Tag | Verified 40-char `base_commit` | Test Runner | Execution Support |
|---|---|---|---|---|---|
| [`pallets/click`](https://github.com/pallets/click) | Python | `8.5.1` | `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1` | `pytest` | **Live AST parsing + isolated temp-worktree `pytest` grading** |
| [`colinhacks/zod`](https://github.com/colinhacks/zod) | TypeScript | `v4.6.7` | `b500a2ee95134f81d74da7911d7378dd2853d042` | `vitest` | **Harbor `v0.25.x` Docker container blueprint (`pnpm install && pnpm build`)** |
| [`open-source-parsers/jsoncpp`](https://github.com/open-source-parsers/jsoncpp) | C++ | `1.9.6` | `89e2973c754a9c02a49974d839779b151e95afd6` | `CMake + ctest` | **Harbor `v0.25.x` Docker container blueprint (`cmake -B build`)** |

*(When running `pallets/click` for the first time on a fresh clone, `layer1_env.py` automatically shallow-clones tag `8.5.1` into `backend/target_repos/click`.)*

---

## 2. How RepoForge Works — 5-Layer Manufacturing Architecture

```
Target Repo + Verified 40-char base_commit
   │
   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ LAYER 01 — Environment Foundation (layer1_env.py)                       │
│ • Verifies 40-char commit SHA & SHA256 file tree hash                   │
│ • Caches baseline test results in backend/workspaces/env_cache/         │
└─────────────────────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ LAYER 02 — Repository Intelligence                                      │
│ • GapGraph (layer2_gapgraph.py): AST dependency graph + live baseline   │
│   probes proving each capability gap is absent upstream                 │
│ • ForgeShield (layer2_forgeshield.py): TF-IDF cosine, AST node-type     │
│   cosine, symbol overlap & prompt/git isolation checks                  │
└─────────────────────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ LAYER 03 — Test-First Task Engineering (layer3_specgraph.py)            │
│ • Freezes explicit REQ-01..REQ-04 behavioral contracts before patching  │
│ • Generates independent feature tests + fail_to_pass / pass_to_pass     │
│ • Executes isolated pytest on baseline to prove NOP reward = 0.0        │
└─────────────────────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ LAYER 04 — Quality Engineering & Adversarial Verification               │
│ • ForgeArena + CounterForge (layer4_forgearena.py): Grades 7 competing  │
│   patch classes under Weak vs. Counterexample-hardened test suites      │
│ • RepoGuard (layer4_repoguard.py): Diffs CLI --help, to_info_dict, and  │
│   BadParameter exit-code behavioral snapshots before vs. after patching │
└─────────────────────────────────────────────────────────────────────────┘
   │
   ▼
┌─────────────────────────────────────────────────────────────────────────┐
│ LAYER 05 — Benchmark Packaging & Economics (layer5_harbor.py)           │
│ • Emits Harbor v0.25.x task directories & ZIP bundles                   │
│ • Generates ForgePassport JSON audit logs, SkillDNA & ForgeOptimizer    │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. The 8 Core Backend Engines

All 8 engines run as modular Python components inside `backend/app/engines/`:

1. **`GapGraph` (`layer2_gapgraph.py`)**
   - Uses Python's `ast` module to parse `src/click/*.py` (or custom local Python repositories), extracting modules, classes, public functions, cyclomatic complexity, definition edges, and call edges.
   - Runs isolated subprocess **behavioral probes** (`run_python_probe_isolated`) against the baseline commit to prove a proposed feature is genuinely missing before generating any task.
2. **`SpecGraph` (`layer3_specgraph.py`)**
   - Enforces a strict **test-first** order: freezes numbered requirement IDs (`REQ-01`..`REQ-04`), maps 100% of requirements to test functions, produces `instruction.md` isolated from tests/solutions, and runs isolated `pytest` on the untouched baseline to verify `NOP = 0.0`.
3. **`ForgeArena` (`layer4_forgearena.py` & `pytest_runner.py`)**
   - Runs every generated task's test suite inside isolated temporary copies (`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1` for deterministic fast execution) against **7 patch populations**:
     1. **Correct reference patch** (expected: `Pass`, `Oracle = 1.0`)
     2. **Alternative correct patch** with a different internal design (expected: `Pass` — prevents false rejection of valid solutions)
     3. **Hardcoded cheat patch** (expected: `Fail` — detects weak tests tied to fixed flag names or inputs)
     4. **Partial implementation** (expected: `Fail` — accepts API kwargs without implementing behavior)
     5. **Edge-case / order-dependent bug** (expected: `Fail` — e.g., works for `--json --xml` but silently fails for `--xml --json`)
     6. **Regression-causing patch** (expected: `Fail` — breaks existing upstream Click tests)
     7. **Original repository (`NOP`)** (expected: `Fail`, `NOP = 0.0`)
4. **`CounterForge` (`layer4_forgearena.py` + `click_tasks.py`)**
   - Compares an initial **Weak Verifier** suite (where hardcoded, partial, or order-dependent patches leak through) against a **CounterForge-hardened** suite strengthened with discovered argument-order permutations, arbitrary option names, and boundary cases (e.g., negative/compound durations, all-hidden help sections).
   - Re-runs the full 7-patch population live to verify the detection lift (`+20 pp` to `+80 pp`, reaching `100%` catch rate on all 5 Click tasks).
5. **`RepoGuard` (`layer4_repoguard.py`)**
   - Captures JSON behavioral snapshots before and after applying each reference patch: CLI `--help` exit code & line count, `BadParameter` exit code, default command execution output, and `Group.to_info_dict` schema keys.
6. **`ForgeShield` (`layer2_forgeshield.py`)**
   - Computes pairwise **TF-IDF cosine similarity** (`scikit-learn`), **AST node-type histogram cosine similarity**, and **changed-symbol overlap** across all 5 generated tasks to ensure `0` semantic duplicates.
   - Scans `instruction.md` for accidental leakage of hidden test names, `reference.patch`, `solve.sh`, or `/logs/verifier` and verifies 40-char `base_commit` pinning.
7. **`SkillDNA` (`layer5_harbor.py`)**
   - Tracks 5-axis skill diversity across generated tasks and records preliminary calibration metadata (difficulty tier, diversity axis, runtime/token estimates).
8. **`ForgeOptimizer` (`layer5_harbor.py` & `layer1_env.py`)**
   - Tracks environment cache hits (`backend/workspaces/env_cache/`), progressive 6-stage candidate attrition (`Candidate discovery -> Novelty/Feasibility -> Spec/Baseline probes -> Reference impl -> Adversarial validation -> Accepted packages`), and **Cost per Accepted Task** (`total_generation_cost / accepted_tasks_count`).

---

## 4. The 5 Generated Feature Tasks on `pallets/click` 8.5.1

Every task extends existing upstream modules without modifying the repository baseline or creating bug-fix tasks:

| Task ID | Feature | Target File & Symbols | Diversity Axis | CounterForge Counterexample |
|---|---|---|---|---|
| `click-feat-01-mutex-group` | Mutually exclusive option groups (`mutex_group`) | `src/click/core.py` (`Option.__init__`, `Command.parse_args`) | CLI Argument Grammar & Exclusion | Reversed flag order `--xml --json` + renamed flags `--toml --yaml` |
| `click-feat-02-option-requires` | Conditional option dependencies (`requires`) | `src/click/core.py` (`Option.__init__`, `Command.parse_args`) | Cross-Parameter Dependency Graph | Arbitrary sibling names & string normalization (`requires="endpoint"`) |
| `click-feat-03-help-section-groups` | Custom `--help` section grouping (`help_group`) | `src/click/core.py` (`Option.__init__`, `Command.format_options`) | Help Formatting & Section Layout | Multiple custom groups order + omitting all-hidden section headers |
| `click-feat-04-duration-param-type` | Compound `DurationParamType` & `click.DURATION` | `src/click/types.py`, `src/click/__init__.py` | Parameter Type Parsing & Validation | Compound `1h30m500ms`, negative `-5s`, and empty string `""` |
| `click-feat-05-group-command-aliases` | Native subcommand aliases (`aliases=[...]`) | `src/click/core.py` (`Command.__init__`, `Group.add_command`, `Group.get_command`, `Group.format_commands`) | Subcommand Routing & Help Introspection | Arbitrary aliases (`dep`, `push`) + inline `deploy (dep, push)` `--help` display |

---

## 5. Harbor `v0.25.x` Package Layout & Grading Contract

Every exported task directory inside the downloadable ZIP (`repoforge-{job_id}-harbor-0.25.x.zip`) contains:

```text
<task-id>/
├── task.toml                       # [metadata] repository, release_tag, 40-char base_commit, limits
├── instruction.md                  # Agent-only feature requirements (isolated from tests & solution)
├── environment/
│   └── Dockerfile                  # Clones repo, checks out exact 40-char base_commit, builds toolchain
├── solution/
│   ├── solve.sh                    # Applies reference.patch inside /app
│   └── reference.patch             # Clean unified diff implementing the feature
├── tests/
│   ├── test.sh                     # Runs pass_to_pass + fail_to_pass and writes /logs/verifier/reward.txt
│   ├── fail_to_pass.json           # New feature test node IDs (must fail at NOP, pass at Oracle)
│   ├── pass_to_pass.json           # Upstream Click regression test suites
│   └── test_repoforge_feature.py   # Hardened standalone pytest suite
└── forge_passport.json             # Complete 5-layer quality audit & CounterForge counterexample record
```

**Reward Formula in `tests/test.sh`:**
- If any `pass_to_pass` regression test fails -> `0.0`
- Else if all `fail_to_pass` feature tests pass -> `1.0`
- Else -> fractional share `round(passed / (passed + failed), 2)`

**Harbor CLI Validation Commands:**
```bash
# Baseline check (expects reward = 0.0)
harbor run -p ./harbor/click-feat-01-mutex-group -a nop -k 1 -o ./out --no-delete -y

# Oracle reference check (expects reward = 1.0)
harbor run -p ./harbor/click-feat-01-mutex-group -a oracle -k 1 -o ./out --no-delete -y
```

---

## 6. How to Run Locally (Quickstart & Hybrid LLM Mode)

### Prerequisites
- **Python 3.10+** (tested on Python 3.14.3)
- **Node.js 20+** and **npm** (tested on Node v25.6.1 / npm 11.9.0)
- **Git**

### Step 1: Install & Run Backend
```powershell
cd backend
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

*(Optional Hybrid LLM Mode: set `GEMINI_API_KEY`, `GOOGLE_API_KEY`, or `OPENAI_API_KEY` in your environment to enable optional LLM gap synthesis on custom Python repositories in `llm_helper.py`. Without an API key, RepoForge runs deterministically using AST + isolated `pytest`.)*

### Step 2: Build or Run Frontend
For development (with `/api` proxied to `:8000`):
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173`.

Or build the static bundle once and let FastAPI serve both the React SPA and the API at **`http://127.0.0.1:8000`**:
```powershell
cd frontend
npm install
npm run build
```

---

## 7. API Reference

| Method & Path | Purpose |
|---|---|
| `GET /api/health` | Service status, Harbor target version (`0.25.x`), and active engine/LLM mode |
| `GET /api/repos` | Lists compulsory Innodata Track 1 repositories & baseline metadata |
| `POST /api/repos/inspect` | Runs Layer 01–02 checkout/cache, AST graph extraction, and live baseline behavioral probes |
| `POST /api/pipeline/run` | Executes Layers 01–05 end-to-end and generates downloadable Harbor `v0.25.x` packages |
| `POST /api/forge-arena/challenge` | Runs live 7-implementation `ForgeArena` + `CounterForge` grading on a single task |
| `GET /api/jobs/{job_id}` | Retrieves stored run summary JSON |
| `GET /api/jobs/{job_id}/harbor/download` | Downloads all generated Harbor `v0.25.x` task folders as a ZIP archive |
| `GET /api/jobs/{job_id}/harbor/{task_id}/download` | Downloads a single Harbor task directory as a ZIP archive |
| `GET /api/jobs/{job_id}/passport` | Downloads the consolidated `ForgePassport` audit JSON |

---

## 8. Verification & Observed Test Evidence

### Backend Integration Suite (`backend/tests/test_repoforge_pipeline.py`)
```powershell
$env:PYTEST_DISABLE_PLUGIN_AUTOLOAD="1"
python -m pytest backend/tests/test_repoforge_pipeline.py -v --tb=short
```
Observed run result: **`5 passed in 152.44s`**:
- `test_health_and_official_repo_list` — verifies `/api/health` and the 3 compulsory repositories.
- `test_inspect_pallets_click_live_ast_and_probes` — verifies `pallets/click` 40-char commit SHA, AST graph extraction, passing baseline tests, and 5 proven baseline capability probes.
- `test_forge_arena_all_five_click_tasks_and_counterforge_lift` — runs live isolated `pytest` across all **5 tasks × 7 implementations**, verifying `NOP = 0.0`, `Oracle = 1.0`, `0` regression failures, `100.0%` alternative correct acceptance, `100.0%` mutant detection after CounterForge repair, and positive CounterForge lift on all 5 tasks.
- `test_full_pipeline_harbor_v025_package_and_zip_download` — verifies 5 accepted Harbor `v0.25.x` packages, `0` semantic duplicates, `0` unexpected RepoGuard behavioral changes, all required files (`task.toml`, `instruction.md`, `environment/Dockerfile`, `solution/solve.sh`, `tests/test.sh`, `tests/fail_to_pass.json`, `tests/pass_to_pass.json`, `forge_passport.json`), and ZIP download integrity.
- `test_zod_and_jsoncpp_harbor_blueprints` — verifies 5-task Harbor package synthesis for `colinhacks/zod` and `open-source-parsers/jsoncpp`.

### Frontend TypeScript & Production Build
```powershell
cd frontend
npm run build
```
`tsc -b && vite build` compiles cleanly with bundled self-hosted `Archivo Variable` and `JetBrains Mono` (`400/600/700/800`) `.woff2`/`.woff` assets.

### Scope & Environment Notes
- On hosts without a local Docker daemon, live verification executes inside isolated Python temporary worktrees for `pallets/click` while generating complete Dockerfiles and Harbor `v0.25.x` packages for downstream execution with `harbor run`.
- `colinhacks/zod` and `open-source-parsers/jsoncpp` output Harbor container specifications configured for `pnpm`/`vitest` and `CMake`/`ctest` inside Docker rather than executing TypeScript/C++ tests directly in the Python backend process.
- The showcase landing page's interactive Verifier Improvement Experiment calculator initializes with an illustrative planning model (`60.0%` vs `90.0%`) distinct from live executed `pallets/click` measurements shown when clicking **Run Live Pytest Proof** or running the **Factory Workbench**.

---

## 9. Project Structure

```text
repoforge/
├── backend/
│   ├── app/
│   │   ├── api/routes.py                  # FastAPI endpoints & ZIP/Passport downloads
│   │   ├── catalog/click_tasks.py         # 5 pallets/click tasks, overlays, CounterForge tests, zod/jsoncpp blueprints
│   │   ├── core/
│   │   │   ├── config.py                  # Workspace paths & optional LLM API key detection
│   │   │   └── models.py                  # Pydantic schemas across Layers 01-05
│   │   ├── engines/
│   │   │   ├── layer1_env.py              # Repo resolution, 40-char commit pinning, SHA256 cache
│   │   │   ├── layer2_gapgraph.py         # Python AST dependency graph & baseline probes
│   │   │   ├── layer2_forgeshield.py      # TF-IDF & AST deduplication + prompt leak audit
│   │   │   ├── layer3_specgraph.py        # Test-first REQ contracts & NOP=0.0 baseline execution
│   │   │   ├── layer4_forgearena.py       # 7-population Weak vs Hardened matrix evaluation
│   │   │   ├── layer4_repoguard.py        # Before/after behavioral snapshot fingerprinting
│   │   │   ├── layer5_harbor.py           # Harbor v0.25.x packager, SkillDNA & ForgeOptimizer
│   │   │   ├── llm_helper.py              # Optional Gemini/OpenAI enrichment for custom repos
│   │   │   └── pytest_runner.py           # Isolated temp-worktree pytest & subprocess probe runner
│   │   └── main.py                        # FastAPI app + static SPA fallback
│   ├── tests/
│   │   └── test_repoforge_pipeline.py     # End-to-end verification suite
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/client.ts                  # Typed backend API client
│   │   ├── components/
│   │   │   ├── FactoryWorkbench.tsx       # 3-column Operate workbench (L01-L05 + ForgePassport)
│   │   │   ├── RepoForgeMark.tsx          # Geometric logo mark
│   │   │   ├── ShowcasePage.tsx           # Architecture overview, calculator, funnel, engines, roadmap
│   │   │   └── VerifierMatrixCard.tsx     # Hero live ForgeArena Challenge Matrix
│   │   ├── data/blueprintData.ts          # 6 benchmark comparisons, 12 problems, 8 engines, 21 roadmap items
│   │   ├── styles/
│   │   │   ├── global.css                 # Layout, metrology surfaces, responsive & a11y rules
│   │   │   └── tokens.css                 # Palette, typography, shadow & radius tokens
│   │   ├── types/repoforge.ts             # TypeScript API models
│   │   ├── App.tsx                        # Top navigation & surface router
│   │   └── main.tsx                       # Self-hosted font imports & React entry
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   └── vite.config.ts
├── .gitignore
└── README.md
```
