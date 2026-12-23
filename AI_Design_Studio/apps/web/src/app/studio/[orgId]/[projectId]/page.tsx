import { Status } from "@studio/design-system/components/status";
import type { Metadata } from "next";
import Link from "next/link";

import { RefreshWhileActive } from "@/components/refresh-while-active";
import { Shell } from "@/components/shell";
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
  const [project, runs, artifacts] = await Promise.all([
    read(client.GET("/v1/organizations/{org_id}/projects/{project_id}", { params: { path } })),
    read(client.GET("/v1/organizations/{org_id}/projects/{project_id}/runs", { params: { path } })),
    read(
      client.GET("/v1/organizations/{org_id}/projects/{project_id}/artifacts", {
        params: { path },
      }),
    ),
  ]);
  const run = runs[0];
  const brief = artifacts[0];
  const approvals =
    run?.status === "awaiting_approval"
      ? await read(
          client.GET("/v1/organizations/{org_id}/runs/{run_id}/approvals", {
            params: { path: { org_id: orgId, run_id: run.id } },
          }),
        )
      : [];
  const pending = approvals.find((a) => a.status === "pending");
  const status = run ? describeRun(run) : undefined;
  const working = run?.status === "queued" || run?.status === "running";

  return (
    <Shell title={project.name} back={<Link href={`/studio/${orgId}`}>All projects</Link>}>
      <RefreshWhileActive active={working} />
      {status ? (
        <p role="status" className="mb-10 flex flex-wrap items-baseline gap-3">
          <Status tone={status.tone}>{status.label}</Status>
          <span>{status.next}</span>
        </p>
      ) : null}
      {brief ? <BriefReview artifact={brief} /> : null}
      {pending ? <DecisionForms refs={{ orgId, projectId, approvalId: pending.id }} /> : null}
      {!run || run.status === "failed" ? (
        <BriefForm refs={{ orgId, projectId }} idempotencyKey={crypto.randomUUID()} />
      ) : null}
    </Shell>
  );
}
