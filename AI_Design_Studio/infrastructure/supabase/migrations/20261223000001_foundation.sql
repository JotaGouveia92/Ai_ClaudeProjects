-- Tenancy, runs, versioned deliverables and approval gates.
--
-- Isolation model (docs/adr/0003):
--   * Everything lives in the `studio` schema, which the Supabase Data API does not expose.
--     `anon` and `authenticated` get no privileges here, so a leaked publishable key reads nothing.
--   * The API connects as `studio_api`, the worker as `studio_worker`. Neither can bypass RLS.
--   * Each transaction sets app.user_id (API) or app.org_id (worker). Unset means no rows.
--   * Composite foreign keys carry organization_id, so a row cannot point into another tenant.

do $$ begin
  if not exists (select from pg_roles where rolname = 'studio_api') then
    create role studio_api nologin nosuperuser nobypassrls;
  end if;
  if not exists (select from pg_roles where rolname = 'studio_worker') then
    create role studio_worker nologin nosuperuser nobypassrls;
  end if;
end $$;

create schema studio;
revoke all on schema studio from public;
grant usage on schema studio to studio_api, studio_worker;
alter default privileges in schema studio revoke execute on functions from public;

-- LangGraph owns its checkpoint tables here. Only the worker can reach them.
create schema langgraph;
revoke all on schema langgraph from public;
grant usage, create on schema langgraph to studio_worker;

create type studio.member_role as enum ('owner', 'admin', 'editor', 'viewer');
create type studio.run_status as enum
  ('queued', 'running', 'awaiting_approval', 'succeeded', 'failed');
create type studio.artifact_status as enum ('draft', 'approved', 'rejected');
create type studio.approval_status as enum ('pending', 'approved', 'rejected');

-- Tables ---------------------------------------------------------------------------------------

create table studio.organizations (
  id uuid primary key default gen_random_uuid(),
  name text not null check (char_length(name) between 1 and 120),
  slug text not null unique check (slug ~ '^[a-z0-9]+(-[a-z0-9]+)*$' and char_length(slug) between 3 and 48),
  monthly_token_limit bigint not null default 2000000 check (monthly_token_limit >= 0),
  max_active_runs int not null default 3 check (max_active_runs >= 0),
  created_at timestamptz not null default now()
);

create table studio.memberships (
  organization_id uuid not null references studio.organizations (id) on delete cascade,
  user_id uuid not null references auth.users (id) on delete cascade,
  role studio.member_role not null,
  created_at timestamptz not null default now(),
  primary key (organization_id, user_id)
);
create index memberships_user on studio.memberships (user_id);

create table studio.projects (
  id uuid primary key default gen_random_uuid(),
  organization_id uuid not null references studio.organizations (id) on delete restrict,
  name text not null check (char_length(name) between 1 and 120),
  created_by uuid not null,
  created_at timestamptz not null default now(),
  unique (organization_id, id)
);

create table studio.workflow_runs (
  id uuid primary key default gen_random_uuid(),
  organization_id uuid not null,
  project_id uuid not null,
  workflow text not null,
  status studio.run_status not null default 'queued',
  brief jsonb not null,
  idempotency_key text not null check (char_length(idempotency_key) between 8 and 128),
  error_code text,
  attempts int not null default 0,
  available_at timestamptz not null default now(),
  claimed_by text,
  lease_expires_at timestamptz,
  traceparent text,
  created_by uuid not null,
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (organization_id, id),
  unique (organization_id, project_id, id),
  unique (organization_id, idempotency_key),
  foreign key (organization_id, project_id)
    references studio.projects (organization_id, id) on delete restrict
);
create index workflow_runs_project on studio.workflow_runs (organization_id, project_id, created_at desc);
create index workflow_runs_claimable on studio.workflow_runs (available_at)
  where status in ('queued', 'running');

create table studio.artifacts (
  id uuid primary key default gen_random_uuid(),
  organization_id uuid not null,
  project_id uuid not null,
  run_id uuid not null,
  kind text not null,
  version int not null check (version >= 1),
  -- Names the workflow step that produced it, so a retried step finds its earlier result.
  step_key text not null,
  status studio.artifact_status not null default 'draft',
  content jsonb not null,
  model text not null,
  prompt_ref text not null,
  created_at timestamptz not null default now(),
  unique (organization_id, project_id, kind, version),
  unique (organization_id, run_id, id),
  unique (run_id, step_key),
  foreign key (organization_id, project_id, run_id)
    references studio.workflow_runs (organization_id, project_id, id) on delete restrict
);

create table studio.approvals (
  id uuid primary key default gen_random_uuid(),
  organization_id uuid not null,
  run_id uuid not null,
  artifact_id uuid not null unique,
  status studio.approval_status not null default 'pending',
  comment text check (char_length(comment) <= 2000),
  decided_by uuid,
  decided_at timestamptz,
  created_at timestamptz not null default now(),
  check ((status = 'pending') = (decided_by is null and decided_at is null)),
  foreign key (organization_id, run_id, artifact_id)
    references studio.artifacts (organization_id, run_id, id) on delete restrict
);
create index approvals_run on studio.approvals (organization_id, run_id);

