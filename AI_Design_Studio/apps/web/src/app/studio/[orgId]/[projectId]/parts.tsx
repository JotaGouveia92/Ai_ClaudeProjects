import type { ReactNode } from "react";

/** The address of a project's page. */
export type ProjectBase = `/studio/${string}/${string}`;

/** Agent output is rendered as text only. It never becomes markup or a link. */
export function Part({ title, children }: { title: string; children: ReactNode }) {
  return (
    <section className="grid gap-2 border-t py-6 md:grid-cols-3 md:gap-8">
      <h3 className="font-semibold">{title}</h3>
      <div className="grid min-w-0 gap-2 break-words md:col-span-2">{children}</div>
    </section>
  );
}

export function List({ items }: { items: string[] }) {
  return (
    <ul className="grid list-disc gap-1 pl-5">
      {items.map((item) => (
        <li key={item}>{item}</li>
      ))}
    </ul>
  );
}
