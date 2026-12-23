"use client";

import { Button } from "@studio/design-system/components/button";
import { Field, Input } from "@studio/design-system/components/field";
import { useActionState } from "react";

import { requestSignInLink } from "@/server/auth-actions";

export function SignInForm() {
  const [state, action, pending] = useActionState(requestSignInLink, {});
  if (state.sentTo) {
    return (
      <p role="status">
        Check <strong className="break-words">{state.sentTo}</strong> for a sign-in link. Open it in
        this browser.
      </p>
    );
  }
  return (
    <form action={action} className="grid gap-4">
      <Field id="email" label="Email">
        <Input id="email" name="email" type="email" autoComplete="email" required />
      </Field>
      <p role="alert" className="text-sm text-destructive empty:hidden">
        {state.error}
      </p>
      <Button type="submit" disabled={pending}>
        {pending ? "Sending link" : "Send sign-in link"}
      </Button>
    </form>
  );
}
