import { type Section, type SectionLook, sections } from "@studio/design-system/sections";

import type { StartingPoint } from "./library";
import { sampleContent } from "./sample-content";

const brand = "Business name";

/** The opening that shows a look best. */
export function LibraryOpening({ point }: { point: StartingPoint }) {
  const { hero } = sampleContent(brand, "en", undefined);
  const { motif, intensity, density } = point;
  const look = { motif, letter: brand.charAt(0) };
  let View: Section = density === "airy" ? sections.hero.aside : sections.hero.split;
  if (intensity === "bold") {
    View = sections.hero.poster;
    if (motif === "arcs" || motif === "leaves") View = sections.hero.halves;
    if (motif === "routes") View = sections.hero.stage;
    if (motif === "vessels") View = sections.hero.shelf;
  }
  const pictures = View === sections.hero.halves ? [] : (hero.images ?? []);
  // A dark main colour says less than the accent beside it.
  const tone = point.palette === "farol" ? "accent" : undefined;
  return View({ ...hero, images: pictures, look: { ...look, tone } });
}

/** A whole sample page, made of the template's sections with neutral words. */
export function LibraryPage({ point }: { point: StartingPoint }) {
  const content = sampleContent(brand, "en", undefined);
  const base: SectionLook = { motif: point.motif, letter: brand.charAt(0) };
  const { header, offer, steps, about, pricing, contact, footer } = sections;
  if (point.intensity === "calm") {
    return (
      <>
        {header.inline(content.header)}
        <LibraryOpening point={point} />
        {offer.cards({ ...content.offer, look: { tone: "surface" } })}
        {about.portrait(content.about)}
        {steps.columns({ ...content.steps, look: { tone: "muted" } })}
        {pricing.list(content.pricing)}
        {contact.bold(content.contact)}
        {footer.columns(content.footer)}
      </>
    );
  }
  const pieces = point.motif === "vessels" ? offer.showcase : offer.blocks;
  return (
    <>
      {header.inline(content.header)}
      <LibraryOpening point={point} />
      {offer.index({
        ...content.offer,
        items: content.offer.items!.map((item, n) => ({ ...item, title: `Part ${n + 1}` })),
        look: base,
      })}
      {steps.numbers({ ...content.steps, look: { ...base, band: true } })}
      {pieces({ ...content.offer, look: base })}
      {pricing.list(content.pricing)}
      {contact.bold({ ...content.contact, look: { ...base, tone: "accent", align: "start" } })}
      {footer.columns(content.footer)}
    </>
  );
}
