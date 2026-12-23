-- Approved work and the decisions behind it (docs/adr/0007).
--
--   * An artifact is decided only by recording a decision on its approval. No role can set the
--     artifact's status on its own, and the database stamps who decided and when.
--   * Approved work cannot be changed, deleted or truncated.
--   * Recovery adds a row. It never rewrites one, and it always leaves an audit record.
--
-- The new constraints check existing rows too, so this migration stops if any of them is invalid.

-- Decisions ------------------------------------------------------------------------------------

do $$
declare old_check text;
begin
  select conname into strict old_check from pg_constraint
  where conrelid = 'studio.approvals'::regclass and contype = 'c'
    and pg_get_constraintdef(oid) like '%decided_by%';
  execute format('alter table studio.approvals drop constraint %I', old_check);
end $$;

alter table studio.approvals
  add constraint approval_decision_is_complete check (
    (status = 'pending' and decided_by is null and decided_at is null and comment is null)
    or (status <> 'pending' and decided_by is not null and decided_at is not null)
  ),
  add constraint approval_rejection_has_reason check (
    status <> 'rejected' or coalesce(btrim(comment, E' \t\r\n'), '') <> ''
  );

create or replace function studio.guard_approval() returns trigger
language plpgsql set search_path = ''
as $$
begin
  if tg_op = 'DELETE' or old.status <> 'pending' then
    raise restrict_violation using message = 'an approval decision is final';
  end if;
  if (new.id, new.organization_id, new.run_id, new.artifact_id, new.created_at)
     is distinct from (old.id, old.organization_id, old.run_id, old.artifact_id, old.created_at) then
    raise restrict_violation using message = 'an approval cannot move to another deliverable';
  end if;
  if new.status = 'pending' then
    raise check_violation using message = 'a decision must be approved or rejected';
  end if;
  if studio.current_user_id() is null then
    raise check_violation using message = 'a decision needs a responsible user';
  end if;
  -- Stamped here, so a caller cannot decide in someone else's name or at another time.
  new.decided_by := studio.current_user_id();
  new.decided_at := now();
  return new;
end $$;

-- Security definer, because no service role may write an artifact's status.
create function studio.apply_decision() returns trigger
language plpgsql security definer set search_path = ''
as $$
begin
  update studio.artifacts set status = new.status::text::studio.artifact_status
  where id = new.artifact_id;
  return null;
end $$;
create trigger apply_decision after update on studio.approvals
  for each row execute function studio.apply_decision();

-- Checked when the transaction ends, for every role: the two tables must tell the same story.
create function studio.check_decision() returns trigger
language plpgsql security definer set search_path = ''
as $$
declare
  target uuid := case tg_table_name when 'artifacts' then to_jsonb(new) ->> 'id'
                                    else to_jsonb(new) ->> 'artifact_id' end;
begin
  if exists (
    select from studio.artifacts a left join studio.approvals p on p.artifact_id = a.id
    where a.id = target
      and case a.status when 'draft' then 'pending' else a.status::text end
          <> coalesce(p.status::text, 'pending')
  ) then
    raise check_violation using
      message = 'a deliverable and its recorded decision must match',
      constraint = 'artifact_status_matches_decision';
  end if;
  return null;
end $$;
create constraint trigger check_decision after insert or update on studio.artifacts
  deferrable initially deferred for each row execute function studio.check_decision();
create constraint trigger check_decision after insert or update on studio.approvals
  deferrable initially deferred for each row execute function studio.check_decision();

do $$ begin
  if exists (
    select from studio.artifacts a left join studio.approvals p on p.artifact_id = a.id
    where case a.status when 'draft' then 'pending' else a.status::text end
          <> coalesce(p.status::text, 'pending')
  ) then
    raise check_violation using message =
      'some deliverables do not match a recorded decision: resolve them before migrating';
  end if;
end $$;

-- Recovery audit -------------------------------------------------------------------------------

alter table studio.artifacts add unique (organization_id, project_id, id);

create table studio.artifact_recoveries (
  id uuid primary key default gen_random_uuid(),
  organization_id uuid not null,
  project_id uuid not null,
  method text not null check (method in ('restored_version', 'reinstated_from_backup')),
  -- The approved version that was copied. Empty when a lost row came back from a backup.
  source_artifact_id uuid,
  artifact_id uuid not null,
  reason text not null
    check (btrim(reason, E' \t\r\n') <> '' and char_length(reason) <= 2000),
  -- A signed-in person, or the named operator who ran the backup procedure. Never neither.
  performed_by uuid,
  operator text check (btrim(operator, E' \t\r\n') <> '' and char_length(operator) <= 200),
  database_login text not null default session_user,
  performed_at timestamptz not null default now(),
  check (case method
    when 'restored_version' then
      source_artifact_id is not null and performed_by is not null and operator is null
    else source_artifact_id is null and performed_by is null and operator is not null
  end),
  foreign key (organization_id, project_id, source_artifact_id)
    references studio.artifacts (organization_id, project_id, id) on delete restrict,
  foreign key (organization_id, project_id, artifact_id)
    references studio.artifacts (organization_id, project_id, id) on delete restrict
);
create index artifact_recoveries_project
  on studio.artifact_recoveries (organization_id, project_id, performed_at desc);

alter table studio.artifact_recoveries enable row level security;
create policy api_read on studio.artifact_recoveries for select to studio_api
  using (studio.can_read(organization_id));
grant select on studio.artifact_recoveries to studio_api;

