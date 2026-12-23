"use client";

import { Button } from "@studio/design-system/components/button";

export default function ErrorPage({ reset }: { error: Error; reset: () => void }) {
  return (
    <main className="mx-auto grid max-w-form gap-4 px-4 py-24">
      <h1 className="text-xl font-semibold">This page did not load</h1>
      <p>The studio service did not answer. Your work is saved.</p>
      <Button onClick={reset} className="justify-self-start">
        Try again
      </Button>
    </main>
  );
}
