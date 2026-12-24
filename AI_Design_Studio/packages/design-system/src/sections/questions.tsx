import { Action, Band, Intro, ItemTitle, type Section } from "./parts";

const Folded: Section = ({ items, button, ...intro }) => (
  <Band>
    <Intro {...intro} />
    <div className="max-w-prose border-b">
      {items?.map((item) => (
        <details key={item.title} className="border-t">
          <summary className="cursor-pointer py-4 text-lg font-semibold break-words focus-visible:outline-2">
            {item.title}
          </summary>
          <p className="pb-6">{item.text}</p>
        </details>
      ))}
    </div>
    <Action button={button} />
  </Band>
);

const Open: Section = ({ items, button, ...intro }) => (
  <Band className="bg-surface">
    <Intro {...intro} />
    <ul className="grid gap-group @tablet:grid-cols-2">
      {items?.map((item) => (
        <li key={item.title} className="grid min-w-0 content-start gap-2">
          <ItemTitle>{item.title}</ItemTitle>
          <p>{item.text}</p>
        </li>
      ))}
    </ul>
    <Action button={button} />
  </Band>
);

export const questions = { folded: Folded, open: Open };
