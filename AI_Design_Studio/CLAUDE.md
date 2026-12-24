# AI DESIGN STUDIO

## Project Overview

Build a proprietary AI-Native Design Studio
powered by Anthropic Claude API and LangGraph.

## Architecture

Frontend:
- Next.js
- React
- TypeScript
- Tailwind CSS

Backend:
- Python
- FastAPI
- Pydantic

AI:
- Anthropic Claude API
- LangGraph

Database:
- PostgreSQL
- Supabase

Design:
- Figma API
- Design Tokens
- React Components

## Engineering Principles

1. Follow modular architecture.
2. Keep business logic outside API routes.
3. Use typed contracts.
4. Validate every AI output.
5. Keep agents specialized.
6. Persist workflow states.
7. Implement human approval gates.
8. Write tests for every core module.
9. Never expose API keys.
10. Document architectural decisions.

## AI Agent Rules

- Every agent must have a defined role.
- Every agent must have input and output schemas.
- Every agent must have validation rules.
- Agents must not modify approved deliverables.
- All outputs must be versioned.

## Design System Rules

- Use centralized design tokens.
- Avoid arbitrary visual values.
- Reuse approved components.
- Support responsive layouts.
- Keep Figma and code synchronized
  through a canonical design system.

## Development Workflow

Before implementation:

1. Inspect existing code.
2. Read relevant documentation.
3. Define implementation steps.
4. Identify dependencies.
5. Identify risks.

After implementation:

1. Run tests.
2. Run linting.
3. Run type checks.
4. Verify security.
5. Update documentation.

Never perform destructive operations
without explicit approval.

---

## Working in this repository

This repository is public. Never commit a key, a client's content or a real person's data.

- Design: `docs/architecture.md`. Decisions: `docs/adr/`. What comes next: `docs/implementation-plan.md`.
- Checks: `pnpm lint`, `pnpm typecheck`, `pnpm test`, `pnpm build`. Database tests need
  `eval "$(scripts/test-db.sh)"` first, and skip without it. `pnpm e2e` runs the browser tests.
- After changing a Pydantic contract, run `pnpm contracts`. After changing `tokens.json`, run
  `pnpm tokens`. Commit the generated files.
- Released prompts and applied migrations are never edited. Add `v2.md` and run
  `uv run python scripts/lock_prompts.py`, or add a new migration.
- A new table needs row level security, policies for `studio_api` and `studio_worker`, column
  grants, and an entry in `tests/test_tenant_isolation.py`. One that holds approved work or audit
  records also needs the `always` guards from migration `20261223000003`.
- A new setting that points a service at a database or an outside address must also be set in
  `scripts/e2e.sh`, and an address checked in `scripts/e2e_guard.py`.
- `uv run studio-eval` shows what an evaluation would cost. `--live` spends money, so run it only
  when the owner has authorized that run. The root `conftest.py` blocks the internet in every
  Python test. Do not weaken it.
- A new agent is an `AgentSpec` with a role, input, output, prompt and rules. Copy
  `packages/agents/src/studio_agents/brief_analyst.py`. Agents get no database or SDK access.
