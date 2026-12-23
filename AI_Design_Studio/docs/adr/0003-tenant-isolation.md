# 3. The database enforces tenant isolation

**Status:** accepted, 2026-12-23

**Context.** Filtering by organization in application code fails the first time someone forgets. Supabase's usual server setup uses a secret key that bypasses row level security.

**Decision.** Services connect as two restricted roles that cannot bypass row level security. Each transaction sets the person or organization it acts for. Tables sit in a schema the Supabase Data API does not expose, and the secret key is not used.

**Consequences.** A forgotten filter returns nothing instead of another client's work. Every new table needs policies and grants, and a test fails without them. Browser code cannot use Supabase's client libraries for data or Realtime.
