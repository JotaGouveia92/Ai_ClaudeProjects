import { cn } from "../cn";
import { Action, Band, columns, Intro, Picture, type Section } from "./parts";

const Grid: Section = ({ images, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <ul className={cn("grid grid-cols-2 gap-4", columns(look, 4))}>
      {images?.map((label) => (
        <li key={label} className="min-w-0">
          <Picture label={label} className="aspect-square h-full w-full" />
        </li>
      ))}
    </ul>
    <Action button={button} look={look} />
  </Band>
);

/** The first picture leads and the others stand beside it. */
const Feature: Section = ({ images = [], button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <div className="grid gap-4 @prose:grid-cols-3">
      <Picture label={images[0]} className="min-h-60 @prose:col-span-2" />
      <ul className="grid min-w-0 gap-4">
        {images.slice(1).map((label) => (
          <li key={label} className="min-w-0">
            <Picture label={label} className="h-full min-h-40" />
          </li>
        ))}
      </ul>
    </div>
    <Action button={button} look={look} />
  </Band>
);

/** One row that moves sideways. It can be reached and moved with the keyboard. */
const Strip: Section = ({ headline, images, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} headline={headline} {...intro} />
    <div
      role="region"
      aria-label={headline}
      tabIndex={0}
      className="overflow-x-auto focus-visible:outline-2 focus-visible:outline-offset-4"
    >
      <ul className="flex snap-x gap-4 pb-4">
        {images?.map((label, index) => (
          <li key={label} className="shrink-0 snap-start">
            <Picture
              label={label}
              className={cn("h-80", index % 3 === 1 ? "aspect-4/3" : "aspect-3/4")}
            />
          </li>
        ))}
      </ul>
    </div>
    <Action button={button} look={look} />
  </Band>
);

export const gallery = { grid: Grid, feature: Feature, strip: Strip };
