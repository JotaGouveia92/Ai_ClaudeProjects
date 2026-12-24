import { cn } from "../cn";
import { Action, Band, columns, Intro, Picture, still, type Section } from "./parts";

/** In each item, `text` is what the client's customer said and `title` is who said it. */
const Cards: Section = ({ items, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <ul className={cn("grid gap-4", columns(look, 2))}>
      {items?.map((item) => (
        <li key={item.title} className="min-w-0 rounded-lg card bg-surface p-6">
          <figure className="grid h-full content-between gap-4">
            <blockquote className="text-lg leading-normal break-words">{item.text}</blockquote>
            <figcaption className="text-sm text-muted-foreground">{item.title}</figcaption>
          </figure>
        </li>
      ))}
    </ul>
    <Action button={button} look={look} />
  </Band>
);

const Single: Section = ({ items, button, look, ...intro }) => (
  <Band look={look} tone="surface">
    <Intro look={still(look)} {...intro} />
    {items?.map((item) => (
      <figure key={item.title} className="grid gap-4 border-t pt-group">
        <blockquote className="max-w-prose statement heading leading-tight break-words">
          {item.text}
        </blockquote>
        <figcaption className="text-sm text-muted-foreground">{item.title}</figcaption>
      </figure>
    ))}
    <Action button={button} />
  </Band>
);

/** Each person's portrait stands beside their words. */
const Portraits: Section = ({ items, images, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <ul className={cn("grid gap-group", columns(look, 2))}>
      {items?.map((item, index) => (
        <li key={item.title} className="min-w-0 border-t pt-6">
          <figure className="grid gap-4 @prose:grid-cols-3">
            <Picture label={images?.[index]} className="aspect-square @prose:aspect-3/4" />
            <div className="grid min-w-0 content-between gap-4 @prose:col-span-2">
              <blockquote className="text-lg leading-normal break-words">{item.text}</blockquote>
              <figcaption className="text-sm text-muted-foreground">{item.title}</figcaption>
            </div>
          </figure>
        </li>
      ))}
    </ul>
    <Action button={button} look={look} />
  </Band>
);

export const proof = { cards: Cards, single: Single, portraits: Portraits };
