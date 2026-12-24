import type { Artifact } from "@studio/schemas";

export type Stage = { kind: Artifact["kind"]; name: string; title: string; role: string };

/** The studio's team, in the order it works. The API runs the stages, this only names them. */
export const stages: readonly Stage[] = [
  { kind: "creative_brief", name: "brief", title: "Creative brief", role: "brief analyst" },
  { kind: "research_dossier", name: "research", title: "Research", role: "UX researcher" },
  { kind: "ux_strategy", name: "page plan", title: "Page plan", role: "UX strategist" },
  { kind: "page_copy", name: "page copy", title: "Page copy", role: "copywriter" },
  {
    kind: "visual_direction",
    name: "visual direction",
    title: "Visual direction",
    role: "art director",
  },
  { kind: "page_layout", name: "page layout", title: "Page layout", role: "UI designer" },
];

export function stageOf(kind: Artifact["kind"]): Stage {
  return stages.find((stage) => stage.kind === kind)!;
}
