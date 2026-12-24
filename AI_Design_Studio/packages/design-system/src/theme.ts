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
  second?: string | null;
  second_foreground?: string | null;
};

type Family = {
  name: string;
  stack: string;
  /** How a heading is set in this family. The rest use the first family's values. */
  heading?: { weight: number; tracking: number; stretch?: number; width?: number };
};

const served = (name: string, kind: "sans-serif" | "serif") =>
  `"${name} Variable", ${kind === "serif" ? "Georgia" : "system-ui"}, ${kind}`;

/** Served families come from this package under the SIL Open Font License. */
export const fontFamilies = {
  instrument_sans: { name: "Instrument Sans", stack: served("Instrument Sans", "sans-serif") },
  system_sans: { name: "the visitor’s own sans serif", stack: "system-ui, sans-serif" },
  system_serif: { name: "the visitor’s own serif", stack: "ui-serif, Georgia, serif" },
  archivo: { name: "Archivo", stack: served("Archivo", "sans-serif") },
  archivo_wide: {
    name: "Archivo, wide",
    stack: served("Archivo", "sans-serif"),
    heading: { weight: 850, tracking: -0.025, stretch: 125, width: 0.88 },
  },
  bricolage: {
    name: "Bricolage Grotesque",
    stack: served("Bricolage Grotesque", "sans-serif"),
    heading: { weight: 700, tracking: -0.04 },
  },
  figtree: {
    name: "Figtree",
    stack: served("Figtree", "sans-serif"),
    heading: { weight: 750, tracking: -0.035 },
  },
  fraunces: {
    name: "Fraunces",
    stack: served("Fraunces", "serif"),
    heading: { weight: 700, tracking: -0.03 },
  },
  karla: { name: "Karla", stack: served("Karla", "sans-serif") },
  literata: {
    name: "Literata",
    stack: served("Literata", "serif"),
    heading: { weight: 650, tracking: -0.03 },
  },
  manrope: { name: "Manrope", stack: served("Manrope", "sans-serif") },
  newsreader: {
    name: "Newsreader",
    stack: served("Newsreader", "serif"),
    heading: { weight: 500, tracking: -0.025 },
  },
  nunito_sans: { name: "Nunito Sans", stack: served("Nunito Sans", "sans-serif") },
  sora: {
    name: "Sora",
    stack: served("Sora", "sans-serif"),
    heading: { weight: 650, tracking: -0.045, width: 0.62 },
  },
  source_serif: {
    name: "Source Serif",
    stack: served("Source Serif 4", "serif"),
    heading: { weight: 450, tracking: -0.03 },
  },
  work_sans: { name: "Work Sans", stack: served("Work Sans", "sans-serif") },
} as const satisfies Record<string, Family>;

/** Buttons and cards. Without a style, buttons follow the client's medium corner. */
export const componentStyles = {
  straight: { button: "0px", line: "1px", ink: "0%" },
  soft: { button: "8px", line: "1px", ink: "0%" },
  round: { button: "999px", line: "0px", ink: "0%" },
  marked: { button: "4px", line: "2px", ink: "100%" },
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
  intensity?: "calm" | "bold";
  heading_case?: "natural" | "capitals";
  components?: keyof typeof componentStyles | null;
};

function colorRules(colors: Colors): string[] {
  const { primary, primary_foreground, foreground, background } = colors;
  const accent = colors.accent ?? primary;
  const own = accent !== primary;
  // Without a strong colour of its own, a client uses one it has. Drawings always take a colour
  // that shows on the one behind them.
  const all = {
    ...Object.fromEntries(colorNames.map((name) => [name, colors[name]])),
    accent,
    accent_foreground: colors.accent_foreground ?? primary_foreground,
    second: colors.second ?? foreground,
    second_foreground: colors.second_foreground ?? background,
    motif: primary,
    motif_on_primary: own ? accent : primary_foreground,
    motif_on_accent: own ? primary : primary_foreground,
  };
  return Object.entries(all).map(([name, value]) => {
    // The API has checked this already. Nothing else may ever become part of a stylesheet.
    if (!/^#[0-9a-f]{6}$/.test(value ?? "")) throw new Error(`Not a colour: ${name}`);
    return `--studio-${name.replaceAll("_", "-")}: ${value}`;
  });
}

const block = (selector: string, rules: string[]) =>
  `${selector} {\n  ${rules.join(";\n  ")};\n}\n`;

export function themeCss(id: string, tokens: ClientTokens): string {
  if (!/^[0-9a-z-]{1,64}$/.test(id)) throw new Error("Not an id");
  const scope = `[data-client-theme="${id}"]`;
  const { text, radius } = tokens;
  const { group, section } = densities[tokens.density];
  const family: Family = fontFamilies[tokens.heading_font];
  const heading = { weight: 600, tracking: 0, stretch: 100, width: 0.58, ...family.heading };
  const capitals = tokens.heading_case === "capitals";
  const parts = tokens.components
    ? componentStyles[tokens.components]
    : { ...componentStyles.soft, button: `${Number(radius.md)}px` };
  const shared = [
    `--studio-font-sans: ${fontFamilies[tokens.body_font].stack}`,
    `--studio-font-heading: ${family.stack}`,
    `--studio-heading-weight: ${heading.weight}`,
    `--studio-heading-tracking: ${heading.tracking}em`,
    `--studio-heading-stretch: ${heading.stretch}%`,
    `--studio-heading-case: ${capitals ? "uppercase" : "none"}`,
    // Capitals are wider than small letters. The wide family is measured in capitals already.
    `--studio-heading-width: ${capitals ? Math.max(heading.width, 0.72) : heading.width}`,
    `--studio-scale-bold: ${tokens.intensity === "bold" ? 1 : 0}`,
    `--studio-radius-button: ${parts.button}`,
    `--studio-card-line: ${parts.line}`,
    `--studio-card-ink: ${parts.ink}`,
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
