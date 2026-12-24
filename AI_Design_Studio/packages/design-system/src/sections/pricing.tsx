import { cn } from "../cn";
import { Action, Band, columns, Intro, ItemTitle, still, type Section } from "./parts";

/** In each item, `detail` is the price as the client writes it. */
const Cards: Section = ({ items, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <ul className={cn("grid gap-4", columns(look, 3))}>
      {items?.map((item) => (
        <li
          key={item.title}
          className="grid min-w-0 content-start gap-3 rounded-lg border bg-surface p-6"
        >
          <ItemTitle>{item.title}</ItemTitle>
          {item.detail ? (
            <p className="font-heading text-xl leading-tight font-semibold">{item.detail}</p>
          ) : null}
          <p className="text-muted-foreground">{item.text}</p>
        </li>
      ))}
    </ul>
    <Action button={button} look={look} />
  </Band>
);

const List: Section = ({ items, button, look, ...intro }) => (
  <Band look={look}>
    <div className="grid gap-group @tablet:grid-cols-3">
      <div className="grid min-w-0 content-start gap-group">
        <Intro look={still(look)} {...intro} />
        <Action button={button} />
      </div>
      <ul className="grid min-w-0 content-start @tablet:col-span-2">
        {items?.map((item) => (
          <li
            key={item.title}
            className="flex flex-wrap items-baseline gap-x-6 gap-y-1 border-t py-4"
          >
            <div className="grid min-w-0 flex-1 gap-1">
              <ItemTitle>{item.title}</ItemTitle>
              <p className="text-muted-foreground">{item.text}</p>
            </div>
            {item.detail ? <p className="text-lg font-semibold">{item.detail}</p> : null}
          </li>
        ))}
      </ul>
    </div>
  </Band>
);

export const pricing = { cards: Cards, list: List };
