import type { SectionContent, SectionKind } from "@studio/design-system/sections";
import type { PageCopy } from "@studio/schemas";

const words = {
  en: {
    menu: ["What we do", "Prices", "Contact"],
    part: "Name of this part",
    text: "One or two sentences that explain this part to a visitor, in plain words.",
    offer: "What we offer",
    steps: "How it works",
    about: "About us",
    facts: "In figures",
    figure: "Figure",
    proof: "What customers say",
    quote: "A customer’s own words go here, exactly as the client supplies them.",
    person: "Customer’s name",
    gallery: "Our work",
    pricing: "Prices",
    price: "Price",
    questions: "Common questions",
    question: "A question customers really ask?",
    contact: "Talk to us",
    ways: ["Address", "Phone", "Opening hours"],
    fact: "Supplied by the client",
    picture: "Picture",
    button: "Get in touch",
  },
  pt: {
    menu: ["O que fazemos", "Preços", "Contacto"],
    part: "Nome desta parte",
    text: "Uma ou duas frases que explicam esta parte ao visitante, em palavras simples.",
    offer: "O que oferecemos",
    steps: "Como funciona",
    about: "Sobre nós",
    facts: "Em números",
    figure: "Número",
    proof: "O que dizem os clientes",
    quote: "As palavras de um cliente entram aqui, tal como foram fornecidas.",
    person: "Nome do cliente",
    gallery: "O nosso trabalho",
    pricing: "Preços",
    price: "Preço",
    questions: "Perguntas frequentes",
    question: "Uma pergunta que os clientes fazem mesmo?",
    contact: "Fale connosco",
    ways: ["Morada", "Telefone", "Horário"],
    fact: "Fornecido pelo cliente",
    picture: "Fotografia",
    button: "Entrar em contacto",
  },
};

/**
 * Neutral words that show each section at work. They describe what belongs in a place and never
 * state a price, a review or any other fact. The opening uses the approved words.
 */
export function sampleContent(
  brand: string,
  language: string,
  copy: PageCopy | undefined,
): Record<SectionKind, SectionContent> {
  const say = language.startsWith("pt") ? words.pt : words.en;
  const label = copy?.sections.find((section) => section.button)?.button ?? say.button;
  const opening = copy?.sections[0];
  const to = (kind: SectionKind) => `#${kind}` as const;
  const button = { label, href: to("contact") };
  const three = [1, 2, 3];
  const items = three.map((n) => ({ title: `${say.part} ${n}`, text: say.text }));
  const images = [...three, 4].map((n) => `${say.picture} ${n}`);
  const [offer, pricing, contact] = say.menu as [string, string, string];
  const links = [
    { label: offer, href: to("offer") },
    { label: pricing, href: to("pricing") },
    { label: contact, href: to("contact") },
  ];
  const ways = say.ways.map((title) => ({ title, text: say.fact }));
  return {
    header: { brand, headline: brand, links, button },
    hero: {
      headline: opening?.headline ?? brand,
      body: opening?.body ?? say.text,
      button,
      images,
    },
    offer: { headline: say.offer, body: say.text, items, images, button },
    steps: { headline: say.steps, body: say.text, items, button },
    about: { headline: say.about, body: say.text, images, button },
    facts: {
      headline: say.facts,
      body: say.text,
      items: three.map((n) => ({ title: `${say.figure} ${n}`, text: say.fact })),
    },
    proof: {
      headline: say.proof,
      images,
      items: [1, 2].map((n) => ({ title: `${say.person} ${n}`, text: say.quote })),
    },
    gallery: { headline: say.gallery, body: say.text, images },
    pricing: {
      headline: say.pricing,
      body: say.text,
      items: items.map((item) => ({ ...item, detail: say.price })),
      button,
    },
    questions: {
      headline: say.questions,
      items: three.map((n) => ({ title: `${n}. ${say.question}`, text: say.text })),
    },
    contact: { headline: say.contact, body: say.text, items: ways, button },
    footer: { brand, headline: brand, body: say.text, items: ways, links },
  };
}
