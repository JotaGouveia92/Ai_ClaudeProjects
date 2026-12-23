-- Every organization has its own AI allowance, so the number a person can own is limited.
-- To change the number, replace this function in a new migration.
create or replace function studio.create_organization(org_name text, org_slug text) returns uuid
language plpgsql security definer set search_path = ''
as $$
declare
  max_owned constant int := 3;
  person uuid := studio.current_user_id();
  new_id uuid;
begin
  if person is null then
    raise insufficient_privilege using message = 'app.user_id is not set';
  end if;
  -- One at a time per person, so parallel requests cannot pass the check together.
  perform pg_advisory_xact_lock(hashtextextended(person::text, 2));
  if (select count(*) from studio.memberships m
      where m.user_id = person and m.role = 'owner') >= max_owned then
    raise program_limit_exceeded using message = 'organization limit reached';
  end if;
  insert into studio.organizations (name, slug) values (org_name, org_slug) returning id into new_id;
  insert into studio.memberships (organization_id, user_id, role) values (new_id, person, 'owner');
  return new_id;
end $$;
