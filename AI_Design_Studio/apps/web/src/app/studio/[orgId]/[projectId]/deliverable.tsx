import type { Artifact } from "@studio/schemas";
import { Status } from "@studio/design-system/components/status";

import { stageOf, stages } from "@/components/stages";

import { BriefReview } from "./brief-review";
import { CopyReview } from "./copy-review";
import { DirectionReview } from "./direction-review";
import { DossierReview } from "./dossier-review";
import type { ProjectBase } from "./parts";
import { StrategyReview } from "./strategy-review";

type Props = { artifact: Artifact; all: Artifact[]; base: ProjectBase };

type Contents = { [A in Artifact as A["kind"]]: A["content"] };

/** The approved version this one was made from, which may not be the newest. */
function sourceOf<K extends keyof Contents>({ artifact, all }: Omit<Props, "base">, kind: K) {
  const ids = artifact.sources.map((source) => source.artifact_id);
  const source = all.find((a) => a.kind === kind && ids.includes(a.id));
  return source?.content as Contents[K] | undefined;
}

function Content({ artifact, all, base }: Props) {
  switch (artifact.kind) {
    case "creative_brief":
      return <BriefReview brief={artifact.content} />;
    case "research_dossier":
      return <DossierReview dossier={artifact.content} />;
    case "ux_strategy": {
      const dossier = sourceOf({ artifact, all }, "research_dossier");
      return <StrategyReview strategy={artifact.content} dossier={dossier} />;
    }
    case "page_copy": {
      const strategy = sourceOf({ artifact, all }, "ux_strategy");
      return <CopyReview copy={artifact.content} strategy={strategy} />;
    }
    case "visual_direction": {
      const dossier = sourceOf({ artifact, all }, "research_dossier");
      const copy = sourceOf({ artifact, all }, "page_copy");
      return (
        <DirectionReview
          base={base}
          artifactId={artifact.id}
          direction={artifact.content}
          dossier={dossier}
          copy={copy}
        />
      );
    }
  }
}

function Notices({ artifact }: { artifact: Artifact }) {
  const sources = stages.flatMap(({ kind, name }) =>
    artifact.sources.filter((s) => s.kind === kind).map((s) => `${name} version ${s.version}`),
  );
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
        <p className="text-sm text-muted-foreground">
          Made from {new Intl.ListFormat("en").format(sources)}.
        </p>
      ) : null}
    </div>
  );
}

export function Deliverable({ artifact, all, base }: Props) {
  return (
    <article className="mb-10">
      <h2 className="mb-4 text-lg font-semibold">
        {stageOf(artifact.kind).title}, version {artifact.version}
      </h2>
      <Notices artifact={artifact} />
      <Content artifact={artifact} all={all} base={base} />
    </article>
  );
}

const marks = {
  approved: ["success", "Approved"],
  rejected: ["neutral", "Changes requested"],
  draft: ["neutral", "Draft"],
} as const;

/** Earlier work, one line each until someone opens it. */
export function FoldedDeliverable({ artifact, all, base, open }: Props & { open: boolean }) {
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
        <Content artifact={artifact} all={all} base={base} />
      </div>
    </details>
  );
}
