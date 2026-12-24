import { Status } from "@studio/design-system/components/status";
import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { ClientPage } from "@/components/client-page";
import { Shell } from "@/components/shell";
import { sourceOf } from "@/components/sources";
import { api, read } from "@/server/api";

import { ClientTheme } from "../../client-theme";
import { ViewChoice, viewOf, widths } from "../../view-choice";

export const metadata: Metadata = { title: "Page preview" };

const states = {
  approved: ["success", "Approved"],
  draft: ["attention", "Not approved"],
  rejected: ["neutral", "Changes requested"],
} as const;

/** One version of the page, in the client's own look. The frame's width decides the layout. */
export default async function PreviewPage({
  params,
  searchParams,
}: PageProps<"/studio/[orgId]/[projectId]/preview/[artifactId]">) {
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
  const artifact = artifacts.find((a) => a.id === artifactId);
  if (artifact?.kind !== "page_layout") notFound();
  const strategy = sourceOf(artifact, artifacts, "ux_strategy")?.content;
  const copy = sourceOf(artifact, artifacts, "page_copy")?.content;
  const direction = sourceOf(artifact, artifacts, "visual_direction");
  if (!strategy || !copy || !direction) notFound();

  const base = `/studio/${orgId}/${projectId}` as const;
  const { theme, width } = viewOf(await searchParams);
  const [tone, label] = states[artifact.status];
  return (
    <Shell title="Page preview" back={<Link href={base}>{project.name}</Link>}>
      <p className="mb-6 flex flex-wrap items-baseline gap-3">
        <Status tone={tone}>{label}</Status>
        <span>Page layout version {artifact.version}.</span>
      </p>
      <div className="mb-6">
        <ViewChoice theme={theme} width={width} />
      </div>
      <div className={widths[width]}>
        <div className="outline outline-border">
          <ClientTheme base={base} artifactId={direction.id} theme={theme}>
            <ClientPage
              id={artifact.id}
              {...{ layout: artifact.content, copy, strategy }}
              motif={direction.content.tokens.motif}
            />
          </ClientTheme>
        </div>
      </div>
    </Shell>
  );
}
