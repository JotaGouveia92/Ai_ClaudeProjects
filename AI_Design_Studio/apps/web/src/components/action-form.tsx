"use client";

import { Button } from "@studio/design-system/components/button";
import { type ReactNode, useActionState } from "react";

import type { ActionState } from "@/server/api";

type Props = {
  action: (state: ActionState, form: FormData) => Promise<ActionState>;
  submit: string;
  pending: string;
  secondary?: boolean;
  children: ReactNode;
};

/** A form that works before JavaScript loads and shows the API's own error message. */
export function ActionForm({ action, submit, pending, secondary = false, children }: Props) {
  const [state, formAction, isPending] = useActionState(action, {});
  return (
    <form action={formAction} className="grid gap-4">
      {children}
      <p role="alert" className="text-sm text-destructive empty:hidden">
        {state.error}
      </p>
      <Button
        type="submit"
        variant={secondary ? "outline" : "primary"}
        disabled={isPending}
        className="justify-self-start"
      >
        {isPending ? pending : submit}
      </Button>
    </form>
  );
}
