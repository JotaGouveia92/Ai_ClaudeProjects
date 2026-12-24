#!/usr/bin/env bash
# Browser tests against the real services and a throwaway Supabase. The free
# local provider answers the agents. Needs Docker, psql, a built web app (`pnpm build`) and ports
# 3000 and 8000 free.
#
# The database is created here, on its own ports and with a random token inside. Every service
# passes scripts/e2e_guard.py first, which refuses any database without that token.
set -euo pipefail
cd "$(dirname "$0")/.."
supabase=$PWD/e2e/node_modules/.bin/supabase

# A copy with its own name, so your local database and signing key are never touched.
work=$(mktemp -d)
trap '"$supabase" stop --no-backup --workdir "$work" >/dev/null 2>&1 || true; rm -rf "$work"' EXIT
mkdir "$work/supabase"
cp -R infrastructure/supabase/migrations "$work/supabase/"
sed -e 's/^project_id = .*/project_id = "ai-design-studio-e2e"/' \
  -e 's/^port = 54321$/port = 55321/' -e 's/^port = 54322$/port = 55322/' \
  infrastructure/supabase/config.toml >"$work/supabase/config.toml"
printf '\n[local_smtp]\nenabled = true\nport = 55324\n' >>"$work/supabase/config.toml"
"$supabase" gen signing-key --algorithm ES256 --workdir "$work" >/dev/null
"$supabase" start --workdir "$work" \
  -x studio,realtime,storage-api,imgproxy,edge-runtime,logflare,vector,postgres-meta >/dev/null
export E2E_DATABASE_PORT=55322 E2E_INBOX_URL=http://127.0.0.1:55324
db=127.0.0.1:$E2E_DATABASE_PORT/postgres
psql -q "postgresql://postgres:postgres@$db" -v api_password=e2e -v worker_password=e2e \
  -f infrastructure/supabase/set-role-passwords.sql
E2E_DATABASE_TOKEN=$(od -An -N16 -tx1 /dev/urandom | tr -d ' \n')
export E2E_DATABASE_TOKEN
psql -q "postgresql://postgres:postgres@$db" -v ON_ERROR_STOP=1 -v token="$E2E_DATABASE_TOKEN" <<'SQL'
create schema studio_e2e;
create table studio_e2e.marker as select :'token'::text as token;
grant usage on schema studio_e2e to studio_api, studio_worker;
grant select on studio_e2e.marker to studio_api, studio_worker;
SQL

# Variables win over .env files, so nothing in one of them is used. A setting missing here that
# points anywhere else is caught by the guard.
unset PGHOSTADDR PGSERVICE PGOPTIONS
export APP_URL=http://localhost:3000 STUDIO_API_URL=http://127.0.0.1:8000
export SUPABASE_URL=http://127.0.0.1:55321 ENVIRONMENT=development
SUPABASE_PUBLISHABLE_KEY=$("$supabase" status --workdir "$work" -o env |
  sed -n 's/^PUBLISHABLE_KEY="\(.*\)"$/\1/p')
export SUPABASE_PUBLISHABLE_KEY
export API_DATABASE_URL=postgresql://studio_api:e2e@$db
export WORKER_DATABASE_URL=postgresql://studio_worker:e2e@$db WORKER_POLL_SECONDS=0.5
export WORKER_CHECKPOINT_DATABASE_URL=$WORKER_DATABASE_URL OTEL_EXPORTER_OTLP_ENDPOINT=
# The provider is local. If that ever changed, this key and address could not reach Anthropic.
export AI_PROVIDER=local ANTHROPIC_API_KEY=fake ANTHROPIC_BASE_URL=http://127.0.0.1:9999
pnpm --filter @studio/e2e e2e "$@"
