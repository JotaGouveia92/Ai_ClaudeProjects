/** One client's approved values, as CSS that reaches only the elements marked with its id. */

const colorNames = [
  "background",
  "foreground",
  "surface",
  "muted",
  "muted_foreground",
  "border",
  "input",
  "primary",
  "primary_foreground",
  "ring",
] as const;
type Colors = Record<(typeof colorNames)[number], string> & {
  accent?: string | null;
  accent_foreground?: string | null;
};

export const fontFamilies = {
  instrument_sans: '"Instrument Sans Variable", system-ui, sans-serif',
  system_sans: "system-ui, sans-serif",
  system_serif: "ui-serif, Georgia, serif",
} as const;

/** The room inside a group and around a section. A person chooses the level, never the size. */
const densities = {
  compact: { group: "1.5rem", section: "3rem" },
  regular: { group: "2rem", section: "5rem" },
  airy: { group: "2.5rem", section: "7rem" },
} as const;

export type ClientTokens = {
  light: Colors;
  dark: Colors;
  heading_font: keyof typeof fontFamilies;
  body_font: keyof typeof fontFamilies;
  text: { base: number; lg: number; xl: number; xxl: number };
  radius: { sm: number; md: number; lg: number };
  density: keyof typeof densities;
};

function colorRules(colors: Colors): string[] {
  // Without an accent of its own, a client's accent is its primary colour.
  const all = {
    ...colors,
    accent: colors.accent ?? colors.primary,
    accent_foreground: colors.accent_foreground ?? colors.primary_foreground,
  };
  return ([...colorNames, "accent", "accent_foreground"] as const).map((name) => {
    const value = all[name];
    // The API has checked this already. Nothing else may ever become part of a stylesheet.
    if (!/^#[0-9a-f]{6}$/.test(value)) throw new Error(`Not a colour: ${name}`);
    return `--studio-${name.replace("_", "-")}: ${value}`;
  });
}

const block = (selector: string, rules: string[]) =>
  `${selector} {\n  ${rules.join(";\n  ")};\n}\n`;

export function themeCss(id: string, tokens: ClientTokens): string {
  if (!/^[0-9a-f-]{36}$/.test(id)) throw new Error("Not an id");
  const scope = `[data-client-theme="${id}"]`;
  const { text, radius } = tokens;
  const { group, section } = densities[tokens.density];
  const shared = [
    `--studio-font-sans: ${fontFamilies[tokens.body_font]}`,
    `--studio-font-heading: ${fontFamilies[tokens.heading_font]}`,
    `--studio-text-base: ${Number(text.base)}rem`,
    `--studio-text-lg: ${Number(text.lg)}rem`,
    `--studio-text-xl: ${Number(text.xl)}rem`,
    `--studio-text-2xl: ${Number(text.xxl)}rem`,
    `--studio-text-3xl: ${Number(text.xxl) * 1.5}rem`,
    `--studio-radius-sm: ${Number(radius.sm)}px`,
    `--studio-radius-md: ${Number(radius.md)}px`,
    `--studio-radius-lg: ${Number(radius.lg)}px`,
    `--studio-spacing-group: ${group}`,
    `--studio-spacing-section: ${section}`,
  ];
  return [
    block(scope, shared),
    block(`${scope}[data-theme="light"]`, ["color-scheme: light", ...colorRules(tokens.light)]),
    block(`${scope}[data-theme="dark"]`, ["color-scheme: dark", ...colorRules(tokens.dark)]),
  ].join("");
}
