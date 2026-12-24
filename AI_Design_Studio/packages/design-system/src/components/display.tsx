import type { ReactNode } from "react";

import { cn } from "../cn";
import { Icon } from "./icon";

type BreadcrumbsProps = { label: string; links: { label: string; href: string }[]; here: string };

export function Breadcrumbs({ label, links, here }: BreadcrumbsProps) {
  return (
    <nav aria-label={label}>
      <ol className="flex flex-wrap items-center gap-2 text-sm">
        {links.map((link) => (
          <li key={link.href} className="flex items-center gap-2">
            <a
              href={link.href}
              className="py-1 underline-offset-4 hover:underline focus-visible:outline-2"
            >
              {link.label}
            </a>
            <Icon name="chevron" className="size-4 -rotate-90 text-muted-foreground" />
          </li>
        ))}
        <li aria-current="page" className="rounded-button bg-muted px-3 py-1">
          {here}
        </li>
      </ol>
    </nav>
  );
}

/** Something a visitor should know at this point, apart from the running text. */
export function Note({ title, children }: { title: string; children: ReactNode }) {
  return (
    <div className="flex gap-3 rounded-lg card bg-surface p-4">
      <span className="grid size-6 shrink-0 place-items-center rounded-full bg-primary text-primary-foreground">
        <Icon name="check" className="size-4" />
      </span>
      <div className="min-w-0">
        <p className="font-semibold">{title}</p>
        <div className="text-muted-foreground">{children}</div>
      </div>
    </div>
  );
}

/** Points of equal weight, each with a mark of the client's own colour. */
export function CheckList({ items }: { items: string[] }) {
  return (
    <ul className="grid gap-2">
      {items.map((item) => (
        <li key={item} className="flex gap-3">
          <Icon name="check" className="mt-0.5 text-primary" />
          <span className="min-w-0">{item}</span>
        </li>
      ))}
    </ul>
  );
}

/** Stands for a person until there is a portrait. The name is always written beside it. */
export function Initials({ name, className }: { name: string; className?: string }) {
  const words = name.split(/\s+/);
  const letters = [words[0], words.length > 1 ? words.at(-1) : ""].map((word) => word?.charAt(0));
  return (
    <span
      aria-hidden="true"
      className={cn(
        "grid size-12 shrink-0 place-items-center rounded-full bg-accent font-semibold text-accent-foreground",
        className,
      )}
    >
      {letters.join("")}
    </span>
  );
}

type RowProps = {
  title: string;
  text?: string;
  /** What stands first, such as `Initials` or a small picture. */
  before?: ReactNode;
  /** What stands last, such as a price or a button. */
  after?: ReactNode;
};

/** One entry of a list: a person, a booking, a document. */
export function Row({ title, text, before, after }: RowProps) {
  return (
    <div className="flex items-center gap-4 rounded-lg card bg-surface p-4">
      {before}
      <div className="min-w-0 flex-1">
        <p className="font-semibold break-words">{title}</p>
        {text ? <p className="text-sm text-muted-foreground">{text}</p> : null}
      </div>
      {after}
    </div>
  );
}

/** `label` says what is being waited for. It stands still for people who ask for less motion. */
export function Spinner({ label }: { label: string }) {
  return (
    <span role="status" className="inline-flex items-center gap-3">
      <span
        aria-hidden="true"
        className="size-6 animate-spin rounded-full border-2 border-t-primary motion-reduce:animate-none"
      />
      <span>{label}</span>
    </span>
  );
}
