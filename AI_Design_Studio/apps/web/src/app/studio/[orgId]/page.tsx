import { Field, Input } from "@studio/design-system/components/field";
import type { Metadata, Route } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { ActionForm } from "@/components/action-form";
import { CreateAndList } from "@/components/create-and-list";
import { Shell } from "@/components/shell";
import { api, read } from "@/server/api";

import { createProject } from "../actions";

export const metadata: Metadata = { title: "Projects" };

const day = new Intl.DateTimeFormat("en-GB", { dateStyle: "medium" });

export default async function ProjectsPage({ params }: PageProps<"/studio/[orgId]">) {
  const { orgId } = await params;
  const client = await api();
  const [organizations, projects] = await Promise.all([
    read(client.GET("/v1/organizations")),
    read(
      client.GET("/v1/organizations/{org_id}/projects", { params: { path: { org_id: orgId } } }),
    ),
  ]);
  const organization = organizations.find((o) => o.id === orgId) ?? notFound();
  return (
    <Shell title={organization.name} back={<Link href="/studio">All organizations</Link>}>
      <CreateAndList
        items={projects.map((p) => ({
          id: p.id,
          name: p.name,
          href: `/studio/${orgId}/${p.id}` as Route,
          note: day.format(new Date(p.created_at)),
        }))}
        empty="A project is one website or landing page. Create the first one to write its brief."
        formTitle="New project"
        form={
          <ActionForm
            action={createProject.bind(null, orgId)}
            submit="Create project"
            pending="Creating"
          >
            <Field id="name" label="Name">
              <Input id="name" name="name" required maxLength={120} autoComplete="off" />
            </Field>
          </ActionForm>
        }
      />
    </Shell>
  );
}
