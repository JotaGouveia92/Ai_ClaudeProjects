import type { Run, RunStatus } from "@studio/schemas";

type Description = {
  label: string;
  next: string;
  tone: "neutral" | "attention" | "success" | "danger";
};

const byStatus: Record<Exclude<RunStatus, "failed">, Description> = {
  queued: { label: "Queued", next: "An agent will pick this up shortly.", tone: "neutral" },
  running: {
    label: "Writing",
    next: "The brief analyst is working. This page updates itself.",
    tone: "neutral",
  },
  awaiting_approval: {
    label: "Needs your review",
    next: "Read the brief below, then approve it or ask for changes.",
    tone: "attention",
  },
  succeeded: {
    label: "Brief approved",
    next: "This version is locked. Design stages will build on it.",
    tone: "success",
  },
};

const failures: Record<string, string> = {
  monthly_token_limit_reached: "Your organization has used its monthly AI allowance.",
  ai_provider_unavailable: "The AI service stayed unavailable after several attempts.",
  agent_refused: "The AI service declined this brief. Rephrase it and try again.",
  revisions_exhausted: "Three drafts were turned down. Start again with a more detailed brief.",
};

export function describeRun(run: Pick<Run, "status" | "error_code">): Description {
  if (run.status !== "failed") return byStatus[run.status];
  const reason = failures[run.error_code ?? ""] ?? "The draft could not be completed.";
  return { label: "Stopped", next: `${reason} You can start again below.`, tone: "danger" };
}
