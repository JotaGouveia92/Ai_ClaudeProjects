# Foundation Completion Report

2026-12-23, commit `f7102ac` on `main`

**Update, 2026-12-24:** the two defects described here are fixed in [PR #6](https://github.com/JotaGouveia92/Ai_ClaudeProjects/pull/6), which waits for the owner's approval. The rest is unchanged.

> **Later on 2026-12-24.** PR #6 is merged, `main` is protected, and [PR #8](https://github.com/JotaGouveia92/Ai_ClaudeProjects/pull/8) and [PR #10](https://github.com/JotaGouveia92/Ai_ClaudeProjects/pull/10) added the research and strategy agents with a free local provider. The owner also decided that this build involves no payments. The live evaluation with real Claude and the paid services listed below are therefore off the plan. Current plan: [implementation-plan.md](../implementation-plan.md).

The foundation is complete on `main` and ready to start the real Anthropic integration. It is not ready for real clients. No real Claude output has been produced yet, and two defects in the Claude path should be fixed before the first live evaluation.

## Where each requested point is answered

| Point                                            | Section                                                                                                       |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------- |
| 1. PR #2 and PR #3 merged                        | [Final test results](#final-test-results)                                                                     |
| 2. Migrations and integrity work in `main`       | [Final test results](#final-test-results)                                                                     |
| 3. Complete test suite                           | [Final test results](#final-test-results)                                                                     |
| 4. Repository structure and documentation        | [Repository architecture](#repository-architecture)                                                           |
| 5. Local start                                   | [Local start](#local-start)                                                                                   |
| 6. Mocked functionality                          | [Verified and simulated](#verified-and-simulated-side-by-side), [Mocked functionality](#mocked-functionality) |
| 7. Services needing credentials or configuration | [Services that still need configuration](#services-that-still-need-configuration)                             |
| 8. Readiness for the real Anthropic API          | [Readiness](#readiness-for-the-real-anthropic-api)                                                            |
| 9. Security and everything not verified          | [Production security gaps](#production-security-gaps), [What was not verified](#what-was-not-verified)        |

The plan for what comes next is in [Phase 3: Real AI Engine](../architecture/phase-3-real-ai-engine.md).

## Final test results

These are results of actual runs on 2026-12-23, not estimates. Everything passes. [PR #2](https://github.com/JotaGouveia92/Ai_ClaudeProjects/pull/2) merged at 16:58 UTC and [PR #3](https://github.com/JotaGouveia92/Ai_ClaudeProjects/pull/3) at 17:04 UTC. The files on `main` (commit `f7102ac`) are identical to the ones tested, and all three database migrations are there.

| Check                                                         | Result                                                 |
| ------------------------------------------------------------- | ------------------------------------------------------ |
| Python tests on real PostgreSQL                               | 162 of 162 passed, none skipped                        |
| Web tests                                                     | 11 of 11 passed                                        |
| Design system tests                                           | 16 of 16 passed                                        |
| Browser tests (sign in, brief, revision, approval, isolation) | 2 of 2 passed                                          |
| Docker images                                                 | All 3 build; the API image contains no Anthropic SDK   |
| Lint, formatting, strict types, module boundaries             | Passed                                                 |
| Generated API contract, types and tokens                      | Match their sources                                    |
| Known vulnerabilities in dependencies                         | None found (web production packages and Python)        |
| Real keys in the studio's Git history                         | None found by pattern search; only made-up test values |
| GitHub checks on `main`                                       | All 6 passed                                           |

In the test environment, the browser tests used an installed Chrome and the image builds needed an extra network certificate. GitHub ran both unmodified.

## Local start

**The application starts locally.** I followed the README on a fresh copy of `main`, with a local Supabase, and removed that copy afterwards.

- The database started and applied all three migrations.
- The web app and API answered within seconds, and the worker started.
- In a real browser I signed in by email link, created an organization and a project, and submitted a brief. There were no browser errors.
- With no Claude key, the brief stayed at "Queued" and no draft was produced, as expected.
- With a made-up key, the real Anthropic service refused the request (401). The run stopped with `ai_provider_rejected`, with no charge.

## Repository architecture

Three services share one database. The API and the worker never call each other: the API queues a run and the worker picks it up.

```mermaid
flowchart LR
  browser["Browser<br/>Holds no key"] --> web["Web, Next.js<br/>Pages and session cookie"]
  web --> auth["Supabase Auth<br/>Email sign-in links"]
  web --> api["API, FastAPI<br/>Access checks, queues runs, records approvals"]
  api --> auth
  api --> db[("PostgreSQL<br/>Isolated by organization")]
  worker["Worker, LangGraph<br/>Runs agents, holds the Anthropic key"] <--> db
  worker --> claude["Claude API<br/>Answers in a fixed schema"]
```

The code is in the `AI_Design_Studio` folder. An automatic check fails the build if a package depends on one it should not.

| Folder                            | What it holds                                                 |
| --------------------------------- | ------------------------------------------------------------- |
| `apps/web`                        | Next.js pages, sign-in, brief form and review                 |
| `apps/api`                        | FastAPI routes, with the business rules in services           |
| `apps/worker`                     | The process that runs workflows                               |
| `packages/schemas`                | Typed contracts, and the TypeScript types generated from them |
| `packages/agents`                 | Agent definitions; today only the brief analyst               |
| `packages/prompts`                | Versioned prompts, locked against edits                       |
| `packages/workflows`              | The LangGraph flow and its approval pause                     |
| `packages/orchestration`          | The Claude gateway, retries and token limits                  |
| `packages/persistence`            | Database access, limited to one organization at a time        |
| `packages/observability`          | Logs with secrets removed, and tracing                        |
| `packages/design-system`          | Design tokens and React components                            |
| `infrastructure`                  | Database migrations and Docker files                          |
| `docs`, `tests`, `e2e`, `scripts` | Documentation, 7 decision records, tests and tools            |

**Documentation:** the structure matches the README and every internal link in the README and main guides works. The phase numbers in `docs/implementation-plan.md` no longer match the current numbering; the [Phase 3 proposal](../architecture/phase-3-real-ai-engine.md) says how to align them.

## Verified and simulated, side by side

**Everything around Claude was tested for real. Claude's own answers were always simulated.**

| Function                                                 | Status            | How it was tested                                                |
| -------------------------------------------------------- | ----------------- | ---------------------------------------------------------------- |
| Sign-in, organizations, projects, submitting a brief     | Verified for real | Browser, web app, API and a local Supabase                       |
| Isolation between organizations                          | Verified for real | Browser tests, and tests on real PostgreSQL                      |
| Protection of approved work, and audited recovery        | Verified for real | Tests on real PostgreSQL                                         |
| Handling of a rejected Claude key                        | Verified for real | The real Anthropic service, with a made-up key                   |
| Writing a brief, requesting changes, approving           | Partly simulated  | Real browser, API, database and worker; simulated Claude answers |
| Retries, refusals, token recording and the monthly limit | Partly simulated  | Real code and SDK; simulated Anthropic replies                   |
| Quality, cost and speed of real briefs                   | Not verified      | Needs a valid key                                                |
| Hosted Supabase, email delivery and hosting              | Not verified      | Needs the services below                                         |

## Mocked functionality

**Nothing is mocked in the product itself.** Without a valid key it produces no brief at all. The simulations below exist only in tests.

| Simulated                                    | Where                                          | Replaced by                                         |
| -------------------------------------------- | ---------------------------------------------- | --------------------------------------------------- |
| Claude's answers in the workflow tests       | `tests/test_run_lifecycle.py`                  | Stays simulated, so tests are free and repeatable   |
| Claude's answers in the agent tests          | `packages/agents/tests/test_brief_analyst.py`  | Stays simulated                                     |
| The Anthropic server, called by the real SDK | `packages/orchestration/tests/test_gateway.py` | Stays, plus a small live check in Phase 3           |
| The Anthropic server in browser tests        | `e2e/fake-claude.mjs`                          | Stays simulated                                     |
| Supabase's user table                        | `tests/conftest.py`                            | The browser tests already use a real local Supabase |
| Public sign-in keys                          | `apps/api/tests/test_http_security.py`         | The browser tests already use real ones             |

**Not built yet, rather than mocked:** every agent except the brief analyst, the Figma sync, page building and publishing, member invitations, cancelling a run, and a button to restore an earlier version.

## Services that still need configuration

Only the first is needed to see real Claude output, because the rest of the application already runs locally.

| Dependency                                      | What is missing                                                                                                 | Needed for          |
| ----------------------------------------------- | --------------------------------------------------------------------------------------------------------------- | ------------------- |
| Anthropic API                                   | A key with a spending limit, in `apps/worker/.env` only, from an organization that allows 30-day data retention | First real brief    |
| GitHub                                          | Protection for `main` and the remaining repository security settings                                            | Now                 |
| Figma                                           | The desktop app, and a decision on the plan                                                                     | Figma integration   |
| Supabase                                        | A hosted project, its address and publishable key, and passwords for the two restricted database logins         | Staging             |
| Second database connection for paused workflows | A direct or session-mode address, if the main one goes through a transaction pooler                             | Staging             |
| Hosting                                         | A place to run web, API and worker continuously, with a domain and HTTPS                                        | Staging             |
| Secret store                                    | The hosting provider's own store for keys and passwords                                                         | Staging             |
| Release process                                 | Migrations applied before the matching API and worker, and a way to roll back                                   | Staging             |
| Email sender                                    | An SMTP provider and a verified domain for sign-in links                                                        | First outside user  |
| Monitoring                                      | An OpenTelemetry collector, log storage and alerts                                                              | Before real clients |
| Backups                                         | A paid Supabase plan, a copy under another account, and a rehearsed restore                                     | Before real clients |
| Legal terms                                     | Client terms covering Anthropic's and Supabase's handling of data, and its deletion                             | Before real clients |
| Isolated build environment                      | A provider for running generated website code safely                                                            | Phase 4             |

Put keys only in the `.env` files or the hosting provider's secret store. Never put them in chat or in the repository, which is public.

## Production security gaps

None of these blocks development with invented briefs. The ones marked "Before real clients" must be closed before any client data enters the platform.

| Gap                                                                   | Consequence                                                | Close it                 |
| --------------------------------------------------------------------- | ---------------------------------------------------------- | ------------------------ |
| `main` is unprotected                                                 | Code can be merged with failing checks                     | Now                      |
| Connection and key settings are not strict enough for a hosted system | A configuration mistake could weaken protection            | Before a hosted database |
| No way to erase a client's data                                       | A deletion request cannot be met                           | Before real clients      |
| Backups, two-factor sign-in and owner-access logs are not set up      | Approved work could be lost or altered by an administrator | Before real clients      |
| Sign-up and usage limits need tightening                              | Abuse and AI cost                                          | Before real clients      |
| Deleting an organization's only owner leaves it without one           | Nobody can manage that organization                        | Before real clients      |
| No monitoring or alerts                                               | Failures go unnoticed                                      | Before real clients      |
| No external security review                                           | Unknown problems remain                                    | Before launch            |

**Data retention:** Claude Opus 5.6 [requires 30-day retention](https://platform.claude.com/docs/en/manage-claude/api-and-data-retention) of what is sent to it. That belongs in the terms agreed with clients.

**Public repository:** the code is visible to anyone and has no licence or ownership notice. Consider making it private if it should stay proprietary.

## Readiness for the real Anthropic API

**Ready to begin the integration.** The gateway already uses the official SDK (2.25.0), asks for answers in a fixed schema, checks every answer, records tokens, enforces a monthly limit and handles refusals. Its request matches Anthropic's current guidance for Claude Opus 5.6.

**Not yet proven:** that the real service accepts the full request, and the quality, cost and speed of real briefs. The refused call shows only that the service is reachable and that a bad key is handled. Only a valid key can answer the rest.

I found two defects while checking this. Both are small, and both belong at the start of Phase 3.

1. **An answer slightly over a length limit ends the run.** For example, a summary of 1,201 characters instead of 1,200 fails at once, although other rule failures get a second try. Anthropic's schema feature does not enforce these limits, so real answers can exceed them. I reproduced it with simulated answers.
2. **A missing key is not reported clearly in development.** The worker starts, then retries as if the problem were temporary while the page says "Queued". It should stop the run with a clear reason. In staging and production the worker already refuses to start without a key.

## What was not verified

- **Real Claude output:** quality, cost, speed, and whether the service accepts the full request. No valid key has been used.
- **Hosted operation:** Supabase, hosting, HTTPS, email delivery, monitoring, backups and restore from a real backup.
- **The three Docker images running together.** They were built, not started as one system.
- **Load:** no performance or stress test was run.
- **External security review:** none has been done.
- **Figma:** nothing has been built or tried.

## Earlier findings

Every critical finding is closed. These are the findings of the technical audit and of the PR #2 review.

**Closed in `main`**

- Approving a different version from the one on screen
- No limit on organizations per person (now 3)
- Reviewer comments stored outside the protected tables
- Repeated paid calls caused by an invalid character
- Approved work that the database owner could empty by accident, and no recovery procedure
- Approvals without a recorded decision
- Browser tests that could reach a real database
- Browser tests and Docker builds missing from GitHub's checks

**Still open, besides the security gaps above**

- Real Claude output has never been evaluated.
- If a run fails after saving its draft, "Request a new version" does nothing. This should be rare.
- A project page loads at most 100 versions, so an older pending approval could be hidden.
- Two workers starting together on a new database: one fails and must restart.
- GitHub builds the Docker images but never starts them together.
- Members cannot be invited, although their roles exist.
- An approved project cannot start a new brief.

## Conclusion

The foundation is complete and ready for the first step of the real Anthropic integration. It is **not ready for production or real clients**. The assessment and its conditions are in [Phase 3: Real AI Engine](../architecture/phase-3-real-ai-engine.md#readiness-assessment).
