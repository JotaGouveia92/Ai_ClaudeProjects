-- Material a client supplies, and which approved versions each deliverable was made from
-- (docs/adr/0011). Both tables only grow: nothing in them is changed or removed.

create table studio.project_materials (
  id uuid primary key default gen_random_uuid(),
  organization_id uuid not null,
  project_id uuid not null,
  source_label text not null
    check (btrim(source_label, E' \t\r\n') <> '' and char_length(source_label) <= 120),
  content text not null check (btrim(content, E' \t\r\n') <> '' and char_length(content) <= 8000),
  created_by uuid not null,
  created_at timestamptz not null default now(),
  foreign key (organization_id, project_id)
    references studio.projects (organization_id, id) on delete restrict
);
create index project_materials_project
  on studio.project_materials (organization_id, project_id, created_at, id);

create table studio.artifact_sources (
  organization_id uuid not null,
  project_id uuid not null,
  artifact_id uuid not null,
  source_artifact_id uuid not null check (source_artifact_id <> artifact_id),
  created_at timestamptz not null default now(),
  primary key (artifact_id, source_artifact_id),
  foreign key (organization_id, project_id, artifact_id)
    references studio.artifacts (organization_id, project_id, id) on delete restrict,
  foreign key (organization_id, project_id, source_artifact_id)
    references studio.artifacts (organization_id, project_id, id) on delete restrict
);
create index artifact_sources_source on studio.artifact_sources (source_artifact_id);

-- No stage starts without the previous approval ------------------------------------------------

create function studio.guard_artifact_source() returns trigger
language plpgsql security definer set search_path = ''
as $$
begin
  if not exists (
    select from studio.artifacts a
    where a.id = new.source_artifact_id and a.organization_id = new.organization_id
      and a.status = 'approved'
  ) then
    raise check_violation using
      message = 'a deliverable can only be made from approved work',
      constraint = 'artifact_source_is_approved';
  end if;
  return new;
end $$;
create trigger guard_artifact_source before insert on studio.artifact_sources
  for each row execute function studio.guard_artifact_source();

-- Checked when the transaction ends, because the sources are stored after the deliverable.
create function studio.check_artifact_sources() returns trigger
language plpgsql security definer set search_path = ''
as $$
declare
  needed text[] := case new.kind
    when 'research_dossier' then array['creative_brief']
    when 'ux_strategy' then array['creative_brief', 'research_dossier']
    else array[]::text[] end;
begin
  if exists (
    select from unnest(needed) as n (kind) where not exists (
      select from studio.artifact_sources s
      join studio.artifacts a on a.id = s.source_artifact_id
      where s.artifact_id = new.id and a.kind = n.kind
    )
  ) then
    raise check_violation using
      message = 'this deliverable needs the approved work it was made from',
      constraint = 'artifact_has_its_sources';
  end if;
  return null;
end $$;
-- A row put back from a backup arrives already decided, and its sources are put back after it.
create constraint trigger check_artifact_sources after insert on studio.artifacts
  deferrable initially deferred for each row when (new.status = 'draft')
  execute function studio.check_artifact_sources();

-- A restored version was made from the same approved work as the version it copies.
create function studio.copy_sources_on_restore() returns trigger
language plpgsql security definer set search_path = ''
as $$
begin
  insert into studio.artifact_sources (organization_id, project_id, artifact_id, source_artifact_id)
  select s.organization_id, s.project_id, new.artifact_id, s.source_artifact_id
  from studio.artifact_sources s where s.artifact_id = new.source_artifact_id;
  return null;
end $$;
create trigger copy_sources_on_restore after insert on studio.artifact_recoveries
  for each row when (new.method = 'restored_version')
  execute function studio.copy_sources_on_restore();

-- Protection for every role --------------------------------------------------------------------

do $$
declare t text;
begin
  foreach t in array array['project_materials', 'artifact_sources'] loop
    execute format('create trigger append_only before update or delete on studio.%I'
                   ' for each row execute function studio.append_only()', t);
    execute format('create trigger block_truncate before truncate on studio.%I'
                   ' for each statement execute function studio.block_truncate()', t);
    execute format('alter table studio.%I enable always trigger append_only', t);
    execute format('alter table studio.%I enable always trigger block_truncate', t);
    execute format('alter table studio.%I enable row level security', t);
    execute format('create policy api_read on studio.%I for select to studio_api'
                   ' using (studio.can_read(organization_id))', t);
    execute format('create policy worker_read on studio.%I for select to studio_worker'
                   ' using (organization_id = studio.current_org_id())', t);
  end loop;
end $$;

-- Privileges -----------------------------------------------------------------------------------

grant select on studio.project_materials, studio.artifact_sources to studio_api, studio_worker;

grant insert (organization_id, project_id, source_label, content, created_by)
  on studio.project_materials to studio_api;
create policy api_insert on studio.project_materials for insert to studio_api
  with check (studio.can_write(organization_id) and created_by = studio.current_user_id());

grant insert (organization_id, project_id, artifact_id, source_artifact_id)
  on studio.artifact_sources to studio_worker;
create policy worker_insert on studio.artifact_sources for insert to studio_worker
  with check (organization_id = studio.current_org_id());

revoke execute on function studio.guard_artifact_source(), studio.check_artifact_sources(),
  studio.copy_sources_on_restore() from public;