create table studio.run_events (
  id bigint generated always as identity primary key,
  organization_id uuid not null,
  run_id uuid not null,
  type text not null,
  detail jsonb not null default '{}',
  actor_id uuid,
  created_at timestamptz not null default now(),
  foreign key (organization_id, run_id)
    references studio.workflow_runs (organization_id, id) on delete restrict
);
create index run_events_run on studio.run_events (organization_id, run_id, id);

create table studio.llm_usage (
  id bigint generated always as identity primary key,
  organization_id uuid not null,
  run_id uuid not null,
  agent text not null,
  model text not null,
  prompt_ref text not null,
  stop_reason text,
  input_tokens bigint not null,
  output_tokens bigint not null,
  cache_read_tokens bigint not null,
  cache_write_tokens bigint not null,
  duration_ms int not null,
  created_at timestamptz not null default now(),
  foreign key (organization_id, run_id)
    references studio.workflow_runs (organization_id, id) on delete restrict
);
create index llm_usage_month on studio.llm_usage (organization_id, created_at);

-- Request context --------------------------------------------------------------------------------

create function studio.current_user_id() returns uuid
language sql stable set search_path = ''
as $$ select nullif(current_setting('app.user_id', true), '')::uuid $$;

create function studio.current_org_id() returns uuid
language sql stable set search_path = ''
as $$ select nullif(current_setting('app.org_id', true), '')::uuid $$;

-- Security definer, so policies on memberships do not recurse into themselves.
create function studio.has_role(org uuid, allowed studio.member_role[]) returns boolean
language sql stable security definer set search_path = ''
as $$
  select exists (
    select from studio.memberships m
    where m.organization_id = org
      and m.user_id = studio.current_user_id()
      and m.role = any (allowed)
  )
$$;

create function studio.can_read(org uuid) returns boolean
language sql stable set search_path = ''
as $$ select studio.has_role(org, array['owner','admin','editor','viewer']::studio.member_role[]) $$;

create function studio.can_write(org uuid) returns boolean
language sql stable set search_path = ''
as $$ select studio.has_role(org, array['owner','admin','editor']::studio.member_role[]) $$;

-- The creator becomes owner in the same statement, so no organization is ever left ownerless.
create function studio.create_organization(org_name text, org_slug text) returns uuid
language plpgsql security definer set search_path = ''
as $$
declare new_id uuid;
begin
  if studio.current_user_id() is null then
    raise insufficient_privilege using message = 'app.user_id is not set';
  end if;
  insert into studio.organizations (name, slug) values (org_name, org_slug) returning id into new_id;
  insert into studio.memberships (organization_id, user_id, role)
    values (new_id, studio.current_user_id(), 'owner');
  return new_id;
end $$;

-- The only cross-tenant operation the worker has. It returns ids, never content.
create function studio.claim_next_run(worker text, lease_seconds int, max_attempts int)
returns table (run_id uuid, organization_id uuid)
language plpgsql security definer set search_path = ''
as $$
begin
  with dead as (
    update studio.workflow_runs r
    set status = 'failed', error_code = 'worker_lost', claimed_by = null,
        lease_expires_at = null, updated_at = now()
    where r.status = 'running' and r.lease_expires_at < now() and r.attempts >= max_attempts
    returning r.id, r.organization_id
  )
  insert into studio.run_events (organization_id, run_id, type, detail)
  select d.organization_id, d.id, 'run.failed', '{"error_code": "worker_lost"}' from dead d;

  return query
  update studio.workflow_runs r
  set status = 'running', claimed_by = worker, attempts = r.attempts + 1,
      lease_expires_at = now() + make_interval(secs => lease_seconds), updated_at = now()
  where r.id = (
    select c.id from studio.workflow_runs c
    where (c.status = 'queued' and c.available_at <= now())
       or (c.status = 'running' and c.lease_expires_at < now())
    order by c.available_at
    for update skip locked
    limit 1
  )
  returning r.id, r.organization_id;
end $$;

-- Immutability: enforced for every role, including the table owner -----------------------------

create function studio.guard_artifact() returns trigger
language plpgsql set search_path = ''
as $$
begin
  if tg_op = 'DELETE' then
    raise restrict_violation using message = 'artifacts are never deleted';
  end if;
  if old.status <> 'draft' then
    raise restrict_violation using message = 'a decided artifact cannot change';
  end if;
  if (to_jsonb(new) - 'status') is distinct from (to_jsonb(old) - 'status') then
    raise restrict_violation using message = 'artifact content is immutable, create a new version';
  end if;
  return new;
end $$;
create trigger guard_artifact before update or delete on studio.artifacts
  for each row execute function studio.guard_artifact();

