import { Field, Input, Textarea } from "@studio/design-system/components/field";
import type { ProjectMaterial } from "@studio/schemas";

import { ActionForm } from "@/components/action-form";

import { addMaterial } from "../../actions";

type Props = {
  refs: { orgId: string; projectId: string };
  materials: ProjectMaterial[];
  canAdd: boolean;
};

export function Materials({ refs, materials, canAdd }: Props) {
  if (!canAdd && materials.length === 0) return null;
  return (
    <section className="mt-10 grid max-w-prose gap-6 rounded-lg bg-surface p-6 sm:p-8">
      <div className="grid gap-2">
        <h2 className="text-lg font-semibold">Material for the research</h2>
        <p>
          {canAdd
            ? "Optional. Paste interview notes, customer comments or documents. The UX researcher quotes them and never searches the internet."
            : "The research is approved, so new material no longer changes it."}
        </p>
      </div>
      {materials.length > 0 ? (
        <ul className="divide-y border-y">
          {materials.map((material) => (
            <li key={material.id}>
              <details className="py-3">
                <summary className="cursor-pointer font-medium break-words">
                  {material.source_label}
                </summary>
                <p className="pt-2 break-words whitespace-pre-wrap">{material.content}</p>
              </details>
            </li>
          ))}
        </ul>
      ) : null}
      {canAdd ? (
        <ActionForm
          action={addMaterial.bind(null, refs)}
          submit="Add material"
          pending="Adding"
          secondary
        >
          <Field id="source_label" label="What it is">
            <Input
              id="source_label"
              name="source_label"
              placeholder="Interview with a customer"
              required
              maxLength={120}
            />
          </Field>
          <Field
            id="content"
            label="Text"
            hint="Up to 8,000 characters. It cannot be removed later, so leave out personal details."
          >
            <Textarea
              id="content"
              name="content"
              aria-describedby="content-hint"
              required
              maxLength={8000}
            />
          </Field>
        </ActionForm>
      ) : null}
    </section>
  );
}
