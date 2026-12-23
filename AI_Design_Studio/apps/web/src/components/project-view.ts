import type { Approval, Artifact, Run } from "@studio/schemas";

type Review = { artifact: Artifact; approvalId: string };

type ProjectView = {
  /** The latest run, and an older one when it is the one waiting for a person. */
  statuses: Run[];
  /** Every version that waits for a decision, each with the approval that decides it. */
  reviews: Review[];
  /** What to show when nothing waits for a decision. */
  reference: Artifact | undefined;
  working: boolean;
  canStart: boolean;
};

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
  const statuses = latest ? [latest] : [];
  if (waiting && latest?.status !== "awaiting_approval") statuses.push(waiting);
  const reference =
    reviews.length > 0
      ? undefined
      : (artifacts.find((a) => a.run_id === latest?.id) ??
        artifacts.find((a) => a.status === "approved"));
  return {
    statuses,
    reviews,
    reference,
    working: runs.some((r) => r.status === "queued" || r.status === "running"),
    canStart: !latest || latest.status === "failed",
  };
}
