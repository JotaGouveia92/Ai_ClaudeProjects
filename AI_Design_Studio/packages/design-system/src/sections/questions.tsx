import { cn } from "../cn";
import { Accordion } from "../components/accordion";
import { Action, Band, columns, Intro, ItemTitle, still, type Section } from "./parts";

const Folded: Section = ({ items, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={still(look)} {...intro} />
    <Accordion items={items ?? []} className="max-w-prose" />
    <Action button={button} />
  </Band>
);

const Open: Section = ({ items, button, look, ...intro }) => (
  <Band look={look} tone="surface">
    <Intro look={look} {...intro} />
    <ul className={cn("grid gap-group", columns(look, 2))}>
      {items?.map((item) => (
        <li key={item.title} className="grid min-w-0 content-start gap-2">
          <ItemTitle>{item.title}</ItemTitle>
          <p>{item.text}</p>
        </li>
      ))}
    </ul>
    <Action button={button} look={look} />
  </Band>
);

export const questions = { folded: Folded, open: Open };
