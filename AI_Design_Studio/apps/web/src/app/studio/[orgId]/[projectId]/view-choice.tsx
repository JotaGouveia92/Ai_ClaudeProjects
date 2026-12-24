import { Button } from "@studio/design-system/components/button";
import Link from "next/link";

const themes = { light: "Light", dark: "Dark" } as const;
const widthNames = { phone: "Phone", tablet: "Tablet", desktop: "Desktop" } as const;
export const widths = { phone: "max-w-phone", tablet: "max-w-tablet", desktop: "" } as const;

type View = { theme: keyof typeof themes; width: keyof typeof widths };

const pick = <K extends string>(options: Record<K, string>, value: unknown, fallback: K): K =>
  typeof value === "string" && Object.hasOwn(options, value) ? (value as K) : fallback;

export function viewOf(query: Record<string, string | string[] | undefined>): View {
  return {
    theme: pick(themes, query.theme, "light"),
    width: pick(widths, query.width, "desktop"),
  };
}

type ChoiceProps<K extends string> = {
  label: string;
  options: Record<K, string>;
  current: K;
  href: (option: K) => { query: View };
};

function Choice<K extends string>({ label, options, current, href }: ChoiceProps<K>) {
  return (
    <nav aria-label={label} className="flex flex-wrap gap-1">
      {(Object.keys(options) as K[]).map((option) => (
        <Button key={option} asChild variant={option === current ? "outline" : "ghost"}>
          <Link href={href(option)} scroll={false} aria-current={option === current || undefined}>
            {options[option]}
          </Link>
        </Button>
      ))}
    </nav>
  );
}

/** Theme and width live in the address, so one view can be reloaded or sent to a colleague. */
export function ViewChoice({ theme, width }: View) {
  return (
    <div className="flex flex-wrap items-center justify-between gap-3">
      <Choice
        label="Theme"
        options={themes}
        current={theme}
        href={(option) => ({ query: { theme: option, width } })}
      />
      <Choice
        label="Width"
        options={widthNames}
        current={width}
        href={(option) => ({ query: { theme, width: option } })}
      />
    </div>
  );
}
