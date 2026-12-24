/** The design system template: every section a client page can use, and its versions. */
import { about } from "./about";
import { contact } from "./contact";
import { facts } from "./facts";
import { footer } from "./footer";
import { gallery } from "./gallery";
import { header } from "./header";
import { hero } from "./hero";
import { offer } from "./offer";
import type { Section } from "./parts";
import { pricing } from "./pricing";
import { proof } from "./proof";
import { questions } from "./questions";
import { steps } from "./steps";

export { Motif, type MotifName } from "./motif";
export type { Section, SectionContent, SectionItem, SectionLink, SectionLook } from "./parts";

/** In the order they usually appear on a page. */
export const sections = {
  header,
  hero,
  offer,
  steps,
  about,
  facts,
  proof,
  gallery,
  pricing,
  questions,
  contact,
  footer,
} satisfies Record<string, Record<string, Section>>;

export type SectionKind = keyof typeof sections;
