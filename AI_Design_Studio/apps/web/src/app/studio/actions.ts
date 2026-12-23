"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";

import { type ActionState, api, write } from "@/server/api";

// Actions translate forms into API calls. Rules and permissions live in the API.
const text = (form: FormData, name: string) => String(form.get(name) ?? "").trim();

function slugify(name: string): string {
  return name
    .normalize("NFKD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 48)
    .replace(/-+$/, "");
}

export async function createOrganization(_: ActionState, form: FormData): Promise<ActionState> {
  const name = text(form, "name");
  const slug = slugify(name);
  if (slug.length < 3) return { error: "Use a name with at least three letters or numbers" };
  const client = await api();
  const result = await write(client.POST("/v1/organizations", { body: { name, slug } }));
  if (result.error !== undefined) return { error: result.error };
  redirect(`/studio/${result.data.id}`);
}

export async function createProject(
  orgId: string,
  _: ActionState,
  form: FormData,
): Promise<ActionState> {
  const client = await api();
  const result = await write(
    client.POST("/v1/organizations/{org_id}/projects", {
      params: { path: { org_id: orgId } },
      body: { name: text(form, "name") },
    }),
  );
  if (result.error !== undefined) return { error: result.error };
  redirect(`/studio/${orgId}/${result.data.id}`);
}

type ProjectRef = { orgId: string; projectId: string };

export async function startRun(
  { orgId, projectId }: ProjectRef,
  _: ActionState,
  form: FormData,
): Promise<ActionState> {
  const client = await api();
  const result = await write(
    client.POST("/v1/organizations/{org_id}/projects/{project_id}/runs", {
      params: {
        path: { org_id: orgId, project_id: projectId },
        // Rendered with the form, so a double click starts one run.
        header: { "idempotency-key": text(form, "key") },
      },
      body: {
        workflow: "landing_page",
        brief: {
          business_name: text(form, "business_name"),
          description: text(form, "description"),
          goal: text(form, "goal"),
          audience: text(form, "audience"),
          language: text(form, "language"),
        },
      },
    }),
  );
  if (result.error !== undefined) return { error: result.error };
  revalidatePath(`/studio/${orgId}/${projectId}`);
  return {};
}

export async function decide(
  { orgId, projectId, approvalId }: ProjectRef & { approvalId: string },
  decision: "approved" | "rejected",
  _: ActionState,
  form: FormData,
): Promise<ActionState> {
  const client = await api();
  const result = await write(
    client.POST("/v1/organizations/{org_id}/approvals/{approval_id}/decision", {
      params: { path: { org_id: orgId, approval_id: approvalId } },
      body: { decision, comment: text(form, "comment") },
    }),
  );
  if (result.error !== undefined) return { error: result.error };
  revalidatePath(`/studio/${orgId}/${projectId}`);
  return {};
}
