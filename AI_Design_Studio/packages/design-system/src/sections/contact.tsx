import { cn } from "../cn";
import { Action, Band, Headline, Intro, Lead, still, type Section } from "./parts";

const Bold: Section = ({ headline, body, button, look }) => (
  <Band look={look} tone="primary">
    <div
      className={cn(
        "grid gap-group",
        look?.align !== "start" && "justify-items-center text-center",
      )}
    >
      <Headline look={look}>{headline}</Headline>
      <Lead>{body}</Lead>
      <Action button={button} look={{ align: look?.align ?? "centre" }} />
    </div>
  </Band>
);

/** In each item, `title` names a way to reach the client, such as an address or opening hours. */
const Details: Section = ({ items, button, look, ...intro }) => (
  <Band look={look} tone="surface">
    <div className="grid gap-group @tablet:grid-cols-2">
      <div className="grid min-w-0 content-start gap-group">
        <Intro part="part-half" look={still(look)} {...intro} />
        <Action button={button} />
      </div>
      <dl className="grid min-w-0 content-start">
        {items?.map((item) => (
          <div key={item.title} className="grid gap-1 border-t py-4">
            <dt className="text-sm text-muted-foreground">{item.title}</dt>
            <dd className="break-words">{item.text}</dd>
          </div>
        ))}
      </dl>
    </div>
  </Band>
);

export const contact = { bold: Bold, details: Details };
