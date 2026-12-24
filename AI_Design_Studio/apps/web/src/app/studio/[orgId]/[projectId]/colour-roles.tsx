import type { VisualDirection } from "@studio/schemas";

/** What each colour is for, in the order a person meets it on the page. */
const roles = [
  ["primary", "Buttons and links"],
  ["primary_foreground", "Text on buttons"],
  ["accent", "Highlighted areas"],
  ["accent_foreground", "Text on highlighted areas"],
  ["second", "Second highlight"],
  ["second_foreground", "Text on the second highlight"],
  ["background", "Page"],
  ["foreground", "Text"],
  ["surface", "Cards"],
  ["muted", "Quiet areas"],
  ["muted_foreground", "Secondary text"],
  ["border", "Lines"],
  ["input", "Form field edges"],
  ["ring", "Keyboard focus"],
] as const;

function Swatch({ color }: { color: string }) {
  return (
    <svg viewBox="0 0 48 32" aria-hidden="true" className="h-8 w-12 shrink-0 rounded-sm border">
      <rect width="100%" height="100%" fill={color} />
    </svg>
  );
}

export function ColourRoles({
  tokens,
}: {
  tokens: Pick<VisualDirection["tokens"], "light" | "dark">;
}) {
  return (
    <ul className="grid gap-3 sm:grid-cols-2">
      {roles.map(([name, use]) => {
        const light = tokens.light[name];
        const dark = tokens.dark[name];
        // A direction without an accent of its own has nothing to show for it.
        if (!light || !dark) return null;
        return (
          <li key={name} className="flex items-center gap-3">
            <Swatch color={light} />
            <Swatch color={dark} />
            <span>
              {use}
              <span className="block text-sm text-muted-foreground">
                {light} and {dark}
              </span>
            </span>
          </li>
        );
      })}
    </ul>
  );
}
