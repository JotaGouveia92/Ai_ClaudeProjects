import { Status } from "@studio/design-system/components/status";
import type { Metadata } from "next";
import Link from "next/link";

import { RefreshWhileActive } from "@/components/refresh-while-active";
import { Shell } from "@/components/shell";
import { projectView } from "@/components/project-view";
import { describeRun } from "@/components/run-status";
import { stageOf } from "@/components/stages";
import { api, read } from "@/server/api";

import { BriefForm } from "./brief-form";
import { DecisionForms } from "./decision-forms";
import { Deliverable, FoldedDeliverable } from "./deliverable";
import { Materials } from "./materials";
import { StageBar } from "./stage-bar";

export const metadata: Metadata = { title: "Project" };

export default async function ProjectPage({ params }: PageProps<"/studio/[orgId]/[projectId]">) {
  const { orgId, projectId } = await params;
  const path = { org_id: orgId, project_id: projectId };
  const client = await api();
  const [project, runs, artifacts, approvals, materials] = await Promise.all([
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
    read(
      client.GET("/v1/organizations/{org_id}/projects/{project_id}/materials", {
        params: { path },
      }),
    ),
  ]);
  const base = `/studio/${orgId}/${projectId}` as const;
  const view = projectView(runs, artifacts, approvals);

  return (
    <Shell title={project.name} back={<Link href={`/studio/${orgId}`}>All projects</Link>}>
      <RefreshWhileActive active={view.working} />
      <StageBar stages={view.stages} />
      {view.statuses.map(({ run, stage }) => {
        const status = describeRun(run, stage);
        return (
          <p key={run.id} role="status" className="mb-10 flex flex-wrap items-baseline gap-3">
            <Status tone={status.tone}>{status.label}</Status>
            <span>{status.next}</span>
          </p>
        );
      })}
      {view.reviews.map(({ artifact, approvalId }) => (
        <div key={approvalId} className="mb-10">
          <Deliverable artifact={artifact} all={artifacts} base={base} />
          <DecisionForms
            refs={{ orgId, projectId, approvalId }}
            label={`${stageOf(artifact.kind).name} version ${artifact.version}`}
          />
        </div>
      ))}
      {view.references.map((artifact, index) => (
        <FoldedDeliverable
          key={artifact.id}
          artifact={artifact}
          all={artifacts}
          base={base}
          open={view.reviews.length === 0 && index === view.references.length - 1}
        />
      ))}
      {view.canStart ? (
        <BriefForm refs={{ orgId, projectId }} idempotencyKey={crypto.randomUUID()} />
      ) : null}
      <Materials refs={{ orgId, projectId }} materials={materials} canAdd={view.canAddMaterial} />
    </Shell>
  );
}
