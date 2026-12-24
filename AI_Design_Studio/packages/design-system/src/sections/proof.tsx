import { Action, Band, Intro, type Section } from "./parts";

/** In each item, `text` is what the client's customer said and `title` is who said it. */
const Cards: Section = ({ items, button, ...intro }) => (
  <Band>
    <Intro {...intro} />
    <ul className="grid gap-4 @prose:grid-cols-2">
      {items?.map((item) => (
        <li key={item.title} className="min-w-0 rounded-lg border bg-surface p-6">
          <figure className="grid h-full content-between gap-4">
            <blockquote className="text-lg leading-normal break-words">{item.text}</blockquote>
            <figcaption className="text-sm text-muted-foreground">{item.title}</figcaption>
          </figure>
        </li>
      ))}
    </ul>
    <Action button={button} />
  </Band>
);

const Single: Section = ({ items, button, ...intro }) => (
  <Band className="bg-surface">
    <Intro {...intro} />
    {items?.map((item) => (
      <figure key={item.title} className="grid gap-4 border-t pt-group">
        <blockquote className="max-w-prose font-heading text-xl leading-snug break-words">
          {item.text}
        </blockquote>
        <figcaption className="text-sm text-muted-foreground">{item.title}</figcaption>
      </figure>
    ))}
    <Action button={button} />
  </Band>
);

export const proof = { cards: Cards, single: Single };
