import { cn } from "../cn";
import { Links, type Section } from "./parts";

const Line: Section = ({ brand, headline, links }) => (
  <footer className="border-t px-4 py-6 text-sm @tablet:px-8">
    <div className="mx-auto flex max-w-page flex-wrap items-center gap-x-8 gap-y-2">
      <p className="mr-auto font-semibold">{brand ?? headline}</p>
      <Links links={links} label="Footer" />
    </div>
  </footer>
);

const Columns: Section = ({ brand, headline, body, items, links }) => (
  <footer className="bg-muted px-4 py-group @tablet:px-8">
    <div
      className={cn(
        "mx-auto grid max-w-page gap-group",
        items?.length ? "@tablet:grid-cols-3" : "@tablet:grid-cols-2",
      )}
    >
      <div className="grid min-w-0 content-start gap-2">
        <p className="font-heading text-lg font-semibold">{brand ?? headline}</p>
        {body ? <p className="text-muted-foreground">{body}</p> : null}
      </div>
      {items?.length ? (
        <dl className="grid min-w-0 content-start gap-3">
          {items.map((item) => (
            <div key={item.title}>
              <dt className="text-sm text-muted-foreground">{item.title}</dt>
              <dd className="break-words">{item.text}</dd>
            </div>
          ))}
        </dl>
      ) : null}
      <Links links={links} label="Footer" />
    </div>
  </footer>
);

export const footer = { line: Line, columns: Columns };
