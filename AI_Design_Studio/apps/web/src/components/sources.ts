import type { Artifact } from "@studio/schemas";

type ByKind = { [K in Artifact["kind"]]: Extract<Artifact, { kind: K }> };

/** The approved version a deliverable was made from, which may not be the newest. */
export function sourceOf<K extends Artifact["kind"]>(
  artifact: Artifact,
  all: Artifact[],
  kind: K,
): ByKind[K] | undefined {
  const ids = artifact.sources.map((source) => source.artifact_id);
  return all.find((a): a is ByKind[K] => a.kind === kind && ids.includes(a.id));
}
