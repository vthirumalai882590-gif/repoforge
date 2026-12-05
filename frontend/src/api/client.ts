import type {
  ForgeArenaResult,
  PipelineRunResponse,
  RepoCatalogItem,
  RepoInspectionResult,
} from "../types/repoforge";

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, {
    headers: { "Content-Type": "application/json" },
    ...init,
  });
  if (!res.ok) {
    const errText = await res.text();
    throw new Error(errText || `HTTP ${res.status}`);
  }
  return res.json() as Promise<T>;
}

export async function fetchOfficialRepos(): Promise<RepoCatalogItem[]> {
  const data = await requestJson<{ repositories: RepoCatalogItem[] }>("/api/repos");
  return data.repositories;
}

export async function inspectRepository(payload: {
  repo_id?: string;
  local_path?: string;
  github_url?: string;
  snippet_filename?: string;
  snippet_code?: string;
}): Promise<RepoInspectionResult> {
  return requestJson<RepoInspectionResult>("/api/repos/inspect", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function runPipeline(payload: {
  repo_id: string;
  local_path?: string;
  github_url?: string;
  selected_gap_ids?: string[];
  run_counterforge_repair: boolean;
}): Promise<PipelineRunResponse> {
  return requestJson<PipelineRunResponse>("/api/pipeline/run", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function runChallengeMatrix(payload: {
  repo_id: string;
  gap_id: string;
  apply_counterforge_repair: boolean;
}): Promise<ForgeArenaResult> {
  return requestJson<ForgeArenaResult>("/api/forge-arena/challenge", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getHarborAllZipUrl(jobId: string): string {
  return `/api/jobs/${encodeURIComponent(jobId)}/harbor/download`;
}

export function getHarborTaskZipUrl(jobId: string, taskId: string): string {
  return `/api/jobs/${encodeURIComponent(jobId)}/harbor/${encodeURIComponent(taskId)}/download`;
}

export function getPassportUrl(jobId: string): string {
  return `/api/jobs/${encodeURIComponent(jobId)}/passport`;
}
