import { cn } from "../cn";
import {
  Action,
  Band,
  Headline,
  Lead,
  Picture,
  pictureSide,
  still,
  type Section,
  type SectionContent,
} from "./parts";

function Words({ headline, body, button, look }: SectionContent) {
  const centred = look?.align === "centre";
  return (
    <div className={cn("grid min-w-0 gap-group", centred && "justify-items-center text-center")}>
      <Headline look={look} size="large" className={cn(look?.heading !== "huge" && "max-w-prose")}>
        {headline}
      </Headline>
      <Lead>{body}</Lead>
      <Action button={button} look={look} />
    </div>
  );
}

const Centred: Section = ({ look, ...words }) => (
  <Band look={look}>
    <Words {...words} look={{ ...look, align: "centre" }} />
  </Band>
);

const Split: Section = ({ images, look, ...words }) => (
  <Band look={look}>
    <div className="grid items-center gap-group @tablet:grid-cols-2">
      <Words {...words} look={still(look)} />
      <Picture label={images?.[0]} className={cn("aspect-4/3", pictureSide(look, "end"))} />
    </div>
  </Band>
);

const Bold: Section = ({ look, ...words }) => (
  <Band look={look} tone="primary">
    <Words {...words} look={look} />
  </Band>
);

/** The headline takes most of the width, and its text waits at the side. */
const Aside: Section = ({ headline, body, button, look }) => (
  <Band look={look}>
    <div className="grid items-end gap-group @tablet:grid-cols-3">
      <Headline look={look} size="large" className="@tablet:col-span-2">
        {headline}
      </Headline>
      <div className="grid min-w-0 gap-group">
        <Lead>{body}</Lead>
        <Action button={button} />
      </div>
    </div>
  </Band>
);

const Wide: Section = ({ images, look, ...words }) => (
  <Band look={look}>
    <Words {...words} look={look} />
    <Picture label={images?.[0]} className="aspect-4/3 @tablet:aspect-5/2" />
  </Band>
);

/** Two pictures stand beside a taller third one. */
const Mosaic: Section = ({ images, look, ...words }) => (
  <Band look={look}>
    <div className="grid items-center gap-group @tablet:grid-cols-2">
      <Words {...words} look={still(look)} />
      <div className={cn("grid min-w-0 grid-cols-2 gap-4", pictureSide(look, "end"))}>
        <Picture label={images?.[0]} className="aspect-square" />
        <Picture label={images?.[2]} className="row-span-2" />
        <Picture label={images?.[1]} className="aspect-square" />
      </div>
    </div>
  </Band>
);

export const hero = {
  centred: Centred,
  split: Split,
  bold: Bold,
  aside: Aside,
  wide: Wide,
  mosaic: Mosaic,
};
