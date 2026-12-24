import type { ReactNode } from "react";

import { cn } from "../cn";
import { Button } from "../components/button";

export type SectionItem = { title: string; text: string; detail?: string };
/** Only places on the same page, so no text can ever become an outside link. */
export type SectionLink = { label: string; href: `#${string}` };

/** What every section accepts. Each one leaves out what it is not given. */
export type SectionContent = {
  brand?: string;
  headline: string;
  body?: string;
  items?: SectionItem[];
  button?: SectionLink;
  links?: SectionLink[];
  /** What each picture should show, until the client supplies it. */
  images?: string[];
};

export type Section = (content: SectionContent) => ReactNode;

/**
 * Sections follow the width of the element around them (`@tablet`), not of the window, so a
 * preview at phone width looks the same as a phone.
 */
export function Band({ children, className }: { children: ReactNode; className?: string }) {
  return (
    <section className={cn("px-4 py-group @tablet:px-8 @tablet:py-section", className)}>
      <div className="mx-auto grid max-w-page gap-group">{children}</div>
    </section>
  );
}

type TextProps = { children?: ReactNode; className?: string };

export function Headline({ children, className }: TextProps) {
  return (
    <h2 className={cn("font-heading text-xl leading-tight font-semibold break-words", className)}>
      {children}
    </h2>
  );
}

export function Lead({ children, className }: TextProps) {
  if (!children) return null;
  return (
    <p
      className={cn(
        "max-w-prose text-lg leading-normal break-words whitespace-pre-line text-muted-foreground",
        className,
      )}
    >
      {children}
    </p>
  );
}

export function Intro({ headline, body, className }: SectionContent & { className?: string }) {
  return (
    <div className={cn("grid gap-3", className)}>
      <Headline>{headline}</Headline>
      <Lead>{body}</Lead>
    </div>
  );
}

export function ItemTitle({ children, className }: TextProps) {
  return (
    <h3 className={cn("font-heading text-lg leading-snug font-semibold break-words", className)}>
      {children}
    </h3>
  );
}

type ActionProps = { button: SectionLink | undefined; onPrimary?: boolean; className?: string };

export function Action({ button, onPrimary = false, className }: ActionProps) {
  if (!button) return null;
  return (
    <Button
      asChild
      variant={onPrimary ? "inverse" : "primary"}
      className={cn(
        "h-auto min-h-12 max-w-full justify-self-start px-6 py-3 text-base whitespace-normal",
        className,
      )}
    >
      <a href={button.href}>{button.label}</a>
    </Button>
  );
}

type LinksProps = { links: SectionLink[] | undefined; label: string; className?: string };

export function Links({ links, label, className }: LinksProps) {
  if (!links?.length) return null;
  return (
    <nav aria-label={label} className={className}>
      <ul className="flex flex-wrap gap-x-6 gap-y-1">
        {links.map((link) => (
          <li key={link.label}>
            <a
              href={link.href}
              className="inline-block py-2 underline-offset-4 hover:underline focus-visible:outline-2"
            >
              {link.label}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  );
}

/** Holds the place of a picture and says what it should show. No picture is ever made up. */
export function Picture({ label, className }: { label: string | undefined; className?: string }) {
  if (!label) return null;
  return (
    <div
      className={cn(
        "grid min-w-0 place-items-center rounded-lg bg-muted p-6 text-center text-sm text-muted-foreground",
        className,
      )}
    >
      {label}
    </div>
  );
}
