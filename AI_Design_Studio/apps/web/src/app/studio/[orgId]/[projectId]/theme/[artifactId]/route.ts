import { themeCss } from "@studio/design-system/theme";
import { notFound } from "next/navigation";

import { api, read } from "@/server/api";

type Params = { params: Promise<{ orgId: string; projectId: string; artifactId: string }> };

/**
 * One version's approved values as a stylesheet. A file of our own passes the content security
 * policy, which blocks inline styles, and only members of the organization can read it.
 */
export async function GET(_: Request, { params }: Params): Promise<Response> {
  const { orgId, projectId, artifactId } = await params;
  const client = await api();
  const artifacts = await read(
    client.GET("/v1/organizations/{org_id}/projects/{project_id}/artifacts", {
      params: { path: { org_id: orgId, project_id: projectId } },
    }),
  );
  const direction = artifacts.find((a) => a.id === artifactId);
  if (direction?.kind !== "visual_direction") notFound();
  return new Response(themeCss(direction.id, direction.content.tokens), {
    headers: { "Content-Type": "text/css; charset=utf-8" },
  });
}
