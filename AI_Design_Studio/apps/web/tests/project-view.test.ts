import type { Approval, Artifact, ResearchDossier, Run } from "@studio/schemas";
import { describe, expect, it } from "vitest";

import { projectView } from "@/components/project-view";
import { referenceTexts } from "@/components/references";
import { stages } from "@/components/stages";

const run = (id: string, status: Run["status"], workflow: Run["workflow"] = "site_design") =>
  ({ id, status, workflow }) as Run;
const artifact = (
  id: string,
  run_id: string,
  version: number,
  status = "draft",
  kind: Artifact["kind"] = "creative_brief",
  outdated = false,
) => ({ id, run_id, version, status, kind, outdated }) as Artifact;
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
    expect(view.references).toEqual([]);
  });

  it("keeps an older draft reviewable after a newer run finishes", () => {
    const view = projectView(
      [run("second", "succeeded"), run("first", "awaiting_approval")],
      [artifact("b", "second", 2, "approved"), artifact("a", "first", 1)],
      [approval("approve-a", "a")],
    );
    expect(view.reviews).toHaveLength(1);
    expect(view.statuses.map(({ run }) => run.id)).toEqual(["second", "first"]);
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
    expect(view.references.map((a) => a.version)).toEqual([2]);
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
    expect(view.references.map((a) => a.version)).toEqual([3]);
  });

  it("lets a person start only when there is no run, or the last one failed", () => {
    expect(projectView([], [], []).canStart).toBe(true);
    expect(projectView([run("r", "failed")], [], []).canStart).toBe(true);
    const done = stages.map(({ kind }) => artifact(kind, "r", 1, "approved", kind));
    expect(projectView([run("r", "succeeded")], done, []).canStart).toBe(false);
  });

  it("follows the project through its stages", () => {
    const states = (...args: Parameters<typeof projectView>) =>
      projectView(...args).stages.map(({ state }) => state);
    const brief = artifact("b", "r", 1, "approved");
    const research = artifact("d", "r", 1, "draft", "research_dossier");
    const later = ["upcoming", "upcoming", "upcoming"];
    expect(states([], [], [])).toEqual(["upcoming", "upcoming", "upcoming", ...later]);
    expect(states([run("r", "running")], [brief], [])).toEqual([
      "approved",
      "working",
      "upcoming",
      ...later,
    ]);
    expect(
      states([run("r", "awaiting_approval")], [brief, research], [approval("x", "d")]),
    ).toEqual(["approved", "review", "upcoming", ...later]);
  });

  it("takes material until the research is approved", () => {
    const brief = artifact("b", "r", 1, "approved");
    const research = artifact("d", "r", 1, "approved", "research_dossier");
    const working = [run("r", "running")];
    expect(projectView([], [], []).canAddMaterial).toBe(true);
    expect(projectView(working, [brief], []).canAddMaterial).toBe(true);
    expect(projectView(working, [research, brief], []).canAddMaterial).toBe(false);
  });

  it("offers a new start when approved work is out of date or predates the research stage", () => {
    const old = artifact("d", "r", 1, "approved", "research_dossier", true);
    const view = projectView([run("r", "succeeded")], [old], []);
    expect(view.stages[1]!.state).toBe("outdated");
    expect(view.canStart).toBe(true);
    expect(projectView([run("r", "succeeded", "landing_page")], [], []).canStart).toBe(true);
  });
});

describe("a run that finished before later stages existed", () => {
  it("names what it approved and offers a new start", () => {
    const done = stages.slice(0, 3).map(({ kind }) => artifact(kind, "r", 1, "approved", kind));
    const view = projectView([run("r", "succeeded")], done, []);
    expect(view.statuses[0]!.stage.kind).toBe("ux_strategy");
    expect(view.canStart).toBe(true);
  });
});

describe("references in a page plan", () => {
  it("show the goal or need itself, once, and fall back to the reason", () => {
    const dossier = { business_goals: ["Sell."], audience_needs: ["Price", "Trust"] };
    const reference = (kind: string, target_id: string) => ({ kind, target_id, rationale: "Why" });
    expect(
      referenceTexts(
        [
          reference("audience_need", "need-2"),
          reference("business_goal", "goal-1"),
          reference("business_goal", "goal-1"),
          reference("finding", "gone"),
        ] as Parameters<typeof referenceTexts>[0],
        dossier as ResearchDossier,
      ),
    ).toEqual(["Trust", "Sell", "Why"]);
  });
});
