import type { Artifact } from "@studio/schemas";
import type { ReactNode } from "react";

function Part({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="grid gap-2 border-t py-6 md:grid-cols-3 md:gap-8">
      <h3 className="font-semibold">{title}</h3>
      <div className="grid min-w-0 gap-2 break-words md:col-span-2">{children}</div>
    </section>
  );
}

function List({ items }: { items: string[] }) {
  return (
    <ul className="grid list-disc gap-1 pl-5">
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}

/** Agent output is rendered as text only. It never becomes markup or a link. */
export function BriefReview({ artifact }: { artifact: Artifact }) {
  const brief = artifact.content;
  return (
    <article className="mb-10">
      <h2 className="mb-1 text-lg font-semibold">Creative brief, version {artifact.version}</h2>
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
    </article>
  );
}
