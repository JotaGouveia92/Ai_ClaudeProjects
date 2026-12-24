import { cn } from "../cn";
import {
  Action,
  Band,
  columns,
  Headline,
  Intro,
  ItemTitle,
  Lead,
  Picture,
  pictureSide,
  still,
  type Section,
} from "./parts";

const Portrait: Section = ({ images, button, look, ...intro }) => (
  <Band look={look}>
    <div className="grid items-center gap-group @tablet:grid-cols-2">
      <Picture label={images?.[0]} className={cn("aspect-4/3", pictureSide(look, "start"))} />
      <div className="grid min-w-0 gap-group">
        <Intro part="part-half" look={still(look)} {...intro} />
        <Action button={button} />
      </div>
    </div>
  </Band>
);

const Statement: Section = ({ headline, body, button, look }) => (
  <Band look={look} tone="muted">
    <div className="grid gap-group @tablet:grid-cols-3">
      <Headline look={look} size="small" className="part-third">
        {headline}
      </Headline>
      <div className="grid min-w-0 gap-group @tablet:col-span-2">
        <Lead className="statement heading leading-tight text-foreground">{body}</Lead>
        <Action button={button} />
      </div>
    </div>
  </Band>
);

/** In each item, `title` is the person's name and `text` what they do. */
const People: Section = ({ items, images, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <ul className={cn("grid gap-group", columns(look, 4))}>
      {items?.map((item, index) => (
        <li key={item.title} className="grid min-w-0 content-start gap-3">
          <Picture label={images?.[index]} className="aspect-square" />
          <div className="grid gap-1">
            <ItemTitle>{item.title}</ItemTitle>
            <p className="text-muted-foreground">{item.text}</p>
          </div>
        </li>
      ))}
    </ul>
    <Action button={button} look={look} />
  </Band>
);

export const about = { portrait: Portrait, statement: Statement, people: People };
