import type { Run, RunStatus } from "@studio/schemas";

import { type Stage, stages } from "./stages";

type Description = {
  label: string;
  next: string;
  tone: "neutral" | "attention" | "success" | "danger";
};

function describeActive(stage: Stage) {
  const last = stage.kind === stages.at(-1)!.kind;
  return {
    queued: {
      label: "Queued",
      next: `The ${stage.role} will pick this up shortly.`,
      tone: "neutral",
    },
    running: {
      label: "Writing",
      next: `The ${stage.role} is working. This page updates itself.`,
      tone: "neutral",
    },
    awaiting_approval: {
      label: "Needs your review",
      next: `Read the ${stage.name} below, then approve it or ask for changes.`,
      tone: "attention",
    },
    succeeded: {
      label: `${stage.title} approved`,
      next: last
        ? "Every stage is approved and locked. The design is ready to become a website."
        : "This version is locked. Start again below to add the stages that follow.",
      tone: "success",
    },
  } satisfies Record<Exclude<RunStatus, "failed">, Description>;
}

const failures: Record<string, string> = {
  monthly_token_limit_reached: "Your organization has used its monthly AI allowance.",
  ai_provider_unavailable: "The AI service stayed unavailable after several attempts.",
  ai_key_missing:
    "The AI service has no key yet. Ask the person who runs the studio to add one, then try again.",
  ai_spend_limit_reached:
    "The studio reached its spending limit at the AI service. Ask the person who runs it.",
  ai_provider_rejected:
    "The AI service refused the request. Ask the person who runs the studio to check its key.",
  agent_output_invalid: "The agent could not write a valid draft, even after one correction.",
  agent_refused: "The AI service declined this brief. Rephrase it and try again.",
  revisions_exhausted: "Three drafts were turned down. Start again with a more detailed brief.",
};

export function describeRun(run: Pick<Run, "status" | "error_code">, stage: Stage): Description {
  if (run.status !== "failed") return describeActive(stage)[run.status];
  const reason = failures[run.error_code ?? ""] ?? "The draft could not be completed.";
  return { label: "Stopped", next: `${reason} You can start again below.`, tone: "danger" };
}
