import {
  type Section,
  type SectionContent,
  type SectionLink,
  sections,
} from "@studio/design-system/sections";
import type { PageCopy, PageLayout, UXStrategy, VisualDirection } from "@studio/schemas";

type Props = {
  /** Keeps this page's anchors apart from another version's on the same screen. */
  id: string;
  layout: PageLayout;
  copy: PageCopy;
  strategy: UXStrategy;
  /** The drawing of the approved direction, if it has one. */
  motif: VisualDirection["tokens"]["motif"];
};

/** The contract names a section and its version together, such as `hero.split`. */
function show(block: string, content: SectionContent) {
  const [kind, version] = block.split(".") as [keyof typeof sections, string];
  return (sections[kind] as Record<string, Section>)[version]!(content);
}

/**
 * The client's page: the layout says which section goes where, the copy holds every word, and the
 * plan holds the menu. All of it is shown as text, and links only lead to places on this page.
 */
export function ClientPage({ id, layout, copy, strategy, motif }: Props) {
  const to = (section: string) => `#${id}-${section}` as const;
  const buttonFor = (label: string): SectionLink => ({ label, href: to(layout.action_section_id) });
  const texts = new Map(copy.sections.map((section) => [section.section_id, section]));
  const label = copy.sections.find((section) => section.button)?.button;
  const letter = layout.brand.includes("&") ? "&" : layout.brand.charAt(0);
  const shared = {
    brand: layout.brand,
    headline: layout.brand,
    links: strategy.navigation.map((link) => ({ label: link.label, href: to(link.section_id) })),
  };
  return (
    <>
      {show(layout.header, { ...shared, ...(label ? { button: buttonFor(label) } : {}) })}
      {layout.sections.map(
        ({ section_id, block, pictures, tone, heading, align, columns, picture_side, band }) => {
          const text = texts.get(section_id);
          if (!text) return null;
          return (
            <div key={section_id} id={`${id}-${section_id}`}>
              {show(block, {
                headline: text.headline,
                body: text.body,
                items: text.items ?? [],
                images: pictures ?? [],
                look: { tone, heading, align, columns, picture_side, band, motif, letter },
                ...(text.button ? { button: buttonFor(text.button) } : {}),
              })}
            </div>
          );
        },
      )}
      {show(layout.footer, { ...shared, body: copy.page_description })}
    </>
  );
}
