import { Field, Textarea } from "@studio/design-system/components/field";

import { ActionForm } from "@/components/action-form";

import { decide } from "../../actions";

type Props = {
  refs: { orgId: string; projectId: string; approvalId: string };
  /** Such as “page plan version 2”: two stages can wait at once in one project. */
  label: string;
};

export function DecisionForms({ refs, label }: Props) {
  const commentId = `comment-${refs.approvalId}`;
  return (
    <div className="grid gap-px overflow-hidden rounded-lg md:grid-cols-2">
      <section className="grid content-start gap-4 bg-surface p-6">
        <h2 className="font-semibold">Approve {label}</h2>
        <p>Later stages build on it, and it can no longer be edited.</p>
        <ActionForm
          action={decide.bind(null, refs, "approved")}
          submit={`Approve ${label}`}
          pending="Approving"
        >
          {null}
        </ActionForm>
      </section>
      <section className="grid content-start gap-4 bg-surface p-6">
        <h2 className="font-semibold">Ask for changes to {label}</h2>
        <ActionForm
          action={decide.bind(null, refs, "rejected")}
          submit="Request a new version"
          pending="Sending"
          secondary
        >
          <Field id={commentId} label="What should change">
            <Textarea id={commentId} name="comment" required maxLength={2000} />
          </Field>
        </ActionForm>
      </section>
    </div>
  );
}
