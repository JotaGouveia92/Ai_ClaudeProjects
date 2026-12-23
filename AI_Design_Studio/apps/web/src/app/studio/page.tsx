import { Field, Input } from "@studio/design-system/components/field";
import type { Metadata, Route } from "next";

import { ActionForm } from "@/components/action-form";
import { CreateAndList } from "@/components/create-and-list";
import { Shell } from "@/components/shell";
import { api, read } from "@/server/api";

import { createOrganization } from "./actions";

export const metadata: Metadata = { title: "Organizations" };

export default async function OrganizationsPage() {
  const client = await api();
  const organizations = await read(client.GET("/v1/organizations"));
  return (
    <Shell title="Your organizations">
      <CreateAndList
        items={organizations.map((o) => ({
          id: o.id,
          name: o.name,
          href: `/studio/${o.id}` as Route,
          note: o.role,
        }))}
        empty="Create an organization to hold your projects. Nobody outside it can see them."
        formTitle="New organization"
        form={
          <ActionForm action={createOrganization} submit="Create organization" pending="Creating">
            <Field id="name" label="Name">
              <Input id="name" name="name" required maxLength={120} autoComplete="organization" />
            </Field>
          </ActionForm>
        }
      />
    </Shell>
  );
}
