import { Action, Band, Headline, Lead, Picture, type Section } from "./parts";

const Centred: Section = ({ headline, body, button }) => (
  <Band>
    <div className="grid justify-items-center gap-group text-center">
      <Headline className="max-w-prose @prose:text-2xl">{headline}</Headline>
      <Lead>{body}</Lead>
      <Action button={button} className="justify-self-center" />
    </div>
  </Band>
);

const Split: Section = ({ headline, body, button, images }) => (
  <Band>
    <div className="grid items-center gap-group @tablet:grid-cols-2">
      <div className="grid min-w-0 gap-group">
        <Headline className="@prose:text-2xl">{headline}</Headline>
        <Lead>{body}</Lead>
        <Action button={button} />
      </div>
      <Picture label={images?.[0]} className="aspect-4/3" />
    </div>
  </Band>
);

const Bold: Section = ({ headline, body, button }) => (
  <Band className="bg-primary text-primary-foreground">
    <Headline className="max-w-prose @prose:text-2xl">{headline}</Headline>
    <Lead className="text-primary-foreground">{body}</Lead>
    <Action button={button} onPrimary />
  </Band>
);

export const hero = { centred: Centred, split: Split, bold: Bold };
