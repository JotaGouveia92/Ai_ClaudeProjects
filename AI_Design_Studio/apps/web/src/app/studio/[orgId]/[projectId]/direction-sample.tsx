import { sections } from "@studio/design-system/sections";
import type { PageCopy } from "@studio/schemas";

import { ClientTheme } from "./client-theme";

type Props = { base: string; artifactId: string; theme: "light" | "dark"; copy: PageCopy };

/** The approved opening in the proposed look, made with the template's own sections. */
export function DirectionSample({ base, artifactId, theme, copy }: Props) {
  const [opening, next] = copy.sections;
  if (!opening) return null;
  const label = copy.sections.find((section) => section.button)?.button;
  const button = label ? { button: { label, href: "#sample" } as const } : {};
  return (
    <figure className="grid content-start gap-2">
      <figcaption className="text-sm text-muted-foreground">
        {theme === "light" ? "Light theme" : "Dark theme"}
      </figcaption>
      <div className="border">
        <ClientTheme base={base} artifactId={artifactId} theme={theme}>
          <sections.hero.centred headline={opening.headline} body={opening.body} {...button} />
          {next ? <sections.about.statement headline={next.headline} body={next.body} /> : null}
        </ClientTheme>
      </div>
    </figure>
  );
}
