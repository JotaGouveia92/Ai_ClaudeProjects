import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";

import { type ClientTokens, themeCss } from "../src/theme";

const generated = readFileSync(new URL("../src/generated/tokens.css", import.meta.url), "utf8");
const id = "0f8b6a52-3c1d-4e5f-8a9b-0c1d2e3f4a5b";
const colors = (value: string) =>
  Object.fromEntries(
    "background foreground surface muted muted_foreground border input primary primary_foreground ring"
      .split(" ")
      .map((name) => [name, value]),
  ) as ClientTokens["light"];
const tokens: ClientTokens = {
  light: colors("#ffffff"),
  dark: colors("#000000"),
  heading_font: "system_serif",
  body_font: "system_sans",
  text: { base: 1, lg: 1.25, xl: 1.75, xxl: 3 },
  radius: { sm: 2, md: 4, lg: 8 },
  density: "airy",
};

describe("a client's theme", () => {
  it("only changes variables the design system defines", () => {
    const names = [...themeCss(id, tokens).matchAll(/--studio-[\w-]+(?=:)/g)].map(([name]) => name);
    expect(names).toHaveLength(36);
    for (const name of names) expect(generated).toContain(`${name}:`);
  });

  it("uses the primary colour where a client has no accent", () => {
    const light = { ...colors("#ffffff"), primary: "#112233" };
    expect(themeCss(id, { ...tokens, light })).toContain("--studio-accent: #112233");
    const own = { ...light, accent: "#ffd21f", accent_foreground: "#111111" };
    expect(themeCss(id, { ...tokens, light: own })).toContain("--studio-accent: #ffd21f");
  });

  it("reaches nothing outside the elements marked with its id", () => {
    const selectors = [...themeCss(id, tokens).matchAll(/^(\S.*) \{$/gm)].map(([, name]) => name);
    expect(selectors).toHaveLength(3);
    for (const name of selectors) expect(name).toMatch(`[data-client-theme="${id}"]`);
  });

  it("refuses anything that is not a value", () => {
    const evil = { ...tokens, light: colors("red;} body{display:none") };
    expect(() => themeCss(id, evil)).toThrow("Not a colour");
    expect(() => themeCss('"] body', tokens)).toThrow("Not an id");
  });
});
