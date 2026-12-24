import { Action, Band, Headline, Intro, Lead, type Section } from "./parts";

const Bold: Section = ({ headline, body, button }) => (
  <Band className="bg-primary text-primary-foreground">
    <div className="grid justify-items-center gap-group text-center">
      <Headline>{headline}</Headline>
      <Lead className="text-primary-foreground">{body}</Lead>
      <Action button={button} onPrimary className="justify-self-center" />
    </div>
  </Band>
);

/** In each item, `title` names a way to reach the client, such as an address or opening hours. */
const Details: Section = ({ items, button, ...intro }) => (
  <Band className="bg-surface">
    <div className="grid gap-group @tablet:grid-cols-2">
      <div className="grid min-w-0 content-start gap-group">
        <Intro {...intro} />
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
