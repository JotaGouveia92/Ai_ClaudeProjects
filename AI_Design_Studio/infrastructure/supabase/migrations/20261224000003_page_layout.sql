-- The page layout also needs the approved work before it (docs/adr/0014).
create or replace function studio.check_artifact_sources() returns trigger
language plpgsql security definer set search_path = ''
as $$
declare
  needed text[] := case new.kind
    when 'research_dossier' then array['creative_brief']
    when 'ux_strategy' then array['creative_brief', 'research_dossier']
    when 'page_copy' then array['creative_brief', 'research_dossier', 'ux_strategy']
    when 'visual_direction'
      then array['creative_brief', 'research_dossier', 'ux_strategy', 'page_copy']
    when 'page_layout' then
      array['creative_brief', 'research_dossier', 'ux_strategy', 'page_copy', 'visual_direction']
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
