import { cn } from "../cn";
import { Action, Band, columns, Intro, ItemTitle, Picture, type Section } from "./parts";

const Cards: Section = ({ items, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <ul className={cn("grid gap-4", columns(look, 3))}>
      {items?.map((item) => (
        <li
          key={item.title}
          className="grid min-w-0 content-start gap-2 rounded-lg border bg-surface p-6"
        >
          <ItemTitle>{item.title}</ItemTitle>
          <p>{item.text}</p>
        </li>
      ))}
    </ul>
    <Action button={button} look={look} />
  </Band>
);

const Rows: Section = ({ items, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <ul className="grid">
      {items?.map((item) => (
        <li
          key={item.title}
          className="grid gap-2 border-t py-6 @prose:grid-cols-3 @prose:gap-group"
        >
          <ItemTitle>{item.title}</ItemTitle>
          <p className="@prose:col-span-2">{item.text}</p>
        </li>
      ))}
    </ul>
    <Action button={button} look={look} />
  </Band>
);

const Pictures: Section = ({ items, images, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <ul className={cn("grid gap-group", columns(look, 3))}>
      {items?.map((item, index) => (
        <li key={item.title} className="grid min-w-0 content-start gap-3">
          <Picture label={images?.[index]} className="aspect-4/3" />
          <ItemTitle>{item.title}</ItemTitle>
          <p>{item.text}</p>
        </li>
      ))}
    </ul>
    <Action button={button} look={look} />
  </Band>
);

/** Wide and narrow tiles take turns, and a tile left alone in its row fills it. */
function tileWidth(index: number, count: number) {
  if (index % 2 === 0 && index === count - 1) return "@prose:col-span-3";
  return index % 4 === 0 || index % 4 === 3 ? "@prose:col-span-2" : "";
}

const Mosaic: Section = ({ items, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <ul className="grid gap-4 @prose:grid-cols-3">
      {items?.map((item, index) => (
        <li
          key={item.title}
          className={cn(
            "grid min-h-40 min-w-0 content-between gap-group rounded-lg border bg-surface p-6",
            tileWidth(index, items.length),
          )}
        >
          <ItemTitle className={index === 0 ? "text-xl" : undefined}>{item.title}</ItemTitle>
          <p className="max-w-prose">{item.text}</p>
        </li>
      ))}
    </ul>
    <Action button={button} look={look} />
  </Band>
);

export const offer = { cards: Cards, rows: Rows, pictures: Pictures, mosaic: Mosaic };
