# Stage B — UX Research & Design Intelligence

**Status:** In progress on `claude/stage-b-ux-design-intelligence`  
**Base:** `main`  
**Cost policy:** local-only development; no paid AI calls, no external research APIs, no image-generation calls, and no deployment.

## Goal

Turn the existing approved creative brief into a reviewable, evidence-aware landing-page design package. Stage B must be useful with deterministic fixtures and a local provider, while preserving clean seams for real model and research providers later.

This extends the existing Stage B in `docs/implementation-plan.md`; it does not replace the current API/worker/package boundaries or the existing human-approval model.

## What already exists

- A multi-tenant web/API/worker foundation.
- A typed `ProjectBrief` and `CreativeBrief`.
- A brief analyst agent with validation rules.
- A LangGraph landing-page workflow with a human approval interrupt.
- A provider-neutral `StructuredLLM` protocol in the agents package.
- Versioned prompts, persistence boundaries, and a design-system package.

## Stage B capabilities

1. **Research brief and evidence model**
   - Capture audience, user needs, jobs-to-be-done, business goals, constraints, competitors/reference URLs supplied by the user, and unanswered questions.
   - Represent each finding with its source, source type, capture date, confidence, and the claim it supports.
   - Distinguish user-provided facts, verified evidence, assumptions, and recommendations.
   - Never invent competitor facts, metrics, testimonials, citations, or market claims.
   - Initial implementation uses user-provided material and deterministic fixtures only. A future research provider can be plugged in without changing the domain contracts.

2. **UX strategy**
   - Produce personas/audience segments, user journeys, key tasks, information architecture, page goals, and a section-by-section content strategy.
   - Map each proposed section to a user need and business goal.
   - Identify accessibility, responsive, trust, and conversion considerations.
   - Record unresolved questions instead of silently filling gaps.

3. **Content and visual direction**
   - Copywriter: section-level copy, aligned to approved strategy and language.
   - Art director: visual principles, mood, typography roles, colour roles, spacing and imagery guidance expressed as project-level tokens/references.
   - UI designer: typed layout tree composed only from registered design-system components.
   - Preserve traceability from each design decision to a goal, evidence item, or explicit assumption.

4. **Preview and review**
   - Render an approved layout tree with the studio's own safe React components.
   - Support phone, tablet, and desktop preview widths.
   - Use labelled image placeholders; do not generate or fetch images in this stage.
   - Require human approval at every stage; revisions create new immutable versions.

5. **Provider and cost safety**
   - Add/retain provider-neutral interfaces. Agents must not import provider SDKs.
   - Default runtime for Stage B is a deterministic fixture provider; it performs no network access.
   - Real providers remain unavailable unless a later, explicit enablement decision is made.
   - No API key is required for local development or tests.
   - Cost limits and usage accounting can be implemented as defensive infrastructure, but must not trigger calls or require a paid account.
   - CI tests must block outbound network access and fail if a live provider is invoked unexpectedly.

## Proposed agent sequence

`approved CreativeBrief` → `ResearchSynthesizer` → human approval → `SiteStrategist` → human approval → `Copywriter` → human approval → `ArtDirector` → human approval → `UIDesigner` → human approval → `responsive preview`.

The ResearchSynthesizer is not an autonomous web crawler in Stage B. It organises supplied evidence and fixtures, flags gaps, and produces a structured research dossier. A later provider can retrieve external sources under an explicit permission and cost policy.

## Architecture constraints

- Keep the existing dependency direction: worker → orchestration → workflows → agents → prompts → schemas.
- Keep provider SDKs isolated in orchestration adapters only.
- Keep business logic out of API routes.
- Keep tenant data in tenant-scoped persistence; LangGraph state stores identifiers/counters, not client content.
- Persist every output as a versioned artifact with prompt/provider metadata where applicable.
- Validate all agent outputs with Pydantic contracts and deterministic business rules before requesting approval.
- Never allow generated code to execute in the application or preview runtime.

## Delivery slices

### B1 — Contracts and research dossier

- Add typed schemas for evidence items, research dossier, UX strategy, and traceability references.
- Add deterministic validation for evidence provenance, unsupported claims, and goal/need coverage.
- Add fixtures in Portuguese and English.

### B2 — Agent definitions and local provider

- Add Site Strategist and Research Synthesizer definitions.
- Add deterministic fixture provider implementing the existing `StructuredLLM` protocol.
- Add versioned prompts and unit tests; do not add provider network calls.
- Extend the B1 contracts where the agents need it: page sections, menu and journey in the strategy, references to findings, evidence tied to the supplied material, dates with a time zone.
- Connected to the worker and the interface in B3.1. See [ADR 0010](../adr/0010-local-provider.md).

### B3 — Multi-stage workflow

- **B3.1, built:** brief, research and page plan on screen, each with its own approval, supplied material, and the free simulator as the worker's default. See [ADR 0011](../adr/0011-guided-steps.md).
- **B3.2, built:** page copy and visual direction, each with its own approval, and a sample of the look in light and dark. See [ADR 0012](../adr/0012-copy-and-visual-direction.md). The UI Designer moves to B4, with the components it designs with.
- Preserve idempotency, revision limits, immutable artifacts, tenant isolation, and safe checkpoint state.

### B4 — Design-system components and preview

- **B4.1, built:** a design system template that adapts to each client: eleven page sections in 24 versions, filled with the values of the approved visual direction, on a screen of its own. See [ADR 0013](../adr/0013-client-design-systems.md) and the [proposal](stage-b4-proposal.md).
- **B4.2, built:** the UI Designer, its approval, and the whole page in a preview at phone, tablet and desktop width. A layout chooses blocks of the template and never holds a word or a style. See [ADR 0014](../adr/0014-page-layout.md).
- Add typed layout contracts and strict component/property validation.
- Render responsive previews from approved contracts only.

### B5 — Product controls and verification

- Add cancellation and visible stage/progress state where missing.
- Ensure budget controls are fail-closed but remain inert in local fixture mode.
- Run the full Python, web, browser, database-isolation, type, lint, and build checks.
- Document exactly which checks use fixtures and which external integrations remain untested.

## Exit criteria

- A sample brief can pass through research, strategy, copy, visual direction, layout, and preview using only local fixtures.
- A person can approve or request revisions at every stage.
- Every section maps to a goal and user need; evidence-backed claims link to evidence, and assumptions are labelled.
- Preview works at phone, tablet, and desktop widths using registered components only.
- Tenant-isolation and immutable-version guarantees remain intact.
- Automated tests prove that the default Stage B path makes zero outbound requests and cannot invoke a live provider.
- No PR is merged and no paid service is enabled without the owner's separate approval.

## Explicitly out of scope

- Real Claude/OpenAI/Gemini calls.
- Paid search, analytics, stock-image, or image-generation APIs.
- Figma plugin/synchronisation (Stage C).
- Generated website source code, sandbox execution, publishing, hosting, or billing (later stages).
- Real client data during development.