create function studio.guard_approval() returns trigger
language plpgsql set search_path = ''
as $$
begin
  if tg_op = 'DELETE' or old.status <> 'pending' then
    raise restrict_violation using message = 'an approval decision is final';
  end if;
  return new;
end $$;
create trigger guard_approval before update or delete on studio.approvals
  for each row execute function studio.guard_approval();

create function studio.append_only() returns trigger
language plpgsql set search_path = ''
as $$ begin raise restrict_violation using message = 'this table is append-only'; end $$;
create trigger append_only before update or delete on studio.run_events
  for each row execute function studio.append_only();
create trigger append_only before update or delete on studio.llm_usage
  for each row execute function studio.append_only();

-- Privileges: columns not listed here cannot be written, even where a policy matches ------------

grant select on all tables in schema studio to studio_api;
grant insert (organization_id, name, created_by) on studio.projects to studio_api;
grant insert (organization_id, project_id, workflow, brief, idempotency_key, traceparent, created_by)
  on studio.workflow_runs to studio_api;
grant update (status, attempts, available_at, updated_at) on studio.workflow_runs to studio_api;
grant update (status) on studio.artifacts to studio_api;
grant update (status, comment, decided_by, decided_at) on studio.approvals to studio_api;
grant insert (organization_id, run_id, type, detail, actor_id) on studio.run_events to studio_api;

grant select on studio.organizations, studio.workflow_runs, studio.artifacts,
  studio.approvals, studio.llm_usage to studio_worker;
grant update (status, error_code, attempts, available_at, claimed_by, lease_expires_at, updated_at)
  on studio.workflow_runs to studio_worker;
grant insert on studio.artifacts, studio.llm_usage to studio_worker;
grant insert (organization_id, run_id, artifact_id) on studio.approvals to studio_worker;
grant insert (organization_id, run_id, type, detail) on studio.run_events to studio_worker;

revoke execute on all functions in schema studio from public;
grant execute on function studio.current_user_id(), studio.current_org_id(),
  studio.has_role(uuid, studio.member_role[]), studio.can_read(uuid), studio.can_write(uuid)
  to studio_api, studio_worker;
grant execute on function studio.create_organization(text, text) to studio_api;
grant execute on function studio.claim_next_run(text, int, int) to studio_worker;

-- Row level security -----------------------------------------------------------------------------

do $$
declare t text;
begin
  foreach t in array array['organizations','memberships','projects','workflow_runs',
                           'artifacts','approvals','run_events','llm_usage'] loop
    execute format('alter table studio.%I enable row level security', t);
  end loop;
end $$;

create policy api_read on studio.organizations for select to studio_api using (studio.can_read(id));
create policy api_read on studio.memberships for select to studio_api using (studio.can_read(organization_id));
create policy api_read on studio.projects for select to studio_api using (studio.can_read(organization_id));
create policy api_read on studio.workflow_runs for select to studio_api using (studio.can_read(organization_id));
create policy api_read on studio.artifacts for select to studio_api using (studio.can_read(organization_id));
create policy api_read on studio.approvals for select to studio_api using (studio.can_read(organization_id));
create policy api_read on studio.run_events for select to studio_api using (studio.can_read(organization_id));
create policy api_read on studio.llm_usage for select to studio_api using (studio.can_read(organization_id));

create policy api_insert on studio.projects for insert to studio_api
  with check (studio.can_write(organization_id) and created_by = studio.current_user_id());
create policy api_insert on studio.workflow_runs for insert to studio_api
  with check (studio.can_write(organization_id) and created_by = studio.current_user_id());
create policy api_insert on studio.run_events for insert to studio_api
  with check (studio.can_write(organization_id) and actor_id = studio.current_user_id());
create policy api_update on studio.workflow_runs for update to studio_api
  using (studio.can_write(organization_id)) with check (status = 'queued');
create policy api_update on studio.artifacts for update to studio_api
  using (studio.can_write(organization_id)) with check (status in ('approved', 'rejected'));
create policy api_update on studio.approvals for update to studio_api
  using (studio.can_write(organization_id)) with check (decided_by = studio.current_user_id());

create policy worker_read on studio.organizations for select to studio_worker
  using (id = studio.current_org_id());
create policy worker_all on studio.workflow_runs for all to studio_worker
  using (organization_id = studio.current_org_id()) with check (organization_id = studio.current_org_id());
create policy worker_all on studio.artifacts for all to studio_worker
  using (organization_id = studio.current_org_id()) with check (organization_id = studio.current_org_id());
create policy worker_all on studio.approvals for all to studio_worker
  using (organization_id = studio.current_org_id()) with check (organization_id = studio.current_org_id());
create policy worker_all on studio.llm_usage for all to studio_worker
  using (organization_id = studio.current_org_id()) with check (organization_id = studio.current_org_id());
create policy worker_insert on studio.run_events for insert to studio_worker
  with check (organization_id = studio.current_org_id());
