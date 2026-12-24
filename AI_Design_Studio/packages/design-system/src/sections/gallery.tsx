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

export const gallery = { grid: Grid, feature: Feature };
