import type { CreativeBrief } from "@studio/schemas";

import { List, Part } from "./parts";

export function BriefReview({ brief }: { brief: CreativeBrief }) {
  return (
    <>
      <p className="mb-8 max-w-prose text-lg break-words">{brief.summary}</p>
      <Part title="Audience">
        {brief.audience.map((segment) => (
          <div key={segment.name}>
            <p className="font-medium">{segment.name}</p>
            <List items={segment.needs} />
          </div>
        ))}
      </Part>
      <Part title="Goals">
        <List items={brief.goals} />
      </Part>
      <Part title="Main button">
        <p>{brief.primary_call_to_action}</p>
      </Part>
      <Part title="Tone">
        <p>{brief.tone.join(", ")}</p>
      </Part>
      <Part title="Page, top to bottom">
        <ol className="grid list-decimal gap-3 pl-5">
          {brief.sections.map((section) => (
            <li key={section.name}>
              <span className="font-medium">{section.name}</span>
              <p className="text-muted-foreground">{section.purpose}</p>
            </li>
          ))}
        </ol>
      </Part>
      {brief.assumptions.length > 0 ? (
        <Part title="Assumed">
          <List items={brief.assumptions} />
        </Part>
      ) : null}
      {brief.open_questions.length > 0 ? (
        <Part title="Questions for you">
          <List items={brief.open_questions} />
        </Part>
      ) : null}
    </>
  );
}
