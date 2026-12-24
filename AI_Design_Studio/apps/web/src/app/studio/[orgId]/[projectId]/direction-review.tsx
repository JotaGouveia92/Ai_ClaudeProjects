import type { PageCopy, ResearchDossier, VisualDirection } from "@studio/schemas";

import { fontFamilies } from "@studio/design-system/theme";
import library from "@studio/schemas/design-library";
import Link from "next/link";

import { referenceTexts } from "@/components/references";

import { ColourRoles } from "./colour-roles";
import { DirectionSample } from "./direction-sample";
import { List, Part, type ProjectBase } from "./parts";

type Props = {
  base: ProjectBase;
  artifactId: string;
  direction: VisualDirection;
  dossier: ResearchDossier | undefined;
  copy: PageCopy | undefined;
};

const density = {
  compact: "A compact page.",
  regular: "A page with regular spacing.",
  airy: "An airy page.",
} as const;

const componentNames = {
  straight: "Straight",
  soft: "Soft",
  round: "Round",
  marked: "Outlined",
} as const;

export function DirectionReview({ base, artifactId, direction, dossier, copy }: Props) {
  const { tokens } = direction;
  const { sm, md, lg } = tokens.radius;
  const start = library.starting_points.find(({ id }) => id === direction.starting_point);
  const avoid = direction.avoid ?? [];
  const questions = direction.open_questions ?? [];
  return (
    <>
      <Part title="Concept">
        <p className="text-lg">{direction.concept}</p>
        <p className="text-muted-foreground">{direction.mood.join(" · ")}</p>
      </Part>
      {copy ? (
        <section className="grid gap-4 border-t py-6">
          <h3 className="font-semibold">Sample with the approved words</h3>
          <div className="grid gap-6 md:grid-cols-2">
            <DirectionSample {...{ base, artifactId, copy, tokens }} theme="light" />
            <DirectionSample {...{ base, artifactId, copy, tokens }} theme="dark" />
          </div>
          <p className="text-sm text-muted-foreground">
            The page layout is the next stage.{" "}
            <Link href={`${base}/design-system/${artifactId}`} className="underline">
              See every section of the design system in this look
            </Link>
          </p>
        </section>
      ) : null}
      <Part title="Principles">
        <ul className="grid gap-3">
          {direction.principles.map((principle) => (
            <li key={principle.title}>
              <span className="font-medium">{principle.title}</span>
              <p>{principle.rule}</p>
              <p className="text-sm text-muted-foreground">
                <span className="font-medium">Serves: </span>
                {referenceTexts(principle.traceability, dossier).join(". ")}
              </p>
            </li>
          ))}
        </ul>
      </Part>
      <Part title="Colours, light and dark">
        <ColourRoles tokens={tokens} />
      </Part>
      <Part title="Type, corners and space">
        <List
          items={[
            tokens.intensity === "bold"
              ? "Bold: headlines as wide as the screen and blocks of colour"
              : "Calm: quiet colours and measured headlines",
            ...(tokens.components
              ? [`${componentNames[tokens.components]} buttons and cards`]
              : []),
            ...(tokens.motif ? [`Drawing: ${tokens.motif}`] : []),
            ...(start ? [`Started from the library’s “${start.name}”`] : []),
            `Headings in ${fontFamilies[tokens.heading_font].name}, text in ${fontFamilies[tokens.body_font].name}`,
            `Corners of ${sm}, ${md} and ${lg} pixels, from small to large elements`,
            `${density[tokens.density]} ${direction.spacing}`,
          ]}
        />
      </Part>
      <Part title="Images">
        <List items={direction.imagery} />
      </Part>
      {avoid.length > 0 ? (
        <Part title="Avoid">
          <List items={avoid} />
        </Part>
      ) : null}
      {questions.length > 0 ? (
        <Part title="Questions for you">
          <List items={questions} />
        </Part>
      ) : null}
    </>
  );
}
