import type { ResearchDossier, UXStrategy } from "@studio/schemas";

import { referenceTexts } from "@/components/references";

import { List, Part } from "./parts";

type Props = { strategy: UXStrategy; dossier: ResearchDossier | undefined };

export function StrategyReview({ strategy, dossier }: Props) {
  const names = new Map(strategy.sections.map((section) => [section.id, section.name]));
  const removed = strategy.removed_sections ?? [];
  return (
    <>
      <Part title="Page, top to bottom">
        <ol className="grid list-decimal gap-6 pl-5">
          {strategy.sections.map((section) => (
            <li key={section.id}>
              <p className="font-medium">{section.name}</p>
              <p>{section.purpose}</p>
              <dl className="mt-2 grid gap-1 text-sm text-muted-foreground">
                {section.key_message === section.purpose ? null : (
                  <div>
                    <dt className="inline font-medium">Message: </dt>
                    <dd className="inline">{section.key_message}</dd>
                  </div>
                )}
                <div>
                  <dt className="inline font-medium">Serves: </dt>
                  <dd className="inline">
                    {referenceTexts(section.traceability, dossier).join(". ")}
                  </dd>
                </div>
                <div>
                  <dt className="inline font-medium">Still needed: </dt>
                  <dd className="inline">{section.content_needed.join(". ")}</dd>
                </div>
              </dl>
            </li>
          ))}
        </ol>
      </Part>
      {removed.length > 0 ? (
        <Part title="Left out of the brief’s plan">
          <List items={removed.map((item) => `${item.brief_section}: ${item.reason}`)} />
        </Part>
      ) : null}
      <Part title="Menu">
        <p>{strategy.navigation.map((link) => link.label).join(" · ")}</p>
      </Part>
      <Part title="A visitor’s journey">
        <ol className="grid list-decimal gap-3 pl-5">
          {strategy.journey.map((step) => (
            <li key={step.name}>
              <span className="font-medium">{step.name}</span>
              <p>{step.visitor_goal}</p>
              <p className="text-sm text-muted-foreground">
                {step.section_ids.map((id) => names.get(id)).join(", ")}
              </p>
            </li>
          ))}
        </ol>
      </Part>
      <Part title="Advice for the whole page">
        <ul className="grid gap-3">
          {strategy.items.map((item) => (
            <li key={item.id}>
              <span className="font-medium">{item.title}</span>
              <p>{item.recommendation}</p>
            </li>
          ))}
        </ul>
      </Part>
    </>
  );
}
