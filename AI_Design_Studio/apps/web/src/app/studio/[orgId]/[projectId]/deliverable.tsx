import type { Artifact } from "@studio/schemas";
import { Status } from "@studio/design-system/components/status";

import { stageOf } from "@/components/stages";

import { BriefReview } from "./brief-review";
import { DossierReview } from "./dossier-review";
import { StrategyReview } from "./strategy-review";

type Props = { artifact: Artifact; all: Artifact[] };

function Content({ artifact, all }: Props) {
  switch (artifact.kind) {
    case "creative_brief":
      return <BriefReview brief={artifact.content} />;
    case "research_dossier":
      return <DossierReview dossier={artifact.content} />;
    case "ux_strategy": {
      // The research this plan was made from, which may not be the newest.
      const ids = artifact.sources.map((source) => source.artifact_id);
      const research = all.find((a) => a.kind === "research_dossier" && ids.includes(a.id));
      const dossier = research?.kind === "research_dossier" ? research.content : undefined;
      return <StrategyReview strategy={artifact.content} dossier={dossier} />;
    }
  }
}

function Notices({ artifact }: { artifact: Artifact }) {
  const sources = artifact.sources.map((s) => `${stageOf(s.kind).name} version ${s.version}`);
  return (
    <div className="mb-6 grid justify-items-start gap-2">
      {artifact.simulated ? (
        <p className="flex flex-wrap items-baseline gap-3">
          <Status tone="attention">Simulated content</Status>
          <span>The free simulator rearranged what you entered. No AI model wrote this.</span>
        </p>
      ) : null}
      {artifact.outdated ? (
        <p className="flex flex-wrap items-baseline gap-3">
          <Status tone="danger">Out of date</Status>
          <span>The work it was made from has a newer approved version.</span>
        </p>
      ) : null}
      {sources.length > 0 ? (
        <p className="text-sm text-muted-foreground">Made from {sources.join(" and ")}.</p>
      ) : null}
    </div>
  );
}

export function Deliverable({ artifact, all }: Props) {
  return (
    <article className="mb-10">
      <h2 className="mb-4 text-lg font-semibold">
        {stageOf(artifact.kind).title}, version {artifact.version}
      </h2>
      <Notices artifact={artifact} />
      <Content artifact={artifact} all={all} />
    </article>
  );
}

const marks = {
  approved: ["success", "Approved"],
  rejected: ["neutral", "Changes requested"],
  draft: ["neutral", "Draft"],
} as const;

/** Earlier work, one line each until someone opens it. */
export function FoldedDeliverable({ artifact, all, open }: Props & { open: boolean }) {
  const [tone, label] = marks[artifact.status];
  return (
    <details open={open} className="border-t py-4">
      <summary className="cursor-pointer">
        <h2 className="mr-2 inline font-semibold">
          {stageOf(artifact.kind).title}, version {artifact.version}
        </h2>{" "}
        <Status tone={tone}>{label}</Status>{" "}
        {artifact.outdated ? <Status tone="danger">Out of date</Status> : null}
      </summary>
      <div className="pt-6">
        <Notices artifact={artifact} />
        <Content artifact={artifact} all={all} />
      </div>
    </details>
  );
}
