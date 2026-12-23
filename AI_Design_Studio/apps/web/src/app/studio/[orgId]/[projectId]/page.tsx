import { Status } from "@studio/design-system/components/status";
import type { Metadata } from "next";
import Link from "next/link";

import { RefreshWhileActive } from "@/components/refresh-while-active";
import { Shell } from "@/components/shell";
import { projectView } from "@/components/project-view";
import { describeRun } from "@/components/run-status";
import { api, read } from "@/server/api";

import { BriefForm } from "./brief-form";
import { BriefReview } from "./brief-review";
import { DecisionForms } from "./decision-forms";

export const metadata: Metadata = { title: "Project" };

export default async function ProjectPage({ params }: PageProps<"/studio/[orgId]/[projectId]">) {
  const { orgId, projectId } = await params;
  const path = { org_id: orgId, project_id: projectId };
  const client = await api();
  const [project, runs, artifacts, approvals] = await Promise.all([
    read(client.GET("/v1/organizations/{org_id}/projects/{project_id}", { params: { path } })),
    read(client.GET("/v1/organizations/{org_id}/projects/{project_id}/runs", { params: { path } })),
    read(
      client.GET("/v1/organizations/{org_id}/projects/{project_id}/artifacts", {
        params: { path },
      }),
    ),
    read(
      client.GET("/v1/organizations/{org_id}/projects/{project_id}/approvals", {
        params: { path },
      }),
    ),
  ]);
  const view = projectView(runs, artifacts, approvals);

  return (
    <Shell title={project.name} back={<Link href={`/studio/${orgId}`}>All projects</Link>}>
      <RefreshWhileActive active={view.working} />
      {view.statuses.map((run) => {
        const status = describeRun(run);
        return (
          <p key={run.id} role="status" className="mb-10 flex flex-wrap items-baseline gap-3">
            <Status tone={status.tone}>{status.label}</Status>
            <span>{status.next}</span>
          </p>
        );
      })}
      {view.reviews.map(({ artifact, approvalId }) => (
        <div key={approvalId} className="mb-10">
          <BriefReview artifact={artifact} />
          <DecisionForms refs={{ orgId, projectId, approvalId }} version={artifact.version} />
        </div>
      ))}
      {view.reference ? <BriefReview artifact={view.reference} /> : null}
      {view.canStart ? (
        <BriefForm refs={{ orgId, projectId }} idempotencyKey={crypto.randomUUID()} />
      ) : null}
    </Shell>
  );
}
