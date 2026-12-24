import { Action, Links, type Section } from "./parts";

/** A long menu wraps within itself, so the button always stays beside the name. */
const Inline: Section = ({ brand, headline, links, button }) => (
  <header className="border-b px-4 py-4 @tablet:px-8">
    <div className="mx-auto flex max-w-page flex-wrap items-center gap-x-8 gap-y-2 @tablet:flex-nowrap">
      <p className="mr-auto font-heading text-lg font-semibold break-words @tablet:max-w-1/3 @tablet:shrink-0">
        {brand ?? headline}
      </p>
      <Links
        links={links}
        label="Menu"
        className="order-last w-full @tablet:order-none @tablet:w-auto @tablet:min-w-0"
      />
      <Action button={button} className="shrink-0" />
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
