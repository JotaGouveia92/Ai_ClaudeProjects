# Protecting and recovering approved work

## What is protected, and from whom

| Who                                   | Change, delete or empty approved work | Restore an earlier approved version | Put back lost rows |
| ------------------------------------- | ------------------------------------- | ----------------------------------- | ------------------ |
| Viewer, editor                        | No                                    | No                                  | No                 |
| Organization owner, admin             | No                                    | Yes, as a new version               | No                 |
| `studio_api`, `studio_worker` logins  | No                                    | `studio_api`, for the person asking | No                 |
| Database owner (`postgres`), normally | No: every such statement fails        | No: it needs a signed-in person     | Yes, with a record |
| Database owner, on purpose            | **Yes**, see the limits below         |                                     |                    |

## Which procedure to use

- An earlier approved version is wanted again: **A**.
- Approved rows are missing: **B**.
- Approved content was altered, many rows are affected, or you are not sure: **C**.

## A. Restore an earlier approved version

An organization owner or admin calls the API with a reason. There is no button in the interface yet.

```
POST /v1/organizations/{org_id}/artifacts/{artifact_id}/restore
{"reason": "Client prefers the first version"}
```

The approved content is copied into the next version number, approved by the person who asked. Every earlier version stays as it was. The request is refused while another version waits for a decision (`decision_pending`), when the version was never approved (`not_approved`), or when its content is already current (`already_current`).

`GET /v1/organizations/{org_id}/projects/{project_id}/recoveries` lists each recovery: what was copied, who did it, when and why. The run's timeline shows an `artifact.restored` event.

## B. Put back lost rows from a backup

This can only happen after someone with the owner login switched the protection off. Find out who and why first, and stop the worker.

1. Restore a backup from before the loss into a **separate** database. Never restore over the live one.
2. Read the missing rows from it. `ARTIFACT_ID` is the lost deliverable.

   ```bash
   artifact=$(psql "$BACKUP_DATABASE_URL" -XAtc \
     "select to_jsonb(a) from studio.artifacts a where id = '$ARTIFACT_ID'")
   approval=$(psql "$BACKUP_DATABASE_URL" -XAtc \
     "select to_jsonb(p) from studio.approvals p where artifact_id = '$ARTIFACT_ID'")
   ```

3. Put them back as the database owner. Use your own name, and leave a value empty if that row still exists.

   ```bash
   psql "$ADMIN_DATABASE_URL" -X -v ON_ERROR_STOP=1 -v artifact="$artifact" -v approval="$approval" \
     -v operator="Your name" -v reason="What happened, and the incident reference" <<'SQL'
   select studio.reinstate_from_backup(
     nullif(:'artifact', '')::jsonb, nullif(:'approval', '')::jsonb, :'operator', :'reason');
   SQL
   ```

   The rows return with their original ids, dates and decision. The same transaction records the operator, the reason, the time and the database login. It fails if the decision is missing or does not match.

   A lost research dossier or page plan also lost the record of what it was made from. Read its rows from `studio.artifact_sources` in the backup and insert them with the same ids, or the interface cannot tell when it is out of date.

4. Run the protection check below, start the worker, and delete the separate database: it holds client data.

If the run or project is missing too, use C.

## C. Altered content or wider damage

Stop the API and the worker, and keep the damaged database for the investigation. Restore a backup from before the damage to a new database, run the protection check there, reset both service passwords with `set-role-passwords.sql`, and point the services at it. Work done after the backup is lost, so tell the affected clients. Record who did it, when and why in the incident log: a database restored to an earlier time cannot contain a record of its own restore.

## Protection check

Run after any owner-level work. It must return no rows.

```sql
select t.name as missing_or_off
from (values ('artifacts', 'guard_artifact'), ('artifacts', 'block_truncate'),
             ('approvals', 'guard_approval'), ('approvals', 'block_truncate'),
             ('run_events', 'append_only'), ('run_events', 'block_truncate'),
             ('llm_usage', 'append_only'), ('llm_usage', 'block_truncate'),
             ('artifact_recoveries', 'append_only'), ('artifact_recoveries', 'block_truncate'),
             ('project_materials', 'append_only'), ('project_materials', 'block_truncate'),
             ('artifact_sources', 'append_only'), ('artifact_sources', 'block_truncate')
     ) as t (tbl, name)
where not exists (
  select from pg_trigger g
  where g.tgrelid = ('studio.' || t.tbl)::regclass and g.tgname = t.name and g.tgenabled = 'A'
)
union all
select tgname from pg_trigger
where tgrelid in ('studio.artifacts'::regclass, 'studio.approvals'::regclass)
  and tgname in ('apply_decision', 'check_decision') and tgenabled not in ('O', 'A');
```

`alter table ... enable trigger` is not enough to switch a guard back on. Use `enable always trigger`, or the guard stays off in replication-mode sessions.

## Limits: what the database owner can still do

PostgreSQL lets a table's owner remove any rule on it. Someone holding the `postgres` login can disable or drop the triggers, drop a table, edit the audit records, or insert a decided deliverable directly. The operator's name in procedure B is typed, not proven. The triggers stop accidents, not a determined administrator, and the database does not detect tampering by itself.

## Safeguards production needs

None of these is set up yet, because no hosted database exists. Complete them before real client work.

- [ ] The services use only `studio_api` and `studio_worker`. They refuse to connect as an administrator, and that check must stay.
- [ ] The `postgres` password is in a password manager, held by as few people as possible, and used by no service, laptop `.env` file or CI job.
- [ ] Multi-factor sign-in is on for everyone who can open the Supabase dashboard, since its SQL editor acts as the owner.
- [ ] Migrations go through a reviewed pull request. One that disables a trigger or drops something in `studio` needs a second look and a fresh backup.
- [ ] The Supabase plan includes backups: [daily ones start with Pro](https://supabase.com/docs/guides/platform/backups) and are kept for 7 days there. Point-in-time recovery is a paid add-on. [Restoring to a new project](https://supabase.com/docs/guides/platform/clone-project) gives the separate database that B and C need.
- [ ] A copy of the backups is kept under a different account, so one compromised login cannot reach both.
- [ ] Procedure B has been rehearsed on a copy, and the protection check runs on a schedule with an alert.
- [ ] Database logs that show owner sessions and schema changes are kept somewhere the owner login cannot edit.
