import type { ClientTokens } from "@studio/design-system/theme";
import type { VisualDirection } from "@studio/schemas";
import data from "@studio/schemas/design-library";

type Tokens = VisualDirection["tokens"];
type Colors = Tokens["light"];

/** The same file the art director works from. The schemas package checks it against the contract. */
export const library = data as unknown as {
  palettes: { id: string; name: string; intensity: "calm" | "bold"; light: Colors; dark: Colors }[];
  fonts: {
    id: string;
    name: string;
    character: string;
    heading_font: Tokens["heading_font"];
    body_font: Tokens["body_font"];
    heading_case: "natural" | "capitals";
  }[];
  components: {
    id: NonNullable<Tokens["components"]>;
    name: string;
    radius: Tokens["radius"];
  }[];
  starting_points: {
    id: string;
    name: string;
    suits: string;
    intensity: "calm" | "bold";
    palette: string;
    fonts: string;
    components: string;
    motif: NonNullable<Tokens["motif"]> | null;
    density: NonNullable<Tokens["density"]>;
    text: Tokens["text"];
  }[];
};

export type StartingPoint = (typeof library.starting_points)[number];

const byId = <T extends { id: string }>(all: T[], id: string) => all.find((one) => one.id === id);

/** A starting point's values as a client would first receive them. */
export function tokensOf(point: StartingPoint): ClientTokens & Tokens {
  const palette = byId(library.palettes, point.palette)!;
  const fonts = byId(library.fonts, point.fonts)!;
  const components = byId(library.components, point.components)!;
  const { heading_font, body_font, heading_case } = fonts;
  const { light, dark } = palette;
  const { text, density, intensity, motif } = point;
  const { radius, id } = components;
  return {
    ...{ light, dark, heading_font, body_font, heading_case, radius },
    ...{ text, density, intensity, motif, components: id },
  };
}

/** What a stylesheet of the library can be named after: a look, a font pairing or a style. */
export function tokensNamed(name: string): ClientTokens | undefined {
  const point = byId(library.starting_points, name);
  if (point) return tokensOf(point);
  const plain = tokensOf(byId(library.starting_points, "counsel-calm")!);
  const fonts = library.fonts.find(({ id }) => `fonts-${id}` === name);
  if (fonts) {
    const { heading_font, body_font, heading_case } = fonts;
    return { ...plain, heading_font, body_font, heading_case };
  }
  const style = library.components.find(({ id }) => `components-${id}` === name);
  if (style) {
    const figtree = { heading_font: "figtree", body_font: "figtree" } as const;
    return { ...plain, ...figtree, components: style.id, radius: style.radius };
  }
  return undefined;
}
