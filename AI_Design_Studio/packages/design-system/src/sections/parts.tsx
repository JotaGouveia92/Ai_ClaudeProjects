import type { ReactNode } from "react";

import { cn } from "../cn";
import { Button } from "../components/button";
import { headlineLength } from "./headline";
import { Motif, type MotifName } from "./motif";

export type SectionItem = { title: string; text: string; detail?: string };
/** Only places on the same page, so no text can ever become an outside link. */
export type SectionLink = { label: string; href: `#${string}` };

/** Choices that adjust a section without changing its words. Each one left out keeps its own look. */
export type SectionLook = {
  tone?:
    "page" | "surface" | "muted" | "primary" | "accent" | "second" | "inverse" | null | undefined;
  heading?: "regular" | "large" | "huge" | null | undefined;
  align?: "start" | "centre" | null | undefined;
  /** On a wide screen, from 2 to 4. Narrower ones show fewer. */
  columns?: number | null | undefined;
  picture_side?: "start" | "end" | null | undefined;
  /** A strip of the client's drawing below the section. */
  band?: boolean | undefined;
  motif?: MotifName | null | undefined;
  /** What the drawing called `letter` shows. */
  letter?: string | undefined;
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
type BandProps = {
  children: ReactNode;
  look: SectionLook | undefined;
  tone?: SectionLook["tone"];
  /** Lets the content reach the edges and bring its own room. */
  bleed?: boolean;
  /** Stands below the content, outside its tone, for blocks that have tones of their own. */
  after?: ReactNode;
};

/** `tone` is the section's own, used when the look has none. styles.css gives each its colours. */
export function Band({ children, look, tone = "page", bleed = false, after }: BandProps) {
  return (
    <section>
      <div
        data-tone={look?.tone ?? tone}
        className={cn(!bleed && "px-4 py-group @tablet:px-8 @tablet:py-section")}
      >
        <div className={cn(!bleed && "room-page mx-auto grid max-w-page gap-group")}>
          {children}
        </div>
      </div>
      {after}
      {look?.band && look.motif && look.motif !== "letter" ? (
        <div data-tone="accent" aria-hidden="true">
          <div className="grid h-40 auto-cols-fr grid-flow-col overflow-hidden @tablet:h-60">
            {[0, 1, 2, 3].map((piece) => (
              <Motif
                key={piece}
                name={look.motif!}
                variant={look.motif === "vessels" ? piece : 0}
              />
            ))}
          </div>
        </div>
      ) : null}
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
  small: "headline-small",
  regular: "headline-regular",
  large: "headline-large",
  huge: "headline-huge",
} as const;

type HeadlineProps = {
  children: string;
  className?: string | undefined;
  look: SectionLook | undefined;
  size?: keyof typeof headingSizes;
  /** Covers a line that runs behind the words, as in an opening with a frame. */
  covers?: boolean;
};

export function Headline({ children, className, look, size = "regular", covers }: HeadlineProps) {
  return (
    <h2
      className={cn(
        "headline heading break-words",
        headingSizes[look?.heading ?? size],
        headlineLength(children),
        className,
      )}
    >
      {covers ? (
        <span className="-ml-3 ground box-decoration-clone px-3">
          {/* Stands above the covers of all lines, or a line would hide the one before it. */}
          <span className="relative">{children}</span>
        </span>
      ) : (
        children
      )}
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

/** `part` says how much of the width the words have, as in styles.css. */
export function Intro({ headline, body, look, part }: SectionContent & { part?: string }) {
  const centred = look?.align === "centre";
  return (
    <div className={cn("grid gap-3", centred && "justify-items-center text-center")}>
      <Headline look={look} className={part}>
        {headline}
      </Headline>
      <Lead>{body}</Lead>
    </div>
  );
}

export function ItemTitle({ children, className }: TextProps) {
  return (
    <h3 className={cn("item-title heading leading-snug break-words", className)}>{children}</h3>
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
      size="large"
      className={cn(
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

type PictureProps = {
  label: string | undefined;
  className?: string | undefined;
};

/** Holds the place of a picture and says what it should show. No picture is ever made up. */
export function Picture({ label, className }: PictureProps) {
  if (!label) return null;
  return (
    <div
      className={cn(
        "relative grid min-w-0 place-items-center overflow-hidden rounded-lg border bg-muted p-4 text-center text-sm text-muted-foreground",
        className,
      )}
    >
      <Cross />
      <span className="relative max-w-full bg-inherit px-2 py-1 break-words">{label}</span>
    </div>
  );
}

/** The two lines that mark a picture's place in any shape. */
export function Cross() {
  return (
    <svg
      viewBox="0 0 100 100"
      preserveAspectRatio="none"
      aria-hidden="true"
      className="absolute inset-0 size-full stroke-muted-foreground opacity-30"
    >
      <path d="M0 0 100 100M100 0 0 100" vectorEffect="non-scaling-stroke" />
    </svg>
  );
}

const tileTones = ["primary", "accent", "second", "inverse"] as const;

type TileProps = {
  index: number;
  look: SectionLook | undefined;
  /** What the picture should show, until the client supplies it. */
  label?: string | undefined;
  children?: ReactNode;
  className?: string;
};

/** A block of one of the client's strong colours. With a label, it holds a picture's place. */
export function Tile({ index, look, label, children, className }: TileProps) {
  return (
    <div data-tone={tileTones[index % tileTones.length]} className={cn("grid min-w-0", className)}>
      <div className="flex min-w-0 flex-col">
        {label ? (
          <div className="relative min-h-60 grow overflow-hidden">
            {look?.motif ? (
              <Motif
                name={look.motif}
                variant={index}
                letter={look.letter}
                className="absolute inset-0"
              />
            ) : null}
            <p className="absolute bottom-0 left-0 bg-background px-4 py-2 text-sm">{label}</p>
          </div>
        ) : null}
        {children}
      </div>
    </div>
  );
}
