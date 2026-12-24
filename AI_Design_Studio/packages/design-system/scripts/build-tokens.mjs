/** tokens/tokens.json -> CSS variables, a Tailwind theme and typed names. `--check` fails on drift. */
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";

const root = new URL("..", import.meta.url);
const read = (path) => readFileSync(new URL(path, root), "utf8");

export function build(source) {
  const light = [];
  const dark = [];
  const theme = [];
  const names = [];
  for (const [group, entries] of Object.entries(source)) {
    if (group.startsWith("$")) continue;
    for (const [name, token] of Object.entries(entries)) {
      if (name.startsWith("$")) continue;
      const variable = `--${group}-${name}`;
      const value = Array.isArray(token.$value)
        ? token.$value.map((v) => (v.includes(" ") ? `"${v}"` : v)).join(", ")
        : token.$value;
      names.push(`${group}.${name}`);
      if (group === "color") {
        const darkValue = token.$extensions?.["studio.dark"];
        if (!darkValue) throw new Error(`color.${name} needs a dark value`);
        light.push(`  --studio-${name}: ${value};`);
        dark.push(`    --studio-${name}: ${darkValue};`);
        theme.push(`  ${variable}: var(--studio-${name});`);
      } else if (group === "container") {
        // These also name container queries, which cannot read a variable.
        theme.push(`  ${variable}: ${value};`);
      } else {
        theme.push(`  ${variable}: var(--studio-${group}-${name});`);
        light.push(`  --studio-${group}-${name}: ${value};`);
      }
    }
  }
  const note = "Generated from tokens/tokens.json by `pnpm tokens`. Do not edit.";
  const css = `/* ${note} */
:root {
  color-scheme: light dark;
${light.join("\n")}
}
@media (prefers-color-scheme: dark) {
  :root {
${dark.join("\n")}
  }
}
/* Clearing Tailwind's palette makes a class outside the design system do nothing. */
@theme inline {
  --color-*: initial;
  --radius-*: initial;
  --text-*: initial;
  --container-*: initial;
${theme.join("\n")}
}
`;
  const ts = `/** ${note} */
export const tokenNames = [
${names.map((n) => `  "${n}",`).join("\n")}
] as const;
export type TokenName = (typeof tokenNames)[number];
`;
  return { "tokens.css": css, "tokens.ts": ts };
}

if (process.argv[1] === new URL(import.meta.url).pathname) {
  const files = build(JSON.parse(read("tokens/tokens.json")));
  mkdirSync(new URL("src/generated/", root), { recursive: true });
  for (const [name, content] of Object.entries(files)) {
    const path = `src/generated/${name}`;
    if (!process.argv.includes("--check")) writeFileSync(new URL(path, root), content);
    else if (read(path) !== content) {
      console.error(`${path} is out of date. Run \`pnpm tokens\`.`);
      process.exitCode = 1;
    }
  }
}
