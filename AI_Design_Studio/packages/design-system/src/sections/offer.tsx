import { Action, Band, Intro, ItemTitle, Picture, type Section } from "./parts";

const Cards: Section = ({ items, button, ...intro }) => (
  <Band>
    <Intro {...intro} />
    <ul className="grid gap-4 @prose:grid-cols-2 @tablet:grid-cols-3">
      {items?.map((item) => (
        <li
          key={item.title}
          className="grid min-w-0 content-start gap-2 rounded-lg border bg-surface p-6"
        >
          <ItemTitle>{item.title}</ItemTitle>
          <p>{item.text}</p>
        </li>
      ))}
    </ul>
    <Action button={button} />
  </Band>
);

const Rows: Section = ({ items, button, ...intro }) => (
  <Band>
    <Intro {...intro} />
    <ul className="grid">
      {items?.map((item) => (
        <li
          key={item.title}
          className="grid gap-2 border-t py-6 @prose:grid-cols-3 @prose:gap-group"
        >
          <ItemTitle>{item.title}</ItemTitle>
          <p className="@prose:col-span-2">{item.text}</p>
        </li>
      ))}
    </ul>
    <Action button={button} />
  </Band>
);

const Pictures: Section = ({ items, images, button, ...intro }) => (
  <Band>
    <Intro {...intro} />
    <ul className="grid gap-group @prose:grid-cols-2 @tablet:grid-cols-3">
      {items?.map((item, index) => (
        <li key={item.title} className="grid min-w-0 content-start gap-3">
          <Picture label={images?.[index]} className="aspect-4/3" />
          <ItemTitle>{item.title}</ItemTitle>
          <p>{item.text}</p>
        </li>
      ))}
    </ul>
    <Action button={button} />
  </Band>
);

export const offer = { cards: Cards, rows: Rows, pictures: Pictures };
