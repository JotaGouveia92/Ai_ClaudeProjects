import type { PageCopy, UXStrategy } from "@studio/schemas";

import { List, Part } from "./parts";

type Props = { copy: PageCopy; strategy: UXStrategy | undefined };

export function CopyReview({ copy, strategy }: Props) {
  const names = new Map(strategy?.sections.map((section) => [section.id, section.name]));
  const questions = copy.open_questions ?? [];
  return (
    <>
      <Part title="In search results">
        <p className="font-medium">{copy.page_title}</p>
        <p>{copy.page_description}</p>
      </Part>
      {copy.sections.map((section, index) => (
        <Part
          key={section.section_id}
          title={`${index + 1}. ${names.get(section.section_id) ?? section.section_id}`}
        >
          <p className="text-lg font-semibold">{section.headline}</p>
          <p className="whitespace-pre-line">{section.body}</p>
          {section.items?.length ? (
            <dl className="grid gap-3">
              {section.items.map((item) => (
                <div key={item.title}>
                  <dt className="font-medium">{item.title}</dt>
                  <dd>{item.text}</dd>
                </div>
              ))}
            </dl>
          ) : null}
          {section.button ? (
            <p>
              <span className="text-sm text-muted-foreground">Button: </span>
              <span className="font-medium">{section.button}</span>
            </p>
          ) : null}
          {section.missing_facts?.length ? (
            <p className="text-sm text-muted-foreground">
              <span className="font-medium">Still needed: </span>
              {section.missing_facts.join(". ")}
            </p>
          ) : null}
        </Part>
      ))}
      {questions.length > 0 ? (
        <Part title="Questions for you">
          <List items={questions} />
        </Part>
      ) : null}
    </>
  );
}