-- Brings an earlier approved version back as a new version. Refusals use one error code, and
-- the message is a stable name the API turns into an explanation.
create function studio.restore_approved_version(source_id uuid, restore_reason text) returns uuid
language plpgsql security definer set search_path = ''
as $$
declare
  source studio.artifacts;
  latest studio.artifacts;
  next_version int;
  new_id uuid;
  recovery_id uuid := gen_random_uuid();
begin
  select * into source from studio.artifacts where id = source_id;
  if not found or not studio.has_role(source.organization_id, array['owner', 'admin']::studio.member_role[]) then
    raise insufficient_privilege using message = 'not allowed to restore this deliverable';
  end if;
  -- The same lock the worker takes when it adds a version.
  perform pg_advisory_xact_lock(hashtextextended(source.project_id || ':' || source.kind, 1));
  if source.status <> 'approved' then
    raise object_not_in_prerequisite_state using message = 'not_approved';
  end if;
  if exists (
    select from studio.artifacts a join studio.approvals p on p.artifact_id = a.id
    where a.project_id = source.project_id and a.kind = source.kind and p.status = 'pending'
  ) then
    raise object_not_in_prerequisite_state using message = 'decision_pending';
  end if;
  select * into latest from studio.artifacts a
  where a.project_id = source.project_id and a.kind = source.kind and a.status = 'approved'
  order by a.version desc limit 1;
  if latest.content = source.content then
    raise object_not_in_prerequisite_state using message = 'already_current';
  end if;

  select max(a.version) + 1 into next_version from studio.artifacts a
  where a.project_id = source.project_id and a.kind = source.kind;
  insert into studio.artifacts (organization_id, project_id, run_id, kind, version, step_key,
                                content, model, prompt_ref)
  values (source.organization_id, source.project_id, source.run_id, source.kind, next_version,
          'restore:' || recovery_id, source.content, source.model, source.prompt_ref)
  returning id into new_id;
  -- Restoring is a decision too, so it goes through the same gate as any other.
  insert into studio.approvals (organization_id, run_id, artifact_id)
  values (source.organization_id, source.run_id, new_id);
  update studio.approvals set status = 'approved', comment = restore_reason
  where artifact_id = new_id;
  insert into studio.artifact_recoveries (id, organization_id, project_id, method,
                                          source_artifact_id, artifact_id, reason, performed_by)
  values (recovery_id, source.organization_id, source.project_id, 'restored_version',
          source.id, new_id, restore_reason, studio.current_user_id());
  insert into studio.run_events (organization_id, run_id, type, detail, actor_id)
  values (source.organization_id, source.run_id, 'artifact.restored',
          jsonb_build_object('artifact_id', new_id, 'kind', source.kind, 'version', next_version,
                             'source_version', source.version),
          studio.current_user_id());
  return new_id;
end $$;

-- For the database owner only: puts rows lost to an owner-level accident back exactly as a backup
-- has them (docs/recovery.md). Pass null for a row that still exists. The checks above still apply.
create function studio.reinstate_from_backup(
  lost_artifact jsonb, lost_approval jsonb, operator_name text, recovery_reason text
) returns uuid
language plpgsql set search_path = ''
as $$
declare
  target uuid := coalesce(lost_artifact ->> 'id', lost_approval ->> 'artifact_id');
  recovery_id uuid;
begin
  if lost_artifact is not null then
    insert into studio.artifacts
    select * from jsonb_populate_record(null::studio.artifacts, lost_artifact);
  end if;
  if lost_approval is not null then
    insert into studio.approvals
    select * from jsonb_populate_record(null::studio.approvals, lost_approval);
  end if;
  insert into studio.artifact_recoveries (organization_id, project_id, method, artifact_id,
                                          reason, operator)
  select a.organization_id, a.project_id, 'reinstated_from_backup', a.id,
         recovery_reason, operator_name
  from studio.artifacts a where a.id = target and a.status <> 'draft'
  returning id into recovery_id;
  if recovery_id is null then
    raise no_data_found using message = 'only a decided deliverable can be reinstated';
  end if;
  return recovery_id;
end $$;

-- Protection for every role ----------------------------------------------------------------------

create trigger append_only before update or delete on studio.artifact_recoveries
  for each row execute function studio.append_only();

create function studio.block_truncate() returns trigger
language plpgsql set search_path = ''
as $$ begin raise restrict_violation using message = 'this table is never emptied'; end $$;

do $$
declare t text;
begin
  foreach t in array array['artifacts', 'approvals', 'run_events', 'llm_usage',
                           'artifact_recoveries'] loop
    execute format('create trigger block_truncate before truncate on studio.%I'
                   ' for each statement execute function studio.block_truncate()', t);
    execute format('alter table studio.%I enable always trigger block_truncate', t);
  end loop;
end $$;
-- `always` keeps these on during a replication-mode session, which skips ordinary triggers.
alter table studio.artifacts enable always trigger guard_artifact;
alter table studio.approvals enable always trigger guard_approval;
alter table studio.run_events enable always trigger append_only;
alter table studio.llm_usage enable always trigger append_only;
alter table studio.artifact_recoveries enable always trigger append_only;

-- Privileges -----------------------------------------------------------------------------------

drop policy api_update on studio.artifacts;
revoke update (status) on studio.artifacts from studio_api;
revoke update (decided_by, decided_at) on studio.approvals from studio_api;
revoke insert on studio.artifacts from studio_worker;
grant insert (organization_id, project_id, run_id, kind, version, step_key, content, model,
              prompt_ref) on studio.artifacts to studio_worker;

revoke execute on function studio.apply_decision(), studio.check_decision(),
  studio.block_truncate(), studio.restore_approved_version(uuid, text),
  studio.reinstate_from_backup(jsonb, jsonb, text, text) from public;
grant execute on function studio.restore_approved_version(uuid, text) to studio_api;
