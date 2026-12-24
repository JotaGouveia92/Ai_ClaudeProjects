import { cn } from "../cn";
import { headlineLength } from "./headline";
import {
  Action,
  Band,
  columns,
  Headline,
  Intro,
  ItemTitle,
  Lead,
  Picture,
  type Section,
  Tile,
} from "./parts";

const Cards: Section = ({ items, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <ul className={cn("grid gap-4", columns(look, 3))}>
      {items?.map((item) => (
        <li
          key={item.title}
          className="grid min-w-0 content-start gap-2 rounded-lg card bg-surface p-6"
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
            "grid min-h-40 min-w-0 content-between gap-group rounded-lg card bg-surface p-6",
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

/** Very large rows. Without a tone of its own, every second row stands on the accent. */
const Index: Section = ({ headline, body, items, button, look }) => (
  <Band
    look={look}
    tone="inverse"
    bleed
    after={
      <ul>
        {items?.map((item, index) => (
          <li key={item.title} data-tone={look?.tone ?? (index % 2 ? "accent" : "inverse")}>
            <div className="grid items-end gap-x-group gap-y-2 border-t px-4 py-6 @tablet:grid-cols-3 @tablet:px-8">
              <h3
                className={cn(
                  "part-most headline headline-large heading break-words @tablet:col-span-2",
                  headlineLength(item.title),
                )}
              >
                {item.title}
              </h3>
              <p className="min-w-0 pb-2">{item.text}</p>
            </div>
          </li>
        ))}
      </ul>
    }
  >
    <div className="grid gap-3 px-4 py-group @tablet:px-8">
      <Headline look={look} size="small">
        {headline}
      </Headline>
      <Lead>{body}</Lead>
      <Action button={button} />
    </div>
  </Band>
);

const spans = ["", "", "@tablet:col-span-2", "@tablet:col-span-3", "@tablet:col-span-4"];

/** The last block of an unfinished row takes the room that is left. */
function lastBlock(count: number, perRow: number) {
  const over = count % perRow;
  return cn(count % 2 && "@prose:col-span-2 @tablet:col-span-1", over && spans[perRow - over + 1]);
}

const Blocks: Section = ({ items = [], button, look, ...intro }) => (
  <Band
    look={look}
    bleed
    after={
      <ul className={cn("grid", columns(look, 3))}>
        {items.map((item, index) => (
          <li
            key={item.title}
            className={cn(
              "grid min-w-0",
              index === items.length - 1 && lastBlock(items.length, look?.columns ?? 3),
            )}
          >
            <Tile index={index} look={look}>
              <div className="grid grow min-h-60 min-w-0 content-between gap-group p-6 @tablet:min-h-80 @tablet:p-8">
                <ItemTitle>{item.title}</ItemTitle>
                <p>{item.text}</p>
              </div>
            </Tile>
          </li>
        ))}
      </ul>
    }
  >
    <div className="grid gap-group px-4 py-group @tablet:px-8 @tablet:py-12">
      <Intro look={look} {...intro} />
      <Action button={button} look={look} />
    </div>
  </Band>
);

/** The first piece leads, two stand beside it, and the rest share the rows below. */
function pieceWidth(index: number, count: number) {
  if (count === 1) return "@tablet:col-span-6";
  if (count === 2) return "@tablet:col-span-3";
  if (index === 0) return "@tablet:col-span-4 @tablet:row-span-2";
  const over = (count - 3) % 3;
  if (index >= count - over) return over === 1 ? "@tablet:col-span-6" : "@tablet:col-span-3";
  return "@tablet:col-span-2";
}

const Showcase: Section = ({ items = [], images, button, look, ...intro }) => (
  <Band
    look={look}
    bleed
    after={
      <ul className="grid @tablet:grid-cols-6">
        {items.map((item, index) => (
          <li key={item.title} className={cn("grid min-w-0", pieceWidth(index, items.length))}>
            <Tile index={index} look={look} label={images?.[index]}>
              <div className="grid min-w-0 gap-1 p-6">
                <ItemTitle>{item.title}</ItemTitle>
                <p>{item.text}</p>
              </div>
            </Tile>
          </li>
        ))}
      </ul>
    }
  >
    <div className="grid gap-group px-4 py-group @tablet:px-8 @tablet:py-12">
      <Intro look={look} {...intro} />
      <Action button={button} look={look} />
    </div>
  </Band>
);

export const offer = {
  cards: Cards,
  rows: Rows,
  pictures: Pictures,
  mosaic: Mosaic,
  index: Index,
  blocks: Blocks,
  showcase: Showcase,
};
