import { cn } from "../cn";
import {
  Action,
  Band,
  columns,
  Intro,
  ItemTitle,
  still,
  type Section,
  type SectionItem,
} from "./parts";

function Step({ item, position }: { item: SectionItem; position: number }) {
  return (
    <>
      <span aria-hidden="true" className="min-w-6 font-heading text-xl leading-none text-primary">
        {position}
      </span>
      <div className="grid min-w-0 gap-1">
        <ItemTitle>{item.title}</ItemTitle>
        <p>{item.text}</p>
      </div>
    </>
  );
}

const Columns: Section = ({ items, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <ol className={cn("grid gap-group", columns(look, 3))}>
      {items?.map((item, index) => (
        <li key={item.title} className="grid min-w-0 content-start gap-3 border-t pt-4">
          <Step item={item} position={index + 1} />
        </li>
      ))}
    </ol>
    <Action button={button} look={look} />
  </Band>
);

const Path: Section = ({ items, button, look, ...intro }) => (
  <Band look={look} tone="surface">
    <div className="grid gap-group @tablet:grid-cols-2">
      <div className="grid min-w-0 content-start gap-group">
        <Intro part="part-half" look={still(look)} {...intro} />
        <Action button={button} />
      </div>
      <ol className="grid min-w-0 gap-6">
        {items?.map((item, index) => (
          <li key={item.title} className="flex gap-4">
            <Step item={item} position={index + 1} />
          </li>
        ))}
      </ol>
    </div>
  </Band>
);

const Numbers: Section = ({ items, button, look, ...intro }) => (
  <Band look={look}>
    <Intro look={look} {...intro} />
    <ol className={cn("grid gap-group", columns(look, 3))}>
      {items?.map((item, index) => (
        <li key={item.title} className="grid min-w-0 content-start gap-6 border-t pt-6">
          <span aria-hidden="true" className="numeral heading">
            {index + 1}
          </span>
          <div className="grid min-w-0 gap-1">
            <ItemTitle>{item.title}</ItemTitle>
            <p>{item.text}</p>
          </div>
        </li>
      ))}
    </ol>
    <Action button={button} look={look} />
  </Band>
);

export const steps = { columns: Columns, path: Path, numbers: Numbers };
