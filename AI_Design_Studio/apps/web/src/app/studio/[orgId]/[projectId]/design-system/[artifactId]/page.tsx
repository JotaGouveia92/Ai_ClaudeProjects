import { Button } from "@studio/design-system/components/button";
import { Status } from "@studio/design-system/components/status";
import { type Section, type SectionKind, sections } from "@studio/design-system/sections";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { sampleContent } from "@/components/sample-content";
import { Shell } from "@/components/shell";
import { api, read } from "@/server/api";

import { ClientTheme } from "../../client-theme";
import { ColourRoles } from "../../colour-roles";
import { Part } from "../../parts";
import { TypeAndShape } from "./type-and-shape";

export const metadata: Metadata = { title: "Design system" };

const names: Record<SectionKind, string> = {
  header: "Header with menu",
  hero: "Opening",
  offer: "What is offered",
  steps: "How it works",
  about: "About",
  proof: "Testimonials",
  gallery: "Gallery",
  pricing: "Prices",
  questions: "Questions and answers",
  contact: "Contact",
  footer: "Footer",
};
const kinds = Object.keys(sections) as SectionKind[];

const widths = { phone: "max-w-phone", tablet: "max-w-tablet", desktop: "" } as const;
const themes = { light: "Light", dark: "Dark" } as const;
const widthNames = { phone: "Phone", tablet: "Tablet", desktop: "Desktop" } as const;

const pick = <K extends string>(options: Record<K, string>, value: unknown, fallback: K): K =>
  typeof value === "string" && Object.hasOwn(options, value) ? (value as K) : fallback;

type ChoiceProps<K extends string> = {
  label: string;
  options: Record<K, string>;
  current: K;
  href: (option: K) => { query: { theme: string; width: string } };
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

/** The design system template with one client's values: what the pages will be made of. */
export default async function DesignSystemPage({
  params,
  searchParams,
}: PageProps<"/studio/[orgId]/[projectId]/design-system/[artifactId]">) {
  const { orgId, projectId, artifactId } = await params;
  const query = await searchParams;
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
  const ids = direction.sources.map((source) => source.artifact_id);
  const source = artifacts.find((a) => a.kind === "page_copy" && ids.includes(a.id));
  const copy = source?.kind === "page_copy" ? source.content : undefined;

  const base = `/studio/${orgId}/${projectId}` as const;
  const theme = pick(themes, query.theme, "light");
  const width = pick(widths, query.width, "desktop");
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
      <div className="flex flex-wrap items-center justify-between gap-3 border-t py-6">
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
                {names[kind]}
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
            {names[kind]}
          </h2>
          <div className="grid gap-8">
            {Object.entries(sections[kind] as Record<string, Section>).map(([name, View]) => (
              <figure key={name} className={widths[width]}>
                <figcaption className="mb-2 text-sm text-muted-foreground capitalize">
                  {name}
                </figcaption>
                <div className="outline outline-border">
                  <ClientTheme base={base} artifactId={direction.id} theme={theme}>
                    <View {...content[kind]} />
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
