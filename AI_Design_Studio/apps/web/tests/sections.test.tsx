import { type Section, type SectionContent, sections } from "@studio/design-system/sections";
import type { PageCopy, PageLayout, UXStrategy } from "@studio/schemas";
import catalog from "@studio/schemas/section-catalog";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";

import { ClientPage } from "@/components/client-page";
import { sampleContent } from "@/components/sample-content";

const versions = Object.entries(sections).flatMap(([kind, views]) =>
  Object.entries(views as Record<string, Section>).map(
    ([name, View]) => [kind as keyof typeof sections, name, View] as const,
  ),
);
const content = sampleContent("Padaria Sol", "pt-PT", undefined);

describe("the design system template", () => {
  it("offers a choice of versions for each section", () => {
    for (const views of Object.values(sections)) {
      expect(Object.keys(views).length).toBeGreaterThanOrEqual(2);
    }
  });

  it.each(versions)("%s, %s shows its words as text and survives having few", (kind, _, View) => {
    const { headline } = content[kind];
    expect(renderToStaticMarkup(<View {...content[kind]} />)).toContain(headline);
    expect(renderToStaticMarkup(<View headline="<b>Only</b>" />)).toContain("&lt;b&gt;Only");
  });

  it("states no number a client did not give", () => {
    const text = JSON.stringify([content.pricing, content.proof, content.contact]);
    expect(text).not.toMatch(/€|\d{2,}/);
  });
});

describe("what the UI designer is told about each section", () => {
  const byName = new Map(versions.map(([kind, name, View]) => [`${kind}.${name}`, View]));

  it("covers every section except the header and the footer", () => {
    const inside = [...byName.keys()].filter((name) => !/^(header|footer)\./.test(name));
    expect(catalog.map(({ block }) => block).sort()).toEqual(inside.sort());
  });

  it.each(catalog)("$block shows what the catalog says", ({ block, items, max_pictures }) => {
    const text: SectionContent = {
      headline: "HEADLINE",
      body: "BODY",
      button: { label: "BUTTON", href: "#x" },
      items: [1, 2].map((n) => ({ title: `TITLE${n}`, text: `TEXT${n}` })),
      images: Array.from({ length: max_pictures }, (_, n) => `PICTURE${n}`),
    };
    // A picture per item, where a block has both.
    if (items && max_pictures)
      text.items = text.images!.map((n) => ({ title: `TITLE${n}`, text: `TEXT${n}` }));
    const html = renderToStaticMarkup(byName.get(block)!(text));
    for (const word of ["HEADLINE", "BODY", "BUTTON", ...text.images!])
      expect(html).toContain(word);
    for (const item of text.items!) {
      expect(html.includes(item.title) && html.includes(item.text)).toBe(items);
    }
    if (max_pictures === 0) {
      expect(
        renderToStaticMarkup(byName.get(block)!({ ...text, images: ["EXTRA"] })),
      ).not.toContain("EXTRA");
    }
  });
});

describe("how a section adjusts", () => {
  const blocks = new Map(versions.map(([kind, name, View]) => [`${kind}.${name}`, View]));
  const text: SectionContent = {
    headline: "HEADLINE",
    body: "BODY",
    button: { label: "BUTTON", href: "#x" },
    items: [1, 2, 3].map((n) => ({ title: `TITLE${n}`, text: `TEXT${n}` })),
    images: ["ONE", "TWO", "THREE"],
  };
  const choices = {
    align: ["start", "centre"],
    columns: [2, 3, 4],
    picture_side: ["start", "end"],
  } as const;

  it.each(catalog)("$block takes the options in the catalog and no other", (option) => {
    const View = blocks.get(option.block)!;
    for (const [name, values] of Object.entries(choices)) {
      const looks = values.map((value) =>
        renderToStaticMarkup(<View {...text} look={{ [name]: value }} />),
      );
      const listed = (option.adjustments as string[]).includes(name);
      expect(new Set(looks).size, name).toBe(listed ? values.length : 1);
    }
  });

  it.each(catalog)("$block takes every tone and heading size", ({ block }) => {
    const View = blocks.get(block)!;
    for (const tone of ["page", "surface", "muted", "primary", "accent", "inverse"] as const) {
      const html = renderToStaticMarkup(<View {...text} look={{ tone }} />);
      expect(html).toContain(`data-tone="${tone}"`);
    }
    const sizes = (["regular", "large", "huge"] as const).map((heading) =>
      renderToStaticMarkup(<View {...text} look={{ heading }} />),
    );
    expect(new Set(sizes).size).toBe(3);
  });

  it("keeps a section's own look where a stored layout says nothing", () => {
    const empty = { tone: null, heading: null, align: null, columns: null, picture_side: null };
    for (const View of blocks.values()) {
      expect(renderToStaticMarkup(<View {...text} look={empty} />)).toBe(
        renderToStaticMarkup(<View {...text} />),
      );
    }
  });
});

describe("the client's page", () => {
  const copy: PageCopy = {
    language: "en",
    page_title: "Padaria Sol",
    page_description: "Bread, every day.",
    sections: [
      { section_id: "top", headline: "Padaria Sol", body: "Welcome", button: "Order" },
      {
        section_id: "list",
        headline: "Breads",
        body: "All",
        items: [{ title: "Rye", text: "<i>Dark</i>" }],
      },
      { section_id: "end", headline: "Talk", body: "Now", button: "Order" },
    ],
  };
  const layout = {
    brand: "Padaria Sol",
    header: "header.inline",
    footer: "footer.columns",
    action_section_id: "end",
    sections: [
      { section_id: "top", block: "hero.split", pictures: ["A warm loaf"] },
      { section_id: "list", block: "offer.cards", tone: "accent", columns: 2 },
      { section_id: "end", block: "contact.bold" },
    ],
  } as unknown as PageLayout;
  const strategy = { navigation: [{ label: "Our breads", section_id: "list" }] } as UXStrategy;
  const html = renderToStaticMarkup(
    <ClientPage id="v1" {...{ layout, copy, strategy }} motif="waves" />,
  );

  it("shows every approved word, in order and as text", () => {
    const words = ["Welcome", "A warm loaf", "Breads", "Rye", "&lt;i&gt;Dark&lt;/i&gt;", "Talk"];
    const places = words.map((word) => html.indexOf(word));
    expect(places.every((place) => place >= 0)).toBe(true);
    expect(places).toEqual([...places].sort((a, b) => a - b));
    expect(html).toContain("Bread, every day.");
  });

  it("adjusts a section as the layout says", () => {
    expect(html).toContain('data-tone="accent"');
    expect(html).not.toContain("@tablet:grid-cols-4");
  });

  it("only links to sections that are on the page", () => {
    const targets = [...html.matchAll(/href="([^"]*)"/g)].map(([, href]) => href!);
    expect(new Set(targets)).toEqual(new Set(["#v1-list", "#v1-end"]));
    for (const target of targets) expect(html).toContain(`id="${target.slice(1)}"`);
  });
});
