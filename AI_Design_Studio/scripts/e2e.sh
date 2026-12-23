#!/usr/bin/env bash
# Browser tests against the real services and a throwaway Supabase. Claude's answers are fake.
# Needs Docker, psql, a built web app (`pnpm build`) and free ports: stop `supabase start` first.
set -euo pipefail
cd "$(dirname "$0")/.."
supabase=$PWD/e2e/node_modules/.bin/supabase

# A copy with its own name, so your local database and signing key are never touched.
work=$(mktemp -d)
trap '"$supabase" stop --no-backup --workdir "$work" >/dev/null 2>&1 || true; rm -rf "$work"' EXIT
mkdir "$work/supabase"
cp -R infrastructure/supabase/migrations "$work/supabase/"
sed 's/^project_id = .*/project_id = "ai-design-studio-e2e"/' infrastructure/supabase/config.toml \
  >"$work/supabase/config.toml"
"$supabase" gen signing-key --algorithm ES256 --workdir "$work" >/dev/null
"$supabase" start --workdir "$work" \
  -x studio,realtime,storage-api,imgproxy,edge-runtime,logflare,vector,postgres-meta >/dev/null
db=127.0.0.1:54322/postgres
psql -q "postgresql://postgres:postgres@$db" -v api_password=e2e -v worker_password=e2e \
  -f infrastructure/supabase/set-role-passwords.sql

# Variables win over .env files, so a real key in one of them is never used.
export APP_URL=http://localhost:3000 STUDIO_API_URL=http://127.0.0.1:8000
export SUPABASE_URL=http://127.0.0.1:54321 ENVIRONMENT=development
SUPABASE_PUBLISHABLE_KEY=$("$supabase" status --workdir "$work" -o env |
  sed -n 's/^PUBLISHABLE_KEY="\(.*\)"$/\1/p')
export SUPABASE_PUBLISHABLE_KEY
export API_DATABASE_URL=postgresql://studio_api:e2e@$db
export WORKER_DATABASE_URL=postgresql://studio_worker:e2e@$db WORKER_POLL_SECONDS=0.5
export ANTHROPIC_API_KEY=fake ANTHROPIC_BASE_URL=http://127.0.0.1:9999
pnpm --filter @studio/e2e e2e "$@"
