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
  ai_key_missing:
    "The AI service has no key yet. Ask the person who runs the studio to add one, then try again.",
  ai_spend_limit_reached:
    "The studio reached its spending limit at the AI service. Ask the person who runs it.",
  ai_provider_rejected:
    "The AI service refused the request. Ask the person who runs the studio to check its key and billing.",
  agent_output_invalid: "The agent could not write a valid draft, even after one correction.",
  agent_output_truncated:
    "The agent's draft was cut off because it was too long. Shorten the brief and try again.",
  draft_answer_limit_reached:
    "The agent used its two attempts at this draft without a result we could keep. Try again.",
  agent_refused: "The AI service declined this brief. Rephrase it and try again.",
  revisions_exhausted: "Three drafts were turned down. Start again with a more detailed brief.",
};

export function describeRun(run: Pick<Run, "status" | "error_code">): Description {
  if (run.status !== "failed") return byStatus[run.status];
  const reason = failures[run.error_code ?? ""] ?? "The draft could not be completed.";
  return { label: "Stopped", next: `${reason} You can start again below.`, tone: "danger" };
}
