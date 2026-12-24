import type { SectionKind } from "@studio/design-system/sections";
import type { Artifact, PageLayout } from "@studio/schemas";
import Link from "next/link";

import { ClientPage } from "@/components/client-page";
import { sectionNames } from "@/components/section-names";
import { sourceOf } from "@/components/sources";

import { ClientTheme } from "./client-theme";
import { List, Part, type ProjectBase } from "./parts";

type Props = { base: ProjectBase; artifact: Artifact; layout: PageLayout; all: Artifact[] };

function blockName(block: string) {
  const [kind, version] = block.split(".") as [SectionKind, string];
  return `${sectionNames[kind]}, ${version}`;
}

const tones = {
  page: "on the page colour",
  surface: "on the card colour",
  muted: "on the quiet colour",
  primary: "on the main colour",
  accent: "on the highlight colour",
  second: "on the second colour",
  inverse: "with page and text colours swapped",
} as const;

/** The section's version and what was adjusted, in words. */
function describe(section: PageLayout["sections"][number]) {
  const { block, tone, heading, align, columns, picture_side: side, band } = section;
  return [
    blockName(block),
    tone && tones[tone],
    heading && `${heading} headline`,
    align && (align === "centre" ? "centred" : "aligned to the start"),
    columns && `${columns} columns`,
    side && `picture at the ${side}`,
    band && "with a strip of the drawing",
  ]
    .filter(Boolean)
    .join(", ");
}

export function LayoutReview({ base, artifact, layout, all }: Props) {
  const strategy = sourceOf(artifact, all, "ux_strategy")?.content;
  const copy = sourceOf(artifact, all, "page_copy")?.content;
  const direction = sourceOf(artifact, all, "visual_direction");
  const names = new Map(strategy?.sections.map((section) => [section.id, section.name]));
  const questions = layout.open_questions ?? [];
  return (
    <>
      {strategy && copy && direction ? (
        <section className="grid gap-4 border-t py-6">
          <div className="flex flex-wrap items-baseline justify-between gap-3">
            <h3 className="font-semibold">The page</h3>
            <Link href={`${base}/preview/${artifact.id}`} className="underline">
              Preview on phone, tablet and desktop
            </Link>
          </div>
          <div className="outline outline-border">
            <ClientTheme base={base} artifactId={direction.id} theme="light">
              <ClientPage
                id={artifact.id}
                {...{ layout, copy, strategy }}
                motif={direction.content.tokens.motif}
              />
            </ClientTheme>
          </div>
          <p className="text-sm text-muted-foreground">
            Picture areas say what each picture should show. The client supplies the pictures.
          </p>
        </section>
      ) : null}
      <Part title="How the page works">
        <p className="text-lg">{layout.concept}</p>
      </Part>
      <Part title="Sections and why">
        <ol className="grid gap-4">
          {layout.sections.map((section, index) => (
            <li key={section.section_id}>
              <p className="font-medium">
                {index + 1}. {names.get(section.section_id) ?? section.section_id}
              </p>
              <p className="text-sm text-muted-foreground">{describe(section)}</p>
              <p>{section.reason}</p>
            </li>
          ))}
        </ol>
      </Part>
      {questions.length > 0 ? (
        <Part title="Questions for you">
          <List items={questions} />
        </Part>
      ) : null}
    </>
  );
}
