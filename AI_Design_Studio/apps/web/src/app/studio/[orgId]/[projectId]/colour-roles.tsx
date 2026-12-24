import type { VisualDirection } from "@studio/schemas";

/** What each colour is for, in the order a person meets it on the page. */
const roles = [
  ["primary", "Buttons and links"],
  ["primary_foreground", "Text on buttons"],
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

export function ColourRoles({ tokens }: { tokens: VisualDirection["tokens"] }) {
  return (
    <ul className="grid gap-3 sm:grid-cols-2">
      {roles.map(([name, use]) => (
        <li key={name} className="flex items-center gap-3">
          <Swatch color={tokens.light[name]} />
          <Swatch color={tokens.dark[name]} />
          <span>
            {use}
            <span className="block text-sm text-muted-foreground">
              {tokens.light[name]} and {tokens.dark[name]}
            </span>
          </span>
        </li>
      ))}
    </ul>
  );
}
