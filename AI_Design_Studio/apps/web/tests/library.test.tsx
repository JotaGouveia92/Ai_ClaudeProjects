import { themeCss } from "@studio/design-system/theme";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";

import { library, tokensNamed, tokensOf } from "@/components/library";
import { LibraryPage } from "@/components/library-page";

describe("the library", () => {
  it.each(library.starting_points)("$id becomes a stylesheet and a whole page", (point) => {
    const css = themeCss(point.id, tokensOf(point));
    expect(css).toContain(`[data-client-theme="${point.id}"]`);
    expect(css).toContain(`--studio-scale-bold: ${point.intensity === "bold" ? 1 : 0}`);
    expect(css).not.toContain("undefined");
    const html = renderToStaticMarkup(<LibraryPage point={point} />);
    expect(html).toContain("Business name");
    expect(html).not.toMatch(/undefined|€/);
  });

  it("has a stylesheet for each font pairing and component style, and for nothing else", () => {
    for (const { id } of library.fonts) expect(tokensNamed(`fonts-${id}`)).toBeDefined();
    for (const { id } of library.components) expect(tokensNamed(`components-${id}`)).toBeDefined();
    expect(tokensNamed("fonts-comic")).toBeUndefined();
  });
});
