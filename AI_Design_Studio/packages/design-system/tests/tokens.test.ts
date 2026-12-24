import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { describe, expect, it } from "vitest";

import { build } from "../scripts/build-tokens.mjs";
import tokens from "../tokens/tokens.json";

const root = join(import.meta.dirname, "..");
type Color = { $value: string; $extensions: { "studio.dark": string } };
const color = (name: string) => (tokens.color as unknown as Record<string, Color>)[name]!;

function luminance(hex: string): number {
  const [r, g, b] = [1, 3, 5].map((i) => {
    const c = parseInt(hex.slice(i, i + 2), 16) / 255;
    return c <= 0.03928 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4;
  }) as [number, number, number];
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

function contrast(a: string, b: string): number {
  const [hi, lo] = [luminance(a), luminance(b)].sort((x, y) => y - x) as [number, number];
  return (hi + 0.05) / (lo + 0.05);
}

describe("design tokens", () => {
  it("match the generated files", () => {
    for (const [name, content] of Object.entries(build(tokens))) {
      expect(readFileSync(join(root, "src/generated", name), "utf8")).toBe(content);
    }
  });

  it.each([
    ["foreground", "background", 4.5],
    ["foreground", "surface", 4.5],
    ["foreground", "muted", 4.5],
    ["muted-foreground", "background", 4.5],
    ["muted-foreground", "surface", 4.5],
    ["muted-foreground", "muted", 4.5],
    ["primary-foreground", "primary", 4.5],
    ["primary", "background", 4.5],
    ["accent-foreground", "accent", 4.5],
    ["second-foreground", "second", 4.5],
    ["attention-foreground", "attention", 4.5],
    ["success", "surface", 4.5],
    ["destructive", "surface", 4.5],
    ["destructive", "background", 4.5],
    ["input", "surface", 3],
    ["ring", "background", 3],
  ])("%s on %s meets WCAG AA in both themes", (fg, bg, minimum) => {
    expect(contrast(color(fg).$value, color(bg).$value)).toBeGreaterThanOrEqual(minimum);
    const dark = (name: string) => color(name).$extensions["studio.dark"];
    expect(contrast(dark(fg), dark(bg))).toBeGreaterThanOrEqual(minimum);
  });

  it("are the only source of visual values", () => {
    const offenders: string[] = [];
    const own = [join(root, "src/components"), join(root, "src/sections")];
    for (const dir of [...own, join(root, "../../apps/web/src")]) {
      for (const file of readdirSync(dir, { recursive: true, encoding: "utf8" })) {
        if (!file.endsWith(".tsx")) continue;
        const text = readFileSync(join(dir, file), "utf8");
        // Arbitrary Tailwind values such as `p-[13px]`, raw colours and inline styles.
        const found = text.match(
          /[a-z]-\[(?:#|\d|rgb|oklch|hsl)[^\]]*\]|#[0-9a-f]{6}\b|\bstyle=\{/gi,
        );
        if (found) offenders.push(`${file}: ${found.join(", ")}`);
      }
    }
    expect(offenders).toEqual([]);
  });
});
