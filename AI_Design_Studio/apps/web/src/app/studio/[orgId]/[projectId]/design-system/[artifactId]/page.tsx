import { Status } from "@studio/design-system/components/status";
import { type Section, type SectionKind, sections } from "@studio/design-system/sections";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { sampleContent } from "@/components/sample-content";
import { sectionNames } from "@/components/section-names";
import { Shell } from "@/components/shell";
import { sourceOf } from "@/components/sources";
import { api, read } from "@/server/api";

import { ClientTheme } from "../../client-theme";
import { ColourRoles } from "../../colour-roles";
import { Part } from "../../parts";
import { ViewChoice, viewOf, widths } from "../../view-choice";
import { TypeAndShape } from "./type-and-shape";

export const metadata: Metadata = { title: "Design system" };

const kinds = Object.keys(sections) as SectionKind[];

/** The design system template with one client's values: what the pages will be made of. */
export default async function DesignSystemPage({
  params,
  searchParams,
}: PageProps<"/studio/[orgId]/[projectId]/design-system/[artifactId]">) {
  const { orgId, projectId, artifactId } = await params;
  const path = { org_id: orgId, project_id: projectId };
  const client = await api();
  const [project, artifacts] = await Promise.all([
    read(client.GET("/v1/organizations/{org_id}/projects/{project_id}", { params: { path } })),
    read(
      client.GET("/v1/organizations/{org_id}/projects/{project_id}/artifacts", {
        params: { path },
      }),
    ),
  ]);
  const direction = artifacts.find((a) => a.id === artifactId);
  if (direction?.kind !== "visual_direction") notFound();
  const copy = sourceOf(direction, artifacts, "page_copy")?.content;

  const base = `/studio/${orgId}/${projectId}` as const;
  const { theme, width } = viewOf(await searchParams);
  const content = sampleContent(project.name, copy?.language ?? "en", copy);
  const { tokens } = direction.content;
  const approved = direction.status === "approved";

  return (
    <Shell title="Design system" back={<Link href={base}>{project.name}</Link>}>
      <p className="mb-10 flex flex-wrap items-baseline gap-3">
        <Status tone={approved ? "success" : "attention"}>
          {approved ? "Approved" : "Not approved"}
        </Status>
        <span>
          The template with the values of visual direction version {direction.version}. They belong
          to this project only.
        </span>
      </p>
      <Part title="Colours, light and dark">
        <ColourRoles tokens={tokens} />
      </Part>
      <div className="border-t py-6">
        <ViewChoice theme={theme} width={width} />
      </div>
      <div className={widths[width]}>
        <div className="outline outline-border">
          <ClientTheme base={base} artifactId={direction.id} theme={theme}>
            <TypeAndShape tokens={tokens} button={content.hero.button!.label} />
          </ClientTheme>
        </div>
      </div>
      <nav aria-label="Sections" className="mt-12 border-t py-6">
        <ul className="flex flex-wrap gap-x-5 gap-y-2">
          {kinds.map((kind) => (
            <li key={kind}>
              <a href={`#${kind}`} className="underline">
                {sectionNames[kind]}
              </a>
            </li>
          ))}
        </ul>
        <p className="mt-4 text-sm text-muted-foreground">
          The opening uses the approved words. The rest says what belongs in each place.
        </p>
      </nav>
      {kinds.map((kind) => (
        <section key={kind} id={kind} aria-labelledby={`${kind}-name`} className="border-t py-8">
          <h2 id={`${kind}-name`} className="mb-6 text-lg font-semibold">
            {sectionNames[kind]}
          </h2>
          <div className="grid gap-8">
            {Object.entries(sections[kind] as Record<string, Section>).map(([name, View]) => (
              <figure key={name} className={widths[width]}>
                <figcaption className="mb-2 text-sm text-muted-foreground capitalize">
                  {name}
                </figcaption>
                <div className="outline outline-border">
                  <ClientTheme base={base} artifactId={direction.id} theme={theme}>
                    <View
                      {...content[kind]}
                      look={{ motif: tokens.motif, letter: project.name.charAt(0) }}
                    />
                  </ClientTheme>
                </div>
              </figure>
            ))}
          </div>
        </section>
      ))}
    </Shell>
  );
}
