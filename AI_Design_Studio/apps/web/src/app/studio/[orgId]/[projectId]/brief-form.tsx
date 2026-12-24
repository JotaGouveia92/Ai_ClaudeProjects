import { Field, Input, Textarea } from "@studio/design-system/components/field";

import { ActionForm } from "@/components/action-form";

import { startRun } from "../../actions";

type Props = { refs: { orgId: string; projectId: string }; idempotencyKey: string };

const languages = [
  ["en", "English"],
  ["pt-PT", "Portuguese (Portugal)"],
  ["pt-BR", "Portuguese (Brazil)"],
  ["es", "Spanish"],
  ["fr", "French"],
  ["de", "German"],
] as const;

export function BriefForm({ refs, idempotencyKey }: Props) {
  return (
    <section className="grid max-w-prose gap-6 rounded-lg bg-surface p-6 sm:p-8">
      <h2 className="text-lg font-semibold">Tell us about the business</h2>
      <ActionForm action={startRun.bind(null, refs)} submit="Write the brief" pending="Starting">
        <input type="hidden" name="key" value={idempotencyKey} />
        <Field id="business_name" label="Business name">
          <Input id="business_name" name="business_name" required maxLength={120} />
        </Field>
        <Field
          id="description"
          label="What it does"
          hint="What you sell, to whom, and what makes people choose you."
        >
          <Textarea
            id="description"
            name="description"
            aria-describedby="description-hint"
            required
            minLength={20}
            maxLength={8000}
          />
        </Field>
        <Field id="goal" label="What the page should achieve">
          <Input id="goal" name="goal" required maxLength={600} />
        </Field>
        <Field id="audience" label="Who it is for (optional)">
          <Input id="audience" name="audience" maxLength={600} />
        </Field>
        <Field
          id="deadline"
          label="Deadline (optional)"
          hint="A date or an event, such as “before the March fair”."
        >
          <Input id="deadline" name="deadline" aria-describedby="deadline-hint" maxLength={120} />
        </Field>
        <Field
          id="out_of_scope"
          label="Out of scope (optional)"
          hint="What this page should not do or promise."
        >
          <Textarea
            id="out_of_scope"
            name="out_of_scope"
            aria-describedby="out_of_scope-hint"
            maxLength={600}
          />
        </Field>
        <Field
          id="intensity"
          label="How bold the page should be"
          hint="Calm is quiet and measured. Bold has very large type and blocks of colour."
        >
          <select
            id="intensity"
            name="intensity"
            aria-describedby="intensity-hint"
            className="h-10 w-full rounded-md border border-input bg-surface px-3"
          >
            <option value="">Let the art director propose</option>
            <option value="calm">Calm</option>
            <option value="bold">Bold</option>
          </select>
        </Field>
        <Field id="language" label="Page language">
          <select
            id="language"
            name="language"
            className="h-10 w-full rounded-md border border-input bg-surface px-3"
          >
            {languages.map(([code, name]) => (
              <option key={code} value={code}>
                {name}
              </option>
            ))}
          </select>
        </Field>
      </ActionForm>
    </section>
  );
}
