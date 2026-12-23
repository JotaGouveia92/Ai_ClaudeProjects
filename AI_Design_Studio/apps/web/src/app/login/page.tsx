import type { Metadata } from "next";

import { SignInForm } from "./sign-in-form";

export const metadata: Metadata = { title: "Sign in" };

export default async function LoginPage({ searchParams }: PageProps<"/login">) {
  const expired = (await searchParams).error === "link";
  return (
    <main className="mx-auto grid max-w-form gap-8 px-4 py-24">
      <div className="grid gap-2">
        <h1 className="text-2xl font-semibold">AI Design Studio</h1>
        <p className="text-muted-foreground">
          Sign in with your email. We send you a link, so there is no password.
        </p>
      </div>
      {expired ? (
        <p role="alert" className="text-destructive">
          That link has expired or was opened in another browser. Request a new one.
        </p>
      ) : null}
      <SignInForm />
    </main>
  );
}
