import { type Section, sections } from "@studio/design-system/sections";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";

import { sampleContent } from "@/components/sample-content";

const versions = Object.entries(sections).flatMap(([kind, views]) =>
  Object.entries(views as Record<string, Section>).map(
    ([name, View]) => [kind as keyof typeof sections, name, View] as const,
  ),
);
const content = sampleContent("Padaria Sol", "pt-PT", undefined);

describe("the design system template", () => {
  it("has two or three versions of each section", () => {
    for (const views of Object.values(sections)) {
      expect([2, 3]).toContain(Object.keys(views).length);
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
