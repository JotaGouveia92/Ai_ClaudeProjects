import { cn } from "../cn";
import { Motif } from "./motif";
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
  Tile,
} from "./parts";

type WordsProps = SectionContent & { part?: string; size?: "large" | "huge" };

function Words({ headline, body, button, look, part, size = "large" }: WordsProps) {
  const centred = look?.align === "centre";
  return (
    <div className={cn("grid min-w-0 gap-group", centred && "justify-items-center text-center")}>
      <Headline look={look} size={size} className={cn(look?.heading !== "huge" && "measure", part)}>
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
      <Words {...words} look={still(look)} part="part-half" />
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
      <Headline look={look} size="large" className="part-most @tablet:col-span-2">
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
      <Words {...words} look={still(look)} part="part-half" />
      <div className={cn("grid min-w-0 grid-cols-2 gap-4", pictureSide(look, "end"))}>
        <Picture label={images?.[0]} className="aspect-square" />
        <Picture label={images?.[2]} className="row-span-2" />
        <Picture label={images?.[1]} className="aspect-square" />
      </div>
    </div>
  </Band>
);

/** The headline has the full width. The drawing stands below it and runs off the edge. */
const Poster: Section = ({ headline, body, button, look }) => (
  <Band look={look} tone="primary" bleed>
    <div className="grid gap-group overflow-hidden px-4 pt-group @tablet:grid-cols-2 @tablet:px-8 @tablet:pt-12">
      <Headline look={look} size="huge" className="@tablet:col-span-2">
        {headline}
      </Headline>
      <div className="grid min-w-0 content-end gap-group pb-group @tablet:pb-12">
        <Lead>{body}</Lead>
        <Action button={button} />
      </div>
      {look?.motif ? (
        <div className="-mr-4 h-80 min-w-0 @tablet:-mr-8 @tablet:h-120">
          <Motif name={look.motif} letter={look.letter} />
        </div>
      ) : null}
    </div>
  </Band>
);

/** Words on one side and, edge to edge on the other, a picture's place or the drawing. */
const Halves: Section = ({ headline, body, button, images, look }) => (
  <Band look={look} bleed>
    <div className="grid @tablet:grid-cols-2">
      <div className="grid min-w-0 content-between gap-group px-4 py-group @tablet:min-h-160 @tablet:px-8 @tablet:py-12">
        <Headline look={look} size="large" className="part-half">
          {headline}
        </Headline>
        <div className="grid gap-group">
          <Lead>{body}</Lead>
          <Action button={button} />
        </div>
      </div>
      <Tile
        index={1}
        look={look}
        label={images?.[0]}
        className={cn("min-h-80", pictureSide(look, "end"))}
      >
        {!images?.[0] && look?.motif ? (
          <div className="relative min-h-80 grow">
            <Motif name={look.motif} letter={look.letter} className="absolute inset-0" />
          </div>
        ) : null}
      </Tile>
    </div>
  </Band>
);

const Stage: Section = ({ images: _, look, ...words }) => (
  <Band look={look} tone="primary" bleed>
    <div className="px-4 py-group @tablet:px-8 @tablet:py-12">
      <Words {...words} look={look} size="huge" />
    </div>
    {look?.motif ? (
      <div className="h-60 overflow-hidden @tablet:h-120">
        <Motif name={look.motif} letter={look.letter} />
      </div>
    ) : null}
  </Band>
);

const shelfColumns = ["", "", "grid-cols-2", "grid-cols-3", "grid-cols-2 @tablet:grid-cols-4"];

/** A headline above two to four pictures that run from edge to edge. */
const Shelf: Section = ({ images = [], look, ...words }) => {
  const shown = images.slice(0, 4);
  const pictures = (
    <ul className={cn("grid", shelfColumns[shown.length])}>
      {shown.map((label, index) => (
        <li key={label} className="grid min-w-0 @tablet:min-h-96">
          <Tile index={index} look={look} label={label} />
        </li>
      ))}
    </ul>
  );
  return (
    <Band look={look} tone="accent" bleed after={shown.length > 0 ? pictures : null}>
      <div className="px-4 py-group @tablet:px-8 @tablet:py-12">
        <Words {...words} look={look} size="huge" />
      </div>
    </Band>
  );
};

export const hero = {
  centred: Centred,
  split: Split,
  bold: Bold,
  aside: Aside,
  wide: Wide,
  mosaic: Mosaic,
  poster: Poster,
  halves: Halves,
  stage: Stage,
  shelf: Shelf,
};
