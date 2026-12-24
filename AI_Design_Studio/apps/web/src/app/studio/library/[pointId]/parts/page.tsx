import { type Section, type SectionKind, sections } from "@studio/design-system/sections";
import type { Metadata, Route } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { ComponentSheet } from "@/components/component-sheet";
import { library } from "@/components/library";
import { sampleContent } from "@/components/sample-content";
import { sectionNames } from "@/components/section-names";
import { Shell } from "@/components/shell";

import { ClientTheme } from "../../../[orgId]/[projectId]/client-theme";
import { ViewChoice, viewOf, widths } from "../../../[orgId]/[projectId]/view-choice";

export const metadata: Metadata = { title: "Components and sections" };

const kinds = Object.keys(sections) as SectionKind[];
const brand = "Business name";

/** The whole design system in one look: every component, and every version of every section. */
export default async function PartsPage({
  params,
  searchParams,
}: PageProps<"/studio/library/[pointId]/parts">) {
  const { pointId } = await params;
  const point = library.starting_points.find(({ id }) => id === pointId) ?? notFound();
  const { theme, width } = viewOf(await searchParams);
  const content = sampleContent(brand, "en", undefined);
  const look = { motif: point.motif, letter: brand.charAt(0) };
  return (
    <Shell
      title={`${point.name}: components and sections`}
      back={<Link href={`/studio/library/${point.id}` as Route}>{point.name}</Link>}
    >
      <div className="mb-6">
        <ViewChoice theme={theme} width={width} />
      </div>
      <div className={widths[width]}>
        <section aria-labelledby="components" className="grid gap-4 border-t py-10">
          <h2 id="components" className="text-xl font-semibold">
            Components
          </h2>
          <div className="outline outline-border">
            <ClientTheme base="/studio/library" artifactId={point.id} theme={theme}>
              <ComponentSheet language="en" />
            </ClientTheme>
          </div>
        </section>
        {kinds.map((kind) => (
          <section key={kind} aria-labelledby={kind} className="grid gap-6 border-t py-10">
            <h2 id={kind} className="text-xl font-semibold">
              {sectionNames[kind]}
            </h2>
            {Object.entries(sections[kind] as Record<string, Section>).map(([name, View]) => (
              <div key={name} className="grid min-w-0 gap-2">
                <h3 className="text-muted-foreground">{name}</h3>
                <div className="outline outline-border" inert>
                  <ClientTheme base="/studio/library" artifactId={point.id} theme={theme}>
                    <View {...content[kind]} look={look} />
                  </ClientTheme>
                </div>
              </div>
            ))}
          </section>
        ))}
      </div>
    </Shell>
  );
}
