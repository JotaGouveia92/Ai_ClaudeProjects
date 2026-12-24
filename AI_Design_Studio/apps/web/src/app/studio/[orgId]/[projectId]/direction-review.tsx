import type { PageCopy, ResearchDossier, VisualDirection } from "@studio/schemas";

import { referenceTexts } from "@/components/references";

import { DirectionSample, Swatch } from "./direction-sample";
import { List, Part } from "./parts";

type Props = {
  direction: VisualDirection;
  dossier: ResearchDossier | undefined;
  copy: PageCopy | undefined;
};

const fonts = {
  instrument_sans: "Instrument Sans",
  system_sans: "the visitor’s own sans serif",
  system_serif: "the visitor’s own serif",
} as const;

/** What each colour is for, in the order a person meets it on the page. */
const roles = [
  ["primary", "Buttons and links"],
  ["primary_foreground", "Text on buttons"],
  ["background", "Page"],
  ["foreground", "Text"],
  ["surface", "Cards"],
  ["muted", "Quiet areas"],
  ["muted_foreground", "Secondary text"],
  ["border", "Lines"],
  ["input", "Form field edges"],
  ["ring", "Keyboard focus"],
] as const;

export function DirectionReview({ direction, dossier, copy }: Props) {
  const { tokens } = direction;
  const { sm, md, lg } = tokens.radius;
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
            <DirectionSample tokens={tokens} theme="light" copy={copy} />
            <DirectionSample tokens={tokens} theme="dark" copy={copy} />
          </div>
          <p className="text-sm text-muted-foreground">
            This shows colour, type and corners only. The page layout is a later stage.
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
        <ul className="grid gap-3 sm:grid-cols-2">
          {roles.map(([name, use]) => (
            <li key={name} className="flex items-center gap-3">
              <Swatch color={tokens.light[name]} />
              <Swatch color={tokens.dark[name]} />
              <span>
                {use}
                <span className="block text-sm text-muted-foreground">
                  {tokens.light[name]} and {tokens.dark[name]}
                </span>
              </span>
            </li>
          ))}
        </ul>
      </Part>
      <Part title="Type, corners and space">
        <List
          items={[
            `Headings in ${fonts[tokens.heading_font]}, text in ${fonts[tokens.body_font]}`,
            `Corners of ${sm}, ${md} and ${lg} pixels, from small to large elements`,
            direction.spacing,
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
