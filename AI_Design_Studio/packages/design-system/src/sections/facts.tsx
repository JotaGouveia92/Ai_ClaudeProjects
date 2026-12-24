import { cn } from "../cn";
import { Action, Band, columns, Intro, still, type Section, type SectionItem } from "./parts";

/** In each item, `title` is the figure as the client gives it and `text` says what it counts. */
function Fact({ item }: { item: SectionItem }) {
  return (
    <div className="grid min-w-0 content-start gap-2 border-t pt-4">
      <dt className="order-last">{item.text}</dt>
      <dd className="figure heading break-words">{item.title}</dd>
    </div>
  );
}

const Row: Section = ({ items, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <dl className={cn("grid gap-group", columns(look, 3))}>
      {items?.map((item) => (
        <Fact key={item.title} item={item} />
      ))}
    </dl>
    <Action button={button} look={look} />
  </Band>
);

const Beside: Section = ({ items, button, look, ...intro }) => (
  <Band look={look} tone="muted">
    <div className="grid gap-group @tablet:grid-cols-2">
      <div className="grid min-w-0 content-between gap-group">
        <Intro part="part-half" look={still(look)} {...intro} />
        <Action button={button} />
      </div>
      <dl className="grid min-w-0 content-start gap-group">
        {items?.map((item) => (
          <Fact key={item.title} item={item} />
        ))}
      </dl>
    </div>
  </Band>
);

export const facts = { row: Row, beside: Beside };
