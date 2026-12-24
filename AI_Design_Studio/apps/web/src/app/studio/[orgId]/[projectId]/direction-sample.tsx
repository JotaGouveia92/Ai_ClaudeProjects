import { sections } from "@studio/design-system/sections";
import type { PageCopy, VisualDirection } from "@studio/schemas";

import { ClientTheme } from "./client-theme";

type Props = {
  base: string;
  artifactId: string;
  theme: "light" | "dark";
  copy: PageCopy;
  tokens: VisualDirection["tokens"];
};

/** The approved opening in the proposed look, made with the template's own sections. */
export function DirectionSample({ base, artifactId, theme, copy, tokens }: Props) {
  const [opening, next] = copy.sections;
  if (!opening) return null;
  const Opening = tokens.intensity === "bold" ? sections.hero.poster : sections.hero.centred;
  const label = copy.sections.find((section) => section.button)?.button;
  const button = label ? { button: { label, href: "#sample" } as const } : {};
  return (
    <figure className="grid content-start gap-2">
      <figcaption className="text-sm text-muted-foreground">
        {theme === "light" ? "Light theme" : "Dark theme"}
      </figcaption>
      <div className="border">
        <ClientTheme base={base} artifactId={artifactId} theme={theme}>
          <Opening
            headline={opening.headline}
            body={opening.body}
            look={{ motif: tokens.motif, letter: opening.headline.charAt(0) }}
            {...button}
          />
          {next ? <sections.about.statement headline={next.headline} body={next.body} /> : null}
        </ClientTheme>
      </div>
    </figure>
  );
}
