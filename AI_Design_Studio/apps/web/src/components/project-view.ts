import type { Approval, Artifact, Run } from "@studio/schemas";

import { type Stage, stages } from "./stages";

type Review = { artifact: Artifact; approvalId: string };
type StageState = "upcoming" | "working" | "review" | "approved" | "outdated";

type ProjectView = {
  /** Where the project stands, one entry per specialist. */
  stages: { stage: Stage; state: StageState }[];
  /** The latest run, and an older one when it is the one waiting for a person. */
  statuses: { run: Run; stage: Stage }[];
  /** Every version that waits for a decision, each with the approval that decides it. */
  reviews: Review[];
  /** Per stage, what to show when nothing in it waits for a decision. */
  references: Artifact[];
  working: boolean;
  canStart: boolean;
  /** Material only helps until the research is approved. */
  canAddMaterial: boolean;
};

/** The stage a run is in: the one after its last approved version, or that one once it is done. */
function currentStage(run: Run, artifacts: Artifact[]): Stage {
  const own = artifacts.filter((a) => a.run_id === run.id);
  const isApproved = (s: Stage) => own.some((a) => a.kind === s.kind && a.status === "approved");
  if (run.workflow === "landing_page") return stages[0]!;
  if (run.status === "succeeded") return stages.findLast(isApproved) ?? stages[0]!;
  return stages.find((s) => !isApproved(s)) ?? stages.at(-1)!;
}

/**
 * Decides what the project page shows. A decision is final, so an approval is only ever paired
 * with the artifact it belongs to, never with "the newest one": a project can have several runs.
 * Runs and artifacts arrive newest first.
 */
export function projectView(runs: Run[], artifacts: Artifact[], pending: Approval[]): ProjectView {
  const reviews = pending.flatMap((approval) => {
    const artifact = artifacts.find((a) => a.id === approval.artifact_id);
    return artifact ? [{ artifact, approvalId: approval.id }] : [];
  });
  const latest = runs[0];
  const waiting = runs.find((r) => r.id === reviews[0]?.artifact.run_id);
  const shown = latest ? [latest] : [];
  if (waiting && latest?.status !== "awaiting_approval") shown.push(waiting);
  const statuses = shown.map((run) => ({ run, stage: currentStage(run, artifacts) }));
  const busy = runs.filter((r) => r.status === "queued" || r.status === "running");
  const busyStages = new Set(busy.map((run) => currentStage(run, artifacts).kind));

  const approvedOf = (stage: Stage) =>
    artifacts.find((a) => a.kind === stage.kind && a.status === "approved");
  const stateOf = (stage: Stage): StageState => {
    if (reviews.some((r) => r.artifact.kind === stage.kind)) return "review";
    if (busyStages.has(stage.kind)) return "working";
    const approved = approvedOf(stage);
    if (!approved) return "upcoming";
    return approved.outdated ? "outdated" : "approved";
  };
  const states = stages.map((stage) => ({ stage, state: stateOf(stage) }));

  const references = states.flatMap(({ stage, state }) => {
    if (state === "review") return [];
    // After a success, the newest approved version counts, because a restored one may come from
    // an older run.
    const produced = artifacts.find((a) => a.kind === stage.kind && a.run_id === latest?.id);
    const approved = approvedOf(stage);
    const reference = latest?.status === "succeeded" ? approved : (produced ?? approved);
    return reference ? [reference] : [];
  });

  const finished = latest?.status === "succeeded";
  const canStart =
    !latest ||
    latest.status === "failed" ||
    // Finished before a later stage existed, or no longer based on the approved work.
    (finished && states.some(({ state }) => state === "outdated" || state === "upcoming"));
  const research = states.find(({ stage }) => stage.kind === "research_dossier")!;
  return {
    stages: states,
    statuses,
    reviews,
    references,
    working: busy.length > 0,
    canStart,
    canAddMaterial: canStart || research.state !== "approved",
  };
}
