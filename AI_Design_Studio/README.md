# AI Design Studio

A multi-tenant platform where specialised AI agents turn a client's brief into a website, and a person approves each stage. This is the foundation: sign-in, organizations, projects, and one complete workflow stage in which an agent writes a creative brief and a person approves it or asks for changes.

- [Architecture](docs/architecture.md)
- [Implementation plan](docs/implementation-plan.md)
- [Protecting and recovering approved work](docs/recovery.md)
- [Evaluating real Claude output](docs/evaluation.md)
- [Architecture decisions](docs/adr/)

## Layout

```
apps/
  web/              Next.js. Server-rendered, holds the session, calls the API
  api/              FastAPI. Auth, tenancy, contracts. No AI code or AI key
  worker/           Runs workflows. The only holder of the Anthropic key
packages/
  schemas/          Pydantic contracts, and the TypeScript types generated from them
  agents/           Agent definitions: role, input, output, prompt, validation rules
  prompts/          Versioned prompts, locked by hash
  workflows/        LangGraph graphs with approval gates
  orchestration/    Claude gateway, run execution, retries, budgets
  evaluation/       Invented briefs and scoring, to judge real Claude output. Not deployed
  persistence/      Tenant-scoped database access
  observability/    JSON logs, redaction, OpenTelemetry
  design-system/    Design tokens and React components
infrastructure/
  supabase/         Migrations and local configuration
  docker/           Container images and compose file
docs/  scripts/  tests/  e2e/
```

## Run it locally

You need Node 22, pnpm 10, [uv](https://docs.astral.sh/uv/), Docker and `psql`.

```bash
pnpm install && uv sync

# Database and sign-in. Create the token signing key once.
pnpm dlx supabase gen signing-key --algorithm ES256 --workdir infrastructure
pnpm dlx supabase start --workdir infrastructure
psql postgresql://postgres:postgres@127.0.0.1:54322/postgres \
  -v api_password=CHOOSE_ONE -v worker_password=CHOOSE_ANOTHER \
  -f infrastructure/supabase/set-role-passwords.sql

# One file per process, so each sees only its own secrets
cp apps/web/.env.example apps/web/.env.local
cp apps/api/.env.example apps/api/.env
cp apps/worker/.env.example apps/worker/.env

pnpm dev:api      # http://localhost:8000/docs
pnpm dev:worker   # needs ANTHROPIC_API_KEY, or `ant auth login`
pnpm dev          # http://localhost:3000
```

`supabase start` prints the publishable key for `apps/web/.env.local`. Sign-in emails arrive in the local inbox it also prints.

## Checks

```bash
eval "$(scripts/test-db.sh)"   # throwaway PostgreSQL for the isolation and workflow tests
pnpm lint && pnpm typecheck && pnpm test && pnpm build
pnpm e2e                       # browser tests, after the build. Stop `pnpm dev` and `pnpm dev:api` first
```

`pnpm e2e` creates its own throwaway Supabase on separate ports and a fake Claude, so it needs no key and can run beside your local Supabase. Your `.env` files are not used. Before each server starts, `scripts/e2e_guard.py` refuses any database that is not the one this run created. The first time, run `pnpm --filter @studio/e2e exec playwright install chromium`.

GitHub runs all of this on every pull request that touches the studio. Require the check named **AI Design Studio checks** on `main`.
