import { useState } from "react";
import { TerminalSquare } from "lucide-react";
import { FactoryWorkbench } from "./components/FactoryWorkbench";
import { RepoForgeMark } from "./components/RepoForgeMark";
import { ShowcasePage } from "./components/ShowcasePage";

type Surface = "showcase" | "factory";

export function App() {
  const [surface, setSurface] = useState<Surface>("showcase");
  const [launchRepoId, setLaunchRepoId] = useState<string>("pallets_click");
  const [launchGapId, setLaunchGapId] = useState<string | undefined>(undefined);

  function openFactory(repoId = "pallets_click", gapId?: string) {
    setLaunchRepoId(repoId);
    setLaunchGapId(gapId);
    setSurface("factory");
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.scrollTo({ top: 0, behavior: reduced ? "auto" : "smooth" });
  }

  return (
    <>
      <header className="rf-header">
        <div className="container rf-header-inner">
          <button
            type="button"
            className="rf-brand"
            onClick={() => setSurface("showcase")}
          >
            <RepoForgeMark size={26} />
            <span>RepoForge 3.0</span>
          </button>

          <nav className="rf-nav" aria-label="Primary sections">
            {surface === "showcase" ? (
              <>
                <a href="#engines" className="rf-nav-link">
                  Engines
                </a>
                <a href="#architecture" className="rf-nav-link">
                  Architecture
                </a>
                <a href="#experiment-lab" className="rf-nav-link">
                  Verifier Lab
                </a>
                <a href="#roadmap" className="rf-nav-link">
                  Roadmap
                </a>
              </>
            ) : (
              <>
                <button
                  type="button"
                  className="rf-nav-link"
                  onClick={() => setSurface("showcase")}
                >
                  Architecture Overview
                </button>
                <span className="rf-nav-link active">Factory Workbench</span>
              </>
            )}
          </nav>

          <div className="rf-header-actions">
            {surface === "showcase" ? (
              <button
                type="button"
                className="btn btn-primary btn-sm"
                onClick={() => openFactory("pallets_click")}
              >
                <TerminalSquare size={15} />
                Open Factory Workbench
              </button>
            ) : (
              <button
                type="button"
                className="btn btn-secondary btn-sm"
                onClick={() => setSurface("showcase")}
              >
                Back to Showcase
              </button>
            )}
          </div>
        </div>
      </header>

      {surface === "showcase" ? (
        <ShowcasePage onLaunchFactory={openFactory} />
      ) : (
        <FactoryWorkbench initialRepoId={launchRepoId} initialGapId={launchGapId} />
      )}
    </>
  );
}

export default App;
