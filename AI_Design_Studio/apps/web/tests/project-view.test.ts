import type { Approval, Artifact, Run } from "@studio/schemas";
import { describe, expect, it } from "vitest";

import { projectView } from "@/components/project-view";

const run = (id: string, status: Run["status"]) => ({ id, status }) as Run;
const artifact = (id: string, run_id: string, version: number, status = "draft") =>
  ({ id, run_id, version, status }) as Artifact;
const approval = (id: string, artifact_id: string) => ({ id, artifact_id }) as Approval;

describe("project view", () => {
  it("pairs each approval with its own version when two runs wait at once", () => {
    const view = projectView(
      [run("second", "awaiting_approval"), run("first", "awaiting_approval")],
      [
        artifact("c", "first", 3),
        artifact("b", "second", 2),
        artifact("a", "first", 1, "rejected"),
      ],
      [approval("approve-c", "c"), approval("approve-b", "b")],
    );
    expect(view.reviews.map((r) => [r.artifact.version, r.approvalId])).toEqual([
      [3, "approve-c"],
      [2, "approve-b"],
    ]);
    expect(view.reference).toBeUndefined();
  });

  it("keeps an older draft reviewable after a newer run finishes", () => {
    const view = projectView(
      [run("second", "succeeded"), run("first", "awaiting_approval")],
      [artifact("b", "second", 2, "approved"), artifact("a", "first", 1)],
      [approval("approve-a", "a")],
    );
    expect(view.reviews).toHaveLength(1);
    expect(view.statuses.map((r) => r.id)).toEqual(["second", "first"]);
  });

  it("offers no decision for a version it cannot show", () => {
    const view = projectView([run("r", "awaiting_approval")], [], [approval("x", "missing")]);
    expect(view.reviews).toEqual([]);
  });

  it("shows the latest run's own version, not a newer one from another run", () => {
    const view = projectView(
      [run("second", "succeeded"), run("first", "failed")],
      [artifact("c", "first", 3, "rejected"), artifact("b", "second", 2, "approved")],
      [],
    );
    expect(view.reference?.version).toBe(2);
  });

  it("shows a restored version even when it comes from an older run", () => {
    const view = projectView(
      [run("second", "succeeded"), run("first", "succeeded")],
      [
        artifact("c", "first", 3, "approved"),
        artifact("b", "second", 2, "approved"),
        artifact("a", "first", 1, "approved"),
      ],
      [],
    );
    expect(view.reference?.version).toBe(3);
  });

  it("lets a person start only when there is no run, or the last one failed", () => {
    expect(projectView([], [], []).canStart).toBe(true);
    expect(projectView([run("r", "failed")], [], []).canStart).toBe(true);
    expect(projectView([run("r", "succeeded")], [], []).canStart).toBe(false);
  });
});
