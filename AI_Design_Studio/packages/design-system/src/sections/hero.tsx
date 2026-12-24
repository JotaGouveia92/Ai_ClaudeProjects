import { cn } from "../cn";
import { headlineLength } from "./headline";
import { Motif } from "./motif";
import {
  Action,
  Band,
  Cross,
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

/** A line runs around the words, and the headline interrupts it. The picture closes the corner. */
const Frame: Section = ({ headline, body, button, images, look }) => (
  <Band look={look}>
    <div className="relative">
      <div
        aria-hidden="true"
        className="absolute inset-x-0 frame-top bottom-0 border-2 border-foreground"
      />
      <div className="relative grid min-w-0 gap-group px-6 @tablet:px-12">
        <Headline look={look} size="huge" covers className="part-inset">
          {headline}
        </Headline>
        <div className="-mr-6 grid items-end gap-group @tablet:-mr-12 @tablet:grid-cols-2">
          <div className="grid min-w-0 gap-group pr-6 @tablet:pb-12">
            <Lead>{body}</Lead>
            <Action button={button} />
          </div>
          <Picture
            label={images?.[0]}
            className="-ml-6 aspect-4/3 rounded-none border-2 border-foreground @tablet:ml-0"
          />
        </div>
      </div>
    </div>
  </Band>
);

const stairs = ["h-32 @tablet:h-48", "h-48 @tablet:h-80", "h-64 @tablet:h-112"];

/** Three pictures climb from one edge of the page to the other. */
const Stairs: Section = ({ headline, body, button, images = [], look }) => (
  <Band look={look} bleed>
    <div className="grid gap-group px-4 pt-group @tablet:grid-cols-3 @tablet:px-8 @tablet:pt-12">
      <Headline look={look} size="huge" className="part-most @tablet:col-span-2">
        {headline}
      </Headline>
      <div className="grid min-w-0 content-start gap-group">
        <Lead>{body}</Lead>
        <Action button={button} />
      </div>
    </div>
    <div className="grid grid-cols-3 items-end pt-group">
      {images.slice(0, 3).map((label, index) => (
        <Picture key={label} label={label} className={cn("rounded-none", stairs[index])} />
      ))}
    </div>
  </Band>
);

/** The words stand between two tall pictures at different heights. */
const Between: Section = ({ headline, body, button, images, look }) => (
  <Band look={look}>
    <div className="grid grid-cols-2 gap-group @tablet:grid-cols-3">
      <div className="col-span-2 grid min-w-0 content-center gap-group @tablet:order-2 @tablet:col-span-1">
        <Headline look={look} size="large" className="part-third">
          {headline}
        </Headline>
        <Lead>{body}</Lead>
        <Action button={button} />
      </div>
      <Picture
        label={images?.[0]}
        className="mb-12 aspect-2/3 @tablet:order-1 @tablet:mb-section"
      />
      <Picture
        label={images?.[1]}
        className="mt-12 aspect-2/3 @tablet:order-3 @tablet:mt-section"
      />
    </div>
  </Band>
);

/** Two small pictures stand in the line of the headline. What they show is written below it. */
const Woven: Section = ({ headline, body, button, images = [], look }) => {
  const [first, last] = [0, 1].map((index) =>
    images[index] ? (
      <span
        aria-hidden="true"
        className="relative mx-2 inline-block shape-word overflow-hidden rounded-md border bg-muted align-baseline"
      >
        <Cross />
      </span>
    ) : null,
  );
  return (
    <Band look={look}>
      <h2
        className={cn(
          "headline heading break-words",
          look?.heading ? `headline-${look.heading}` : "headline-huge",
          headlineLength(headline),
        )}
      >
        {first}
        {headline}
        {last}
      </h2>
      <div className="grid items-end gap-group border-t pt-6 @tablet:grid-cols-3">
        <div className="min-w-0 @tablet:col-span-2">
          <Lead>{body}</Lead>
          {images.length ? (
            <p className="mt-4 text-sm text-muted-foreground">{images.slice(0, 2).join(" / ")}</p>
          ) : null}
        </div>
        <Action button={button} className="@tablet:justify-self-end" />
      </div>
    </Band>
  );
};

/** One picture cut at an angle runs off the page beside the words. */
const Slant: Section = ({ images, look, ...words }) => (
  <Band look={look} bleed>
    <div className="grid items-center gap-group pb-group @tablet:grid-cols-2 @tablet:pb-0">
      <Picture
        label={images?.[0]}
        className="aspect-4/3 h-full w-full shape-slant rounded-none border-0 bg-border text-foreground [&>span]:bg-background @tablet:aspect-auto @tablet:min-h-160"
      />
      <div className="min-w-0 px-4 @tablet:py-section @tablet:pr-8 @tablet:pl-0">
        <Words {...words} look={still(look)} part="part-half" />
      </div>
    </div>
  </Band>
);

/** A line parts the page: the promise on one side, two overlapping pictures on the other. */
const Divide: Section = ({ headline, body, button, images, look }) => (
  <Band look={look} bleed>
    <div className="grid @tablet:grid-cols-5">
      <div className="grid min-w-0 content-center gap-group px-4 py-group @tablet:col-span-2 @tablet:min-h-160 @tablet:px-8">
        <Headline look={look} size="large" className="part-third">
          {headline}
        </Headline>
        <Action button={button} />
      </div>
      <div className="grid min-w-0 content-center gap-group border-t border-foreground px-4 py-group @tablet:col-span-3 @tablet:border-t-0 @tablet:border-l @tablet:px-8">
        <div className="grid grid-cols-12 grid-rows-6">
          <Picture
            label={images?.[0]}
            className="col-span-8 col-start-1 row-span-5 row-start-1 aspect-square rounded-none"
          />
          <div className="z-10 col-span-7 col-start-6 row-span-5 row-start-2 grid self-end ground pt-2 pl-2">
            <Picture label={images?.[1]} className="aspect-4/3 rounded-none" />
          </div>
        </div>
        <Lead>{body}</Lead>
      </div>
    </div>
  </Band>
);

/** A half circle rises from the bottom edge of the opening. */
const Arch: Section = ({ headline, body, button, images, look }) => (
  <Band look={look} bleed>
    <div className="room-page mx-auto grid max-w-page gap-group px-4 pt-group @tablet:px-8 @tablet:pt-section">
      <div className="grid gap-group @tablet:grid-cols-3">
        <Headline look={look} size="huge" className="part-most @tablet:col-span-2">
          {headline}
        </Headline>
        <div className="grid min-w-0 content-start gap-group">
          <Lead>{body}</Lead>
          <Action button={button} />
        </div>
      </div>
      <Picture label={images?.[0]} className="aspect-2/1 rounded-none rounded-t-full border-b-0" />
    </div>
  </Band>
);

/** One tall picture carries the business's letter as a seal. */
const Seal: Section = ({ images, look, ...words }) => (
  <Band look={look}>
    <div className="grid gap-group @tablet:grid-cols-2">
      <div className="grid min-w-0 content-end border-b border-foreground pb-group">
        <Words {...words} look={still(look)} part="part-half" />
      </div>
      <div className={cn("relative grid min-w-0", pictureSide(look, "start"))}>
        <Picture label={images?.[0]} className="aspect-square rounded-none @tablet:aspect-4/5" />
        {look?.letter ? (
          <span
            aria-hidden="true"
            className="absolute top-6 right-6 grid size-20 place-items-center rounded-full bg-primary heading text-2xl leading-none text-primary-foreground"
          >
            {look.letter}
          </span>
        ) : null}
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
  frame: Frame,
  stairs: Stairs,
  between: Between,
  woven: Woven,
  slant: Slant,
  divide: Divide,
  arch: Arch,
  seal: Seal,
  poster: Poster,
  halves: Halves,
  stage: Stage,
  shelf: Shelf,
};
