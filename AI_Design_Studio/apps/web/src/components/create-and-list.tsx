import type { Route } from "next";
import Link from "next/link";
import type { ReactNode } from "react";

type Item = { id: string; name: string; href: Route; note?: string };
type Props = { items: Item[]; empty: string; formTitle: string; form: ReactNode };

export function CreateAndList({ items, empty, formTitle, form }: Props) {
  return (
    <div className="grid items-start gap-12 md:grid-cols-3">
      <div className="md:col-span-2">
        {items.length === 0 ? (
          <p className="max-w-prose text-lg text-muted-foreground">{empty}</p>
        ) : (
          <ul className="divide-y border-y">
            {items.map((item) => (
              <li key={item.id}>
                <Link
                  href={item.href}
                  className="flex min-w-0 items-baseline justify-between gap-4 py-4 hover:text-primary"
                >
                  <span className="min-w-0 text-lg font-medium break-words">{item.name}</span>
                  <span className="shrink-0 text-sm text-muted-foreground">{item.note}</span>
                </Link>
              </li>
            ))}
          </ul>
        )}
      </div>
      <section className="grid gap-4 rounded-lg bg-surface p-6">
        <h2 className="font-semibold">{formTitle}</h2>
        {form}
      </section>
    </div>
  );
}
