import { Action, Band, Headline, Intro, Lead, Picture, type Section } from "./parts";

const Portrait: Section = ({ images, button, ...intro }) => (
  <Band>
    <div className="grid items-center gap-group @tablet:grid-cols-2">
      <Picture label={images?.[0]} className="aspect-4/3" />
      <div className="grid min-w-0 gap-group">
        <Intro {...intro} />
        <Action button={button} />
      </div>
    </div>
  </Band>
);

const Statement: Section = ({ headline, body, button }) => (
  <Band className="bg-muted">
    <div className="grid gap-group @tablet:grid-cols-3">
      <Headline className="text-lg">{headline}</Headline>
      <div className="grid min-w-0 gap-group @tablet:col-span-2">
        <Lead className="font-heading text-xl leading-snug text-foreground">{body}</Lead>
        <Action button={button} />
      </div>
    </div>
  </Band>
);

export const about = { portrait: Portrait, statement: Statement };
