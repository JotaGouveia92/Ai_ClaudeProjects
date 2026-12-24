import type { ReactNode } from "react";

import { cn } from "../cn";
import { Button } from "../components/button";

export type SectionItem = { title: string; text: string; detail?: string };
/** Only places on the same page, so no text can ever become an outside link. */
export type SectionLink = { label: string; href: `#${string}` };

/** Choices that adjust a section without changing its words. Each one left out keeps its own look. */
export type SectionLook = {
  tone?: "page" | "surface" | "muted" | "primary" | "accent" | "inverse" | null | undefined;
  heading?: "regular" | "large" | "huge" | null | undefined;
  align?: "start" | "centre" | null | undefined;
  /** On a wide screen, from 2 to 4. Narrower ones show fewer. */
  columns?: number | null | undefined;
  picture_side?: "start" | "end" | null | undefined;
};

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
  look?: SectionLook | undefined;
};

export type Section = (content: SectionContent) => ReactNode;

/**
 * Sections follow the width of the element around them (`@tablet`), not of the window, so a
 * preview at phone width looks the same as a phone.
 */
type BandProps = { children: ReactNode; look: SectionLook | undefined; tone?: SectionLook["tone"] };

/** `tone` is the section's own, used when the look has none. styles.css gives each its colours. */
export function Band({ children, look, tone = "page" }: BandProps) {
  return (
    <section
      data-tone={look?.tone ?? tone}
      className="px-4 py-group @tablet:px-8 @tablet:py-section"
    >
      <div className="mx-auto grid max-w-page gap-group">{children}</div>
    </section>
  );
}

const gridColumns = {
  2: "@prose:grid-cols-2",
  3: "@prose:grid-cols-2 @tablet:grid-cols-3",
  4: "@prose:grid-cols-2 @tablet:grid-cols-4",
} as const;

/** The classes for a list in columns. `usual` applies when the look does not say. */
export function columns(look: SectionLook | undefined, usual: keyof typeof gridColumns) {
  return gridColumns[(look?.columns ?? usual) as keyof typeof gridColumns] ?? gridColumns[usual];
}

/** For words that stand beside or above something they must line up with. */
export const still = (look: SectionLook | undefined): SectionLook => ({ ...look, align: null });

/** Puts a picture before or after the words. On a phone, the words of an opening stay first. */
export function pictureSide(look: SectionLook | undefined, usual: "start" | "end") {
  return (look?.picture_side ?? usual) === "end" ? "@tablet:order-last" : "@tablet:order-first";
}

type TextProps = { children?: ReactNode; className?: string | undefined };

const headingSizes = {
  regular: "text-xl",
  large: "text-xl @prose:text-2xl",
  huge: "text-2xl @tablet:text-3xl",
} as const;

type HeadlineProps = TextProps & {
  look: SectionLook | undefined;
  size?: keyof typeof headingSizes;
};

export function Headline({ children, className, look, size = "regular" }: HeadlineProps) {
  return (
    <h2
      className={cn(
        "font-heading leading-tight font-semibold break-words",
        headingSizes[look?.heading ?? size],
        className,
      )}
    >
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

export function Intro({ headline, body, look }: SectionContent) {
  const centred = look?.align === "centre";
  return (
    <div className={cn("grid gap-3", centred && "justify-items-center text-center")}>
      <Headline look={look}>{headline}</Headline>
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

type ActionProps = {
  button: SectionLink | undefined;
  look?: SectionLook | undefined;
  className?: string;
};

export function Action({ button, look, className }: ActionProps) {
  if (!button) return null;
  return (
    <Button
      asChild
      className={cn(
        "h-auto min-h-12 max-w-full px-6 py-3 text-base whitespace-normal",
        look?.align === "centre" ? "justify-self-center" : "justify-self-start",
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
        "grid min-w-0 place-items-center rounded-lg border bg-muted p-6 text-center text-sm text-muted-foreground",
        className,
      )}
    >
      {label}
    </div>
  );
}
