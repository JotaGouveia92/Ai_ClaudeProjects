import type { ResearchDossier } from "@studio/schemas";

import { List, Part } from "./parts";

const day = new Intl.DateTimeFormat("en-GB", { dateStyle: "medium" });

export function DossierReview({ dossier }: { dossier: ResearchDossier }) {
  const { evidence = [], findings = [], assumptions = [], open_questions = [] } = dossier;
  const source = new Map(evidence.map((item) => [item.id, item.source_label]));
  return (
    <>
      <p className="mb-8 max-w-prose text-lg break-words">{dossier.project_context}</p>
      <Part title="Goals">
        <List items={dossier.business_goals} />
      </Part>
      <Part title="What visitors need">
        <List items={dossier.audience_needs} />
      </Part>
      <Part title="What the material shows">
        {findings.length === 0 ? (
          <p>No material was supplied, so nothing here is backed by evidence yet.</p>
        ) : (
          <ul className="grid gap-3">
            {findings.map((finding) => (
              <li key={finding.id}>
                <p>{finding.statement}</p>
                <p className="text-sm text-muted-foreground">
                  From {finding.evidence_ids.map((id) => source.get(id)).join(", ")}
                </p>
              </li>
            ))}
          </ul>
        )}
      </Part>
      {evidence.length > 0 ? (
        <Part title="Quotes from your material">
          {evidence.map((item) => (
            <figure key={item.id} className="grid gap-1 rounded-lg bg-surface p-4">
              <blockquote>“{item.excerpt}”</blockquote>
              <figcaption className="text-sm text-muted-foreground">
                {item.source_label}, added {day.format(new Date(item.captured_at))}
              </figcaption>
            </figure>
          ))}
        </Part>
      ) : null}
      {assumptions.length > 0 ? (
        <Part title="Assumed, not proven">
          <ul className="grid gap-3">
            {assumptions.map((item) => (
              <li key={item.id}>
                <p>{item.statement}</p>
                <p className="text-sm text-muted-foreground">
                  {item.reason} {item.validation_question}
                </p>
              </li>
            ))}
          </ul>
        </Part>
      ) : null}
      {open_questions.length > 0 ? (
        <Part title="Questions for you">
          <List items={open_questions} />
        </Part>
      ) : null}
    </>
  );
}
