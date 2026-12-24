import { Action, Links, type Section } from "./parts";

const Inline: Section = ({ brand, headline, links, button }) => (
  <header className="border-b px-4 py-4 @tablet:px-8">
    <div className="mx-auto flex max-w-page flex-wrap items-center gap-x-8 gap-y-2">
      <p className="mr-auto font-heading text-lg font-semibold">{brand ?? headline}</p>
      <Links links={links} label="Menu" />
      <Action button={button} />
    </div>
  </header>
);

const Centred: Section = ({ brand, headline, links }) => (
  <header className="grid justify-items-center gap-2 px-4 py-6 text-center">
    <p className="font-heading text-xl font-semibold">{brand ?? headline}</p>
    <Links links={links} label="Menu" />
  </header>
);

export const header = { inline: Inline, centred: Centred };
