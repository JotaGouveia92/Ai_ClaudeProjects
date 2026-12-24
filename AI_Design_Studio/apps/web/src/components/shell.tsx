import { Button } from "@studio/design-system/components/button";
import Link from "next/link";
import type { ReactNode } from "react";

import { signOut } from "@/server/auth-actions";

type Props = { title: string; back?: ReactNode; children: ReactNode };

export function Shell({ title, back, children }: Props) {
  return (
    <div className="mx-auto max-w-page px-4 pb-24 sm:px-8">
      <header className="flex items-center justify-between py-4">
        <Link href="/studio" className="font-semibold">
          AI Design Studio
        </Link>
        <div className="flex items-center gap-2">
          <Button asChild variant="ghost">
            <Link href="/studio/library">Library</Link>
          </Button>
          <form action={signOut}>
            <Button variant="ghost" type="submit">
              Sign out
            </Button>
          </form>
        </div>
      </header>
      <main>
        <div className="grid gap-2 pt-8 pb-10">
          {back ? <p className="text-sm text-muted-foreground">{back}</p> : null}
          <h1 className="text-xl font-semibold break-words sm:text-2xl">{title}</h1>
        </div>
        {children}
      </main>
    </div>
  );
}
