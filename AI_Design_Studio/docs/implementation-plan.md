# Implementation plan

Each phase ends with something a person can use, and ships only when its exit check passes.

## Phase 1: Foundation (this change)

Monorepo, tenancy, sign-in, contracts, run engine, design tokens, CI, and the brief analyst with its approval gate.

**Exit check:** a person submits a brief, sends one draft back, approves the next, and no other organization can see any of it.

**Checked on every pull request:** unit, database and contract tests, a browser run of the exit check on a real local Supabase, and the container builds. Claude's answers are fake in all of them.

**Still to do before calling it live:** connect a hosted Supabase project, add an Anthropic key, and judge real Claude output.

## Phase 2: Strategy and copy

| Agent           | Input                   | Output                             | Example rules                        |
| --------------- | ----------------------- | ---------------------------------- | ------------------------------------ |
| Site strategist | Approved creative brief | Page structure and content plan    | Every section maps to a goal         |
| Copywriter      | Approved plan           | Copy for each section, by language | Length limits, no unsupported claims |

Also: an evaluation set of real briefs scored on every prompt change, event streaming instead of polling, run cancellation, member invitations.

**Exit check:** new prompt versions beat the current one on the evaluation set before release.

## Phase 3: Design

| Agent        | Input                   | Output                             | Example rules                        |
| ------------ | ----------------------- | ---------------------------------- | ------------------------------------ |
| Art director | Approved brief and copy | Token overrides and composition    | Contrast passes, only known tokens   |
| UI designer  | Approved direction      | Layout tree of approved components | Only registered components and props |

Also: two-way Figma sync through `tokens.json`, a component registry agents can query, isolated live preview.

**Exit check:** a generated page renders at phone, tablet and desktop widths using only design-system components.

## Phase 4: Build and quality

| Agent               | Input                | Output                              | Example rules                 |
| ------------------- | -------------------- | ----------------------------------- | ----------------------------- |
| Front-end developer | Approved layout tree | Next.js source                      | Type checks, lints and builds |
| Quality reviewer    | Built page           | Accessibility, SEO and speed report | Findings cite an element      |

Generated code is untrusted. It is built in a disposable sandbox with no network, no secrets and no access to platform services, and published on a separate domain so it can never read a studio session. This is where Claude Code fits, running inside that sandbox. **The sandbox choice needs your approval before this phase starts.**

**Exit check:** a deliberately hostile brief cannot reach the network, a secret or another tenant.

## Phase 5: Launch

The production safeguards in [recovery.md](recovery.md), before any real client work.

Publishing with custom domains, billing on the token ledger, audited client data export and erasure, per-person rate limits, backup restore drill, load test, external security review.

## Dependencies

| Needed                                | For                | From     |
| ------------------------------------- | ------------------ | -------- |
| Supabase project                      | First live run     | You      |
| Anthropic API key with a spend limit  | First live run     | You      |
| Hosting for `web`, `api` and `worker` | Staging            | Decision |
| Email sender for sign-in links        | First outside user | Decision |
| Figma access token and file           | Phase 3            | You      |

## Risks

| Risk                                             | Response                                                                                                     |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------ |
| The code is in a public repository               | No secrets or client content in git. Move to a private repository if the code itself should stay proprietary |
| Client text tries to instruct an agent           | Data and instructions are separated, agents have no tools, output is schema-checked, a person approves       |
| AI cost grows faster than revenue                | Token limit per organization, ledger per agent, prompt caching                                               |
| Output quality drifts with a new model or prompt | Versions stored with every output, evaluation set in phase 2                                                 |
| Generated code attacks the platform              | Sandbox and separate domain, before any code is generated                                                    |
