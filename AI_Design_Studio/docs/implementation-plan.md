# Implementation plan

Each phase ends with something a person can use, and ships only when its exit check passes.

## Phase 1: Foundation (done)

Monorepo, tenancy, sign-in, contracts, run engine, design tokens, CI, and the brief analyst with its approval gate.

**Exit check:** a person submits a brief, sends one draft back, approves the next, and no other organization can see any of it.

**Checked on every pull request:** unit, database and contract tests, a browser run of the guided steps on a real local Supabase, and the container builds. No real model is called in any of them.

## Phase 2: Database integrity (done)

Decisions tied to the version a person saw, approved work protected in the database, audited recovery, and browser tests that can only reach their own database. See [recovery.md](recovery.md).

## Phase 3: Real AI Engine (in progress)

A brief becomes an approved page design using real Claude output, on its own or connected to Figma. Each stage starts only when the owner approves it.

| Stage                 | Builds                                                                                              | Status                             |
| --------------------- | --------------------------------------------------------------------------------------------------- | ---------------------------------- |
| A. Real Claude        | Gateway fixes, and an evaluation set of invented briefs                                             | Authorized on 2026-12-24           |
| B. Standalone product | Cost limits, cancelling, the multi-stage engine, four new agents, a component library and a preview | Waits for the owner, after stage A |
| C. Figma-connected    | A plugin that draws approved designs in Figma and returns changes as drafts                         | Waits for the owner, after stage B |
| D. Test environment   | Hosting safeguards and release steps                                                                | Waits for the owner                |

Stage B is being built on a free local provider, without real model calls. Its scope and slices, B1 to B5, are in [stage-b-ux-design-intelligence.md](architecture/stage-b-ux-design-intelligence.md).

The studio works as a team of specialists, in this order. The owner is Founder and Creative Director, and approves the direction, the important decisions and the final result.

| Step | Role                                 | Does                                         | In the product                                              | Status         |
| ---- | ------------------------------------ | -------------------------------------------- | ----------------------------------------------------------- | -------------- |
| 1    | Product Manager                      | Defines the project's goal and scope         | Brief analyst: `CreativeBrief`                              | Built          |
| 2    | UX Researcher                        | Studies the audience and its needs           | `ResearchSynthesizer`: `ResearchDossier`                    | Built, in B3.1 |
| 3    | UX Strategist                        | Defines structure, navigation and experience | `SiteStrategist`: `UXStrategy`                              | Built, in B3.1 |
| 4    | Content Strategist / Copywriter      | Defines the content and writes the texts     | `Copywriter`: `PageCopy`, one text per section              | Built, in B3.2 |
| 5    | Art Director                         | Defines the visual concept                   | `ArtDirector`: `VisualDirection`, proposed token values     | Built, in B3.2 |
| 6    | UI Designer / Design System Designer | Creates interfaces and components            | `UIDesigner`: `PageLayout`, from the design system template | Built, in B4   |
| 7    | Frontend / Backend Developers        | Turn the design into a working website       | Website source, built in a sandbox                          | Phase 4        |
| 8    | QA Engineer                          | Tests and validates the result               | Accessibility, SEO and speed report                         | Phase 4        |

Each client project has its own values on one shared design system template, a decision the owner made on 2026-12-24. The UI Designer arranges the template's sections into a page, shown in a preview at three widths (B4.2). A library of ready-made looks, calm and bold, and sections that adjust to each client extend the template ([ADR 0015](adr/0015-design-library.md)). It comes before B5. A set of components, eight more openings and seven more section versions make it the base for client sites, proposed in [ADR 0016](adr/0016-client-design-system.md).

Two limits to know. The UX Researcher works from what the client supplies and does not search the internet. The brief takes an optional deadline and what is out of scope, but no budget.

**Exit check:** one landing page goes from brief to approved preview with real Claude, renders at phone, tablet and desktop widths using only design-system components, and survives a round trip through Figma.

Generated website code, publishing, billing and real client data are not part of this phase.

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
| Hosted Supabase project               | Staging            | You      |
| Anthropic API key with a spend limit  | First live run     | You      |
| Hosting for `web`, `api` and `worker` | Staging            | Decision |
| Email sender for sign-in links        | First outside user | Decision |
| Figma desktop app and account         | Phase 3, stage C   | You      |

## Risks

| Risk                                             | Response                                                                                                     |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------ |
| The code is in a public repository               | No secrets or client content in git. Move to a private repository if the code itself should stay proprietary |
| Client text tries to instruct an agent           | Data and instructions are separated, agents have no tools, output is schema-checked, a person approves       |
| AI cost grows faster than revenue                | Token limit per organization, ledger per agent, prompt caching                                               |
| Output quality drifts with a new model or prompt | Versions stored with every output, evaluation set in phase 3                                                 |
| Generated code attacks the platform              | Sandbox and separate domain, before any code is generated                                                    |
