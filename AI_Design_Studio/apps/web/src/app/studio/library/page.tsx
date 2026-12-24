import { Button } from "@studio/design-system/components/button";
import { sections } from "@studio/design-system/sections";
import type { Metadata, Route } from "next";
import Link from "next/link";
import type { ReactNode } from "react";

import { library } from "@/components/library";
import { LibraryOpening } from "@/components/library-page";
import { Shell } from "@/components/shell";

import { ClientTheme } from "../[orgId]/[projectId]/client-theme";

export const metadata: Metadata = { title: "Library" };

const base = "/studio/library";
const shown = [
  ["primary", 4],
  ["accent", 3],
  ["second", 3],
  ["muted", 2],
  ["background", 2],
  ["foreground", 2],
] as const;

type Colors = (typeof library.palettes)[number]["light"];

/** The colours of one theme side by side. The strong ones take more room. */
function Strip({ colors }: { colors: Colors }) {
  const own = shown.flatMap(([name, width]) => {
    const color = colors[name];
    return color ? [{ name, width, color }] : [];
  });
  const total = own.reduce((sum, { width }) => sum + width, 0);
  return (
    <svg
      viewBox={`0 0 ${total} 4`}
      preserveAspectRatio="none"
      aria-hidden="true"
      className="h-20 w-full"
    >
      {own.map(({ name, width, color }, index) => (
        <rect
          key={name}
          x={own.slice(0, index).reduce((sum, one) => sum + one.width, 0)}
          width={width}
          height="4"
          fill={color}
        />
      ))}
    </svg>
  );
}

function Group({
  id,
  title,
  text,
  children,
}: {
  id: string;
  title: string;
  text: string;
  children: ReactNode;
}) {
  return (
    <section id={id} aria-labelledby={`${id}-title`} className="grid gap-6 border-t py-10">
      <div className="grid max-w-prose gap-2">
        <h2 id={`${id}-title`} className="text-xl font-semibold">
          {title}
        </h2>
        <p>{text}</p>
      </div>
      {children}
    </section>
  );
}

/** Everything the art director can start from. Each client then gets values of its own. */
export default function LibraryIndexPage() {
  return (
    <Shell title="Library" back={<Link href="/studio">All organizations</Link>}>
      {(["bold", "calm"] as const).map((intensity) => (
        <Group
          key={intensity}
          id={intensity}
          title={intensity === "bold" ? "Bold looks" : "Calm looks"}
          text={
            intensity === "bold"
              ? "Type as wide as the screen, blocks of strong colour and a drawing."
              : "Measured type and quiet colours, for trust and for taking time."
          }
        >
          <ul className="grid gap-8 md:grid-cols-2">
            {library.starting_points
              .filter((point) => point.intensity === intensity)
              .map((point) => (
                <li key={point.id} className="grid min-w-0 content-start gap-3">
                  <div className="max-h-160 overflow-hidden border" inert>
                    <ClientTheme base={base} artifactId={point.id} theme="light">
                      <LibraryOpening point={point} />
                    </ClientTheme>
                  </div>
                  <h3 className="font-semibold">
                    <Link href={`${base}/${point.id}` as Route} className="underline">
                      {point.name}
                    </Link>
                  </h3>
                  <p className="text-muted-foreground">{point.suits}</p>
                </li>
              ))}
          </ul>
        </Group>
      ))}
      <Group
        id="colours"
        title="Colour palettes"
        text="Each has a light and a dark theme, and every text colour is checked for contrast."
      >
        <ul className="grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {library.palettes.map((palette) => (
            <li key={palette.id} className="grid gap-2">
              <div className="border">
                <Strip colors={palette.light} />
                <Strip colors={palette.dark} />
              </div>
              <p>
                <span className="font-semibold">{palette.name}</span>{" "}
                <span className="text-muted-foreground">{palette.intensity}</span>
              </p>
            </li>
          ))}
        </ul>
      </Group>
      <Group
        id="fonts"
        title="Font pairings"
        text="All have an open licence, are free for commercial use and are served by the studio."
      >
        <ul className="grid gap-6 md:grid-cols-2">
          {library.fonts.map((fonts) => (
            <li key={fonts.id} className="grid min-w-0 gap-2">
              <ClientTheme base={base} artifactId={`fonts-${fonts.id}`} theme="light">
                <div className="grid gap-3 p-6">
                  <p className="heading text-2xl leading-tight break-words">
                    A good first impression
                  </p>
                  <p>Running text must read well on any screen: ação, coração, 1234567890.</p>
                </div>
              </ClientTheme>
              <p>
                <span className="font-semibold">{fonts.name}</span>{" "}
                <span className="text-muted-foreground">{fonts.character}</span>
              </p>
            </li>
          ))}
        </ul>
      </Group>
      <Group
        id="components"
        title="Component styles"
        text="The shape of buttons, cards and pictures. Any style works with any palette."
      >
        <ul className="grid gap-6 md:grid-cols-2">
          {library.components.map((style) => (
            <li key={style.id} className="grid min-w-0 content-start gap-2">
              <ClientTheme base={base} artifactId={`components-${style.id}`} theme="light">
                <div className="grid gap-6 p-6">
                  <div className="flex flex-wrap gap-3">
                    <Button>Main action</Button>
                    <Button variant="outline">Second action</Button>
                  </div>
                </div>
                {sections.offer.cards({
                  headline: "Cards",
                  items: [
                    { title: "Name of this part", text: "One sentence that explains it." },
                    { title: "Another part", text: "One sentence that explains it." },
                  ],
                  look: { columns: 2 },
                })}
              </ClientTheme>
              <p className="font-semibold">{style.name}</p>
            </li>
          ))}
        </ul>
      </Group>
    </Shell>
  );
}
