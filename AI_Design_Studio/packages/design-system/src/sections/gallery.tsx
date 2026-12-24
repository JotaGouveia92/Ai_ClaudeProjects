import { Band, Intro, Picture, type Section } from "./parts";

const Grid: Section = ({ images, ...intro }) => (
  <Band>
    <Intro {...intro} />
    <ul className="grid grid-cols-2 gap-4 @tablet:grid-cols-4">
      {images?.map((label) => (
        <li key={label} className="min-w-0">
          <Picture label={label} className="aspect-square h-full w-full" />
        </li>
      ))}
    </ul>
  </Band>
);

/** The first picture leads and the others stand beside it. */
const Feature: Section = ({ images = [], ...intro }) => (
  <Band>
    <Intro {...intro} />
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
  </Band>
);

export const gallery = { grid: Grid, feature: Feature };
