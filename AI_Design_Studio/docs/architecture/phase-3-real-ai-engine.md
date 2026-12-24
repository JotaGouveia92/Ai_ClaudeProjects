# Phase 3: Real AI Engine – Technical Architecture and Implementation Proposal

2026-12-23, based on commit `f7102ac`

**Status on 2026-12-24: the owner authorized Stage A only (PRs 1 and 2).** They are open as [#6](https://github.com/JotaGouveia92/Ai_ClaudeProjects/pull/6) and [#7](https://github.com/JotaGouveia92/Ai_ClaudeProjects/pull/7) and wait for the owner's approval. Stages B, C and D are not authorized. The rest of this document is the proposal as reviewed on 2026-12-23, assessed READY WITH CONDITIONS as explained at the end. Phase 3 takes a client's brief to an approved page design using real Claude output, with a person approving every stage. It works on its own or connected to Figma in both directions.

What exists today, with real test results, is in the [Foundation Completion Report](../reports/foundation-completion-report.md).

> **Later on 2026-12-24.** PR #6 is merged and PR #7 stays open. The owner decided that this build involves no payments, so the live evaluation, its cost estimates and every step below that needs a paid model, plan or service are off the plan. Stage B was then authorized with a different scope, on a free local provider: see [Stage B](stage-b-ux-design-intelligence.md), which replaces the Stage B described here. Stages C and D remain unauthorized.

## Scope and numbering

**In scope:** real Claude calls, new design agents, an approval after every stage, a preview, and Figma in both directions. **Out of scope:** generating website code, publishing, billing and real client data.

"Phase 3" currently means three different things in the project. This numbering would replace them, and PR 1 would update the other documents to match.

| Phase                 | Content                                               | Replaces                                             |
| --------------------- | ----------------------------------------------------- | ---------------------------------------------------- |
| 1. Foundation         | Done                                                  | Repository plan, phase 1                             |
| 2. Database integrity | Done                                                  | Audit plan, phases 1 and 2, and PR #3                |
| 3. Real AI Engine     | This proposal                                         | Repository plan, phases 2 and 3; audit plan, phase 3 |
| 4. Build and quality  | Website code in an isolated sandbox, quality review   | Repository plan, phase 4                             |
| 5. Launch             | Data erasure, hosting safeguards, publishing, billing | Repository plan, phase 5; audit plan, phase 4        |

## Two ways to use the product

Both use the same agents, approvals and versions. Figma is switched on per project, and a Figma problem never stops a standalone project.

|                  | Standalone                                                     | Figma-connected                       |
| ---------------- | -------------------------------------------------------------- | ------------------------------------- |
| Starts from      | A brief                                                        | A brief, or an existing Figma design  |
| Reviewed in      | The studio                                                     | The studio, with editing in Figma     |
| Ends with        | An approved preview and files with the copy, tokens and layout | The same, plus an editable Figma page |
| Official version | The approved version in the studio                             | The approved version in the studio    |

## Workflow

```mermaid
flowchart TD
  a1["Brief analyst (exists)"] --> o1["Creative brief"] --> g1{{"A person approves"}}
  g1 --> a2["Site strategist"] --> o2["Page structure and plan"] --> g2{{"A person approves"}}
  g2 --> a3["Copywriter"] --> o3["Copy for each section"] --> g3{{"A person approves"}}
  g3 --> a4["Art director"] --> o4["Visual direction, tokens"] --> g4{{"A person approves"}}
  g4 --> a5["UI designer"] --> o5["Page layout and preview"] --> g5{{"A person approves"}}
  g5 --> s["Standalone: preview and handoff files"]
  g5 --> f["Figma-connected: editable Figma page"]
```

At every approval a person can ask for changes with a reason, and the same agent writes a new version.

## First end-to-end workflow

The first release a person can use is standalone: **one landing page, from brief to approved preview, on your computer.** It is complete after PR 9 of the roadmap.

1. You sign in, open a project and describe the business, as today.
2. The brief analyst writes the creative brief. You approve it, or ask for changes with a reason.
3. The site strategist proposes the sections and their order. You approve.
4. The copywriter writes every section in the client's language. You approve.
5. The art director proposes colours, type sizes and mood as project tokens, shown on a sample. You approve.
6. The UI designer arranges approved components. You see the page at phone, tablet and desktop width, and approve.
7. You download the copy, tokens and layout, and see what the project cost.

The preview uses our own React components, so no AI-written code runs. Images appear as labelled placeholders, because no agent creates images in this phase.

## Agent responsibilities

Each agent has one role, a typed input, a typed output and rules checked by code. It receives only approved work and has no tools, database access or internet access.

| Agent                      | Reads                  | Returns                                                                   | Rules checked by code                                                                   |
| -------------------------- | ---------------------- | ------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| Brief analyst              | Client's submission    | `CreativeBrief` (exists)                                                  | 3 to 12 distinct sections, a call to action that fits a button, no placeholders         |
| Site strategist            | Brief                  | `SitePlan`: ordered sections with purpose, key message and content needed | Every section serves a goal; every goal is covered                                      |
| Copywriter                 | Brief, plan            | `PageCopy`: headline, text and button per section                         | Matches the plan's sections; length limits; every number appears in the brief           |
| Art director               | Brief, plan, copy      | `VisualDirection`: project token values, mood, image guidance             | Only known token names; values within allowed ranges; contrast passes in light and dark |
| UI designer                | Copy, direction        | `LayoutTree`: approved components and their settings at three widths      | Only registered components; all approved copy placed, word for word                     |
| Design interpreter (PR 13) | A Figma frame, as data | `LayoutTree` draft, and a list of what it could not match                 | Only registered components; no text added or lost                                       |

**Each client project needs its own tokens.** Today `tokens.json` describes the studio's own interface, so using it directly would make every client's site look like the studio. The proposal is that it keeps defining the token names and default values, and that each project stores its own approved values as versions. Layouts may only use token names, never raw colours or sizes. This extends an existing architecture decision, so it needs the owner's approval.

**The component library is still small.** It has only buttons, form fields and status labels. PR 7 adds about ten page sections, such as a hero, features, testimonials and contact.

## Claude API integration

**The current gateway is a sound base, and it needs seven changes.** Its code was reviewed against Anthropic's current documentation. It has not yet received a real answer.

| Area                | What exists                                                                      | What the review found                                                                                                                                                                              | Proposed change                                                                                                   |
| ------------------- | -------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Structured outputs  | Answers follow a JSON schema, then code checks them again                        | Anthropic [does not enforce](https://platform.claude.com/docs/en/build-with-claude/structured-outputs/schema-rules) text lengths or list maximums, and refuses schemas that nest inside themselves | Give a schema failure one correction attempt; describe the layout as a flat list where each item names its parent |
| Streaming           | None; answers are limited to 16,000 tokens                                       | The Python SDK requires streaming above about 21,000 tokens                                                                                                                                        | Stream inside the worker for long layouts. Show stage progress to people, never unchecked text                    |
| Retries             | The SDK tries 3 times, and the run is tried 4 times                              | Up to 12 requests for one answer during an outage                                                                                                                                                  | One SDK retry, and wait as long as Anthropic asks                                                                 |
| Refusals            | Anthropic can answer with a permitted fallback model; the model used is recorded | Works as documented, in simulation                                                                                                                                                                 | Also record the refusal category, without client text                                                             |
| Cost limit          | 2 million tokens per organization per month, checked before each call            | Runs in parallel can pass the limit by one call each, and cheap cached tokens count like normal ones                                                                                               | Reserve the cost before each call, and count money instead of tokens                                              |
| Missing key         | Refused in staging and production                                                | In development it retries silently                                                                                                                                                                 | Stop with a clear reason                                                                                          |
| Connection settings | Correct by default                                                               | Not strict enough for a hosted system                                                                                                                                                              | Accept only the official service outside development                                                              |

### Model strategy

**Start every agent on Claude Opus 5.6 at medium effort.** Anthropic calls it [the model to start with for most workloads](https://platform.claude.com/docs/en/models/opus-5-6/overview). Model and effort become a setting per agent, and change only when the evaluation supports it.

| Model                                                                               | Price per million tokens, in / out | Use                                                             |
| ----------------------------------------------------------------------------------- | ---------------------------------- | --------------------------------------------------------------- |
| Claude Opus 5.6                                                                     | $4 / $20                           | Default for all agents                                          |
| [Claude Sonnet 5.6](https://platform.claude.com/docs/en/models/sonnet-5-6/overview) | $2 / $10                           | Test on the brief and the copy; adopt it where quality is equal |

### Cost control

- **Per run:** a limit on calls and money. the suggestion is $5, above the estimated worst case.
- **Per organization:** the monthly limit, in money, with a warning at 80%.
- **Per project:** the cost so far, shown on the page.
- **At Anthropic:** a spending limit on the key itself, as the last barrier.
- **Evaluations:** the [Batch API](https://platform.claude.com/docs/en/about-claude/pricing) halves their price.
- **Caching:** expect little saving. The current instructions are about 265 words, probably below the 512-token minimum.

### Quality evaluation

About 20 invented briefs, in Portuguese and English, are scored on every prompt or model change. Code checks the rules, and you or another reviewer score the quality. It runs on demand, because it costs money.

## Python backend

The three services stay. The API and the worker remain Python 3.13 with FastAPI, Pydantic and LangGraph, and business rules stay outside the API routes.

| Package                  | What Phase 3 adds                                                                        |
| ------------------------ | ---------------------------------------------------------------------------------------- |
| `packages/schemas`       | A typed contract for each new output, chosen by its kind, and generated TypeScript types |
| `packages/agents`        | One definition per agent: role, input, output, prompt version and rules                  |
| `packages/prompts`       | One locked, versioned prompt per agent                                                   |
| `packages/orchestration` | Gateway changes, model settings per agent, cost limits                                   |
| `packages/workflows`     | The reusable three-step stage and the new flow                                           |
| `packages/persistence`   | Output links, cancelling, project tokens, Figma connections and deliveries               |
| `apps/api`               | Routes for cancelling, cost, downloads and Figma proposals                               |
| `apps/worker`            | Runs the old and new flows side by side                                                  |
| `infrastructure`         | Migrations that only add to the database, each with isolation rules                      |

The Figma plugin is a separate TypeScript package, because Figma plugins run in JavaScript. It holds no business rules; the Python backend validates everything it sends.

## LangGraph architecture

LangGraph decides what happens next. PostgreSQL holds the content, and the database, not the graph, decides what is approved. This separation already exists and stays.

### Orchestration flow

Every agent uses the same three steps, so adding one means describing it, not writing a new flow.

| Step             | What it does                                                                             | Then                                  |
| ---------------- | ---------------------------------------------------------------------------------------- | ------------------------------------- |
| `check_inputs`   | Confirms that the approved versions it will use are still the current ones               | Generate, or stop as out of date      |
| `generate`       | Looks for a saved result, otherwise calls the agent, checks the answer and saves a draft | Wait for a decision                   |
| `await_decision` | Pauses until a person decides; it does nothing else                                      | Next agent, a new version, or the end |

LangGraph [runs a paused step again from its start](https://docs.langchain.com/oss/python/langgraph/interrupts) when it resumes. That is why the pause has its own step, and why saving a draft must be safe to repeat. The current code already follows both rules.

### State

```python
class StudioState(TypedDict):
    stage: str               # the current stage, such as "copy"
    revision: int            # 1 to 3, counted per stage
    draft_id: NotRequired[str]
    inputs: dict[str, str]   # kind of work -> approved version id
    outcome: NotRequired[str]
```

The state holds identifiers and counters only. Client text and reviewers' comments stay in the tables protected by organization, and an existing test keeps checking this.

| Kept in                   | What                                              | Who can change it              |
| ------------------------- | ------------------------------------------------- | ------------------------------ |
| LangGraph checkpoints     | Position in the flow and identifiers              | Worker                         |
| `artifacts`               | Every version of every output                     | Nobody, once decided           |
| `approvals`               | Who decided, when and why                         | One final decision per version |
| `artifact_inputs` (new)   | Which approved versions each output was made from | Nobody; it is append-only      |
| `run_events`, `llm_usage` | History, tokens and cost                          | Nobody; they are append-only   |

### When things go wrong

| Situation                               | Behaviour                                                                                        |
| --------------------------------------- | ------------------------------------------------------------------------------------------------ |
| The worker stops                        | Another one continues from the last saved step and does not pay again for a saved draft (exists) |
| Anthropic is unavailable                | The run waits and tries again, then stops with a clear reason (exists)                           |
| Three versions are rejected             | The run ends, but earlier approved stages can be reused by a new run (new)                       |
| Someone changes an approved brief later | Later stages are marked out of date; nothing is rewritten silently (new)                         |
| Someone cancels                         | The run stops and its draft can no longer be approved (new)                                      |
| A run was paused before the upgrade     | It finishes on the old flow, which stays available under its own name (new)                      |

### Human approval

- Owners, admins and editors decide. Viewers only read, as today.
- A decision applies to the exact version on screen and is final.
- Asking for changes needs a reason, which the agent receives.
- The database records the person and time, and refuses an approval without them.
- Neither an agent nor the Figma plugin can approve anything.

## Figma integration

**One small plugin of our own handles both directions.** The person using it opens it in Figma; it is not a background sync.

```mermaid
flowchart LR
  approved["Studio: approved version"] --> draws["Plugin: draws the design"] --> page["Figma: editable page"]
  page --> edits["Figma: designer edits it"] --> sends["Plugin: sends the changes"] --> draft["Studio: draft, checked by code"]
  draft --> gate{{"A person approves"}} --> approved
```

### AI Design Studio to Figma

1. A person approves the layout in the studio.
2. They open the plugin and connect it with a one-time code from the project page.
3. The plugin fetches that approved version and draws it.
4. The studio records the Figma file, the version and what was created.

| In the studio          | In Figma                               |
| ---------------------- | -------------------------------------- |
| Project tokens         | Variables and text styles              |
| Approved components    | Figma components, reused on every page |
| Layout at three widths | Three frames with auto layout          |
| Approved copy          | Editable text                          |

Every element keeps the identifier of its studio version. A newer version is drawn on a new page, so a designer's edits are never overwritten.

### Figma to AI Design Studio

**Returning changes to a linked design.** The plugin compares the page with the version it came from and sends only the differences: text, tokens, section order and component settings. Code checks them, and they become a new draft that a person approves. If the studio has a newer approved version, the changes are held and both versions are shown side by side.

**Starting from an existing design.** The person selects a frame. The plugin sends its structure, text and styles as data. Code matches what it recognizes, and the design interpreter suggests components for the rest. The result is a draft with a list of what could not be matched, such as free drawings and effects.

Text from Figma is treated as untrusted, exactly like a client's brief.

### Why a plugin

| Route                        | Writing to Figma                                                                                                                            | Reading from Figma                                                                                                                               |
| ---------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Our plugin** (recommended) | Yes, with [variables](https://developers.figma.com/docs/plugins/working-with-variables)                                                     | Yes                                                                                                                                              |
| Figma's web API              | [Variables only, Enterprise only](https://developers.figma.com/docs/rest-api/variables-endpoints)                                           | Possible, but Figma's example gives a full seat [6 file reads a month](https://developers.figma.com/docs/rest-api/rate-limits/) on Starter files |
| Figma's MCP server           | [Professional or higher](https://developers.figma.com/docs/figma-mcp-server/write-to-canvas); use from a server like ours is not documented | Not needed                                                                                                                                       |

Later, with a Professional plan, [Figma's notifications](https://developers.figma.com/docs/rest-api/webhooks-events/) could tell the studio that a file changed. They arrive after up to 30 minutes without edits.

### What each Figma plan allows

| Need                                              | Plan                                                                                                                                                              |
| ------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Run the plugin yourself, in the Figma desktop app | [Any plan](https://help.figma.com/hc/en-us/articles/360042786733-Register-a-Plugin-for-development)                                                               |
| Light and dark modes in one Figma file            | [Professional or higher](https://help.figma.com/hc/en-us/articles/15343816063383-Modes-for-variables); on Starter only the light theme is drawn                   |
| Share the plugin privately with a team            | [Organization or Enterprise](https://help.figma.com/hc/en-us/articles/4404228629655-Create-internal-plugins-for-an-organization)                                  |
| Offer it to customers                             | [Any plan](https://help.figma.com/hc/en-us/articles/360042293394-Publish-classic-plugins-to-the-Figma-Community), published in Figma's Community after its review |

### Connection security

Today browsers never call our API directly. The plugin changes that, because [plugins only reach servers that accept any origin](https://developers.figma.com/docs/plugins/making-network-requests/). The proposal is a few dedicated addresses on the web service that pass requests to the API, which stays private.

- The one-time code lasts 10 minutes and works once.
- It gives the plugin an 8-hour pass for one project. The pass can be revoked and is stored only in protected form.
- The plugin acts with the person's current role. It can read approved work and propose drafts, but never approve.
- It never holds an Anthropic, Supabase or database key, and never uses the browser's session.

For your own use, this works against the studio on your computer. Other people need the hosted version.

### Recommended sequence

1. **Connection and a small trial,** to prove the plugin on the owner's account.
2. **Studio to Figma,** because it is simpler and creates the identifiers the return trip needs.
3. **Returning changes** to a linked design.
4. **Starting from an existing design,** the least predictable part, so it comes last.

## Protections that stay

Every pull request must keep all 191 existing tests passing, including these guarantees.

| Protection                                                 | How Phase 3 keeps it                                                           |
| ---------------------------------------------------------- | ------------------------------------------------------------------------------ |
| Approved work cannot be changed or deleted                 | New kinds of output use the same table, rules and recovery procedure           |
| Approvals need a person, a time and, for changes, a reason | No new way to approve is added                                                 |
| Organizations cannot see each other                        | Every new table gets isolation rules and tests that try to break them          |
| Only the worker holds the Anthropic key                    | Unchanged; the build still checks that the API image has no Anthropic software |
| Paused workflows hold no client content                    | The existing test is extended to every stage                                   |
| Prompts cannot change unnoticed                            | New prompts are versioned and locked too                                       |

## Roadmap

Fourteen pull requests in four stages. You approve each merge, and each stage ends with a decision from you.

### Stage A: Real Claude

| PR                | Builds                                                                                             | Accepted when                                                                          | Automated tests                                                                              |
| ----------------- | -------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| 1. Gateway fixes  | The two defects, clearer retries and refusals, stricter connection settings, aligned phase numbers | An over-long answer is corrected once; a missing key stops the run with a clear reason | Over-long and malformed answers, missing key, refused settings, retry count and waiting time |
| 2. Evaluation set | 20 invented briefs, scoring, and one command for a live run                                        | A live run reports quality, cost and time; it never runs in GitHub's checks            | Scoring on stored answers; proof that normal tests make no paid call                         |

**Decision A:** you read the real briefs and accept their quality. If they are weak, we improve the prompt before adding agents.

### Stage B: Standalone product

| PR                               | Builds                                                                                   | Accepted when                                                                  | Automated tests                                                                             |
| -------------------------------- | ---------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------- |
| 3. Cost limits and cancelling    | Limits per run and in money, cost per project, cancel button                             | Parallel runs cannot pass the limit; a cancelled draft cannot be approved      | Runs racing for the last budget; cancelling while queued, running and paused                |
| 4. Multi-stage engine            | The three reusable steps, output links, out-of-date marking, starting from approved work | A run survives a restart at every step, and runs paused on the old flow finish | Stop and restart at each step; changed inputs; old flow; isolation of new tables            |
| 5. Site strategist               | Agent, prompt, review screen                                                             | Every goal in the brief is covered by a section                                | Each rule, one correction, revision and approval in the browser                             |
| 6. Copywriter                    | Agent, prompt, review screen                                                             | Copy matches the plan, in Portuguese and English                               | Invented numbers, wrong sections, length limits, both languages                             |
| 7. Component library and preview | About ten page sections and a safe preview                                               | Sections work at three widths and by keyboard                                  | Accessibility checks, screenshots at three widths, unknown components refused               |
| 8. Art director                  | Agent, project tokens, sample screen                                                     | Each project has its own approved tokens, with readable contrast               | Unknown names, out-of-range values, contrast in light and dark, separation between projects |
| 9. UI designer                   | Agent, layout review, download                                                           | The full first workflow works from brief to approved preview                   | Whole workflow in the browser; missing or altered copy; invalid layouts                     |

**Decision B:** you complete one landing page yourself with real Claude. This is the first usable product.

### Stage C: Figma-connected

| PR                         | Builds                                                                         | Accepted when                                                       | Automated tests                                                              |
| -------------------------- | ------------------------------------------------------------------------------ | ------------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| 10. Plugin connection      | One-time code, limited pass, and a trial that draws one variable and one frame | The trial works on the owner's Figma account                        | Reused, expired and revoked codes; other projects refused; approving refused |
| 11. Studio to Figma        | Variables, components, frames and text                                         | An approved page appears editable in Figma, linked to its version   | Drawing against a simulated Figma; repeat delivery keeps earlier pages       |
| 12. Returning changes      | Differences, conflict view, draft for approval                                 | An edit in Figma becomes a draft, and nothing approved changes      | Each kind of change, conflicts, hostile text, oversized files                |
| 13. Starting from a design | Frame import and the design interpreter                                        | A simple existing page becomes a draft, with unmatched parts listed | Sample frames, lost or added text, unknown elements                          |

**Decision C:** you complete a round trip on a real Figma file. Automated tests simulate Figma, so each of these PRs also needs a short manual check there.

### Stage D: Test environment

| PR                     | Builds                                                                                   | Accepted when                                                          | Automated tests                                                                                |
| ---------------------- | ---------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- |
| 14. Hosting safeguards | Strict connection and key settings, safe first start with several workers, release steps | The full workflow runs in a hosted test environment with invented data | Unsafe settings refused; two workers starting together; the three images started as one system |

PR 14 can move earlier if you want to use the studio online sooner. It must come before any hosted database.

## Cost and risks

**About $1.15 of Claude usage per project, as a first estimate.** It assumes 6,000 tokens in and 6,000 out per call, on Claude Opus 5.6. No real call has been measured, so PR 2 replaces these numbers.

| Item                                                             | Calls | Estimate                      |
| ---------------------------------------------------------------- | ----- | ----------------------------- |
| One call                                                         | 1     | $0.14                         |
| Typical project: five agents and three revisions                 | 8     | $1.15                         |
| Worst case: every stage uses three versions, each corrected once | 30    | $4.32                         |
| Full evaluation: 20 briefs, five agents                          | 100   | $14, or $7 with the Batch API |
| Projects per month within today's 2 million token limit          |       | About 20                      |

| Risk                                                              | How the plan handles it                                                                     |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| Real answers are weaker than the simulated ones                   | Decision A comes before any new agent                                                       |
| Instructions hidden in a brief or a Figma file                    | Agents have no tools; code checks every answer; a person approves each stage                |
| Invented facts in the copy                                        | Code checks numbers against the brief; other claims depend on the person approving          |
| Every site looks alike                                            | Project tokens and several variants per section; judged at Decision B                       |
| The Figma plugin does not work as expected on the owner's account | A trial in PR 10, before the larger work                                                    |
| Figma imports are incomplete                                      | Unmatched parts are listed, and import comes last                                           |
| Privacy                                                           | Anthropic keeps what is sent to Opus 5.6 for 30 days, so this phase uses invented data only |

## What blocks production

Phase 3 does not make the platform ready for clients. The [Foundation Completion Report](../reports/foundation-completion-report.md) explains each item.

| Blocker                                                                | Closed in                     |
| ---------------------------------------------------------------------- | ----------------------------- |
| Real Claude quality is unproven                                        | Stage A                       |
| `main` is unprotected, and repository security settings are incomplete | Now, by the owner             |
| Connection and key settings not strict enough for hosting              | PR 1 and PR 14                |
| No hosted Supabase, hosting, domain, secret store or release process   | Stage D                       |
| No email sender                                                        | Before the first outside user |
| No way to erase a client's data; no backups or rehearsed restore       | Phase 5                       |
| Sign-up, usage limits and organization ownership need tightening       | Phase 5                       |
| No monitoring or alerts                                                | Phase 5                       |
| No external security review or client data terms                       | Phase 5                       |
| Website code generation and publishing                                 | Phases 4 and 5                |

## Readiness assessment

**READY WITH CONDITIONS.** The foundation is solid enough to start Phase 3: all 191 tests pass, the application starts, and approved work is protected. It is not ready for production or real clients.

| Condition                                                                                             | From                | Before              |
| ----------------------------------------------------------------------------------------------------- | ------------------- | ------------------- |
| Authorize Phase 3. The recommendation is to authorize Stage A only (PRs 1 and 2)                      | Owner               | Any work            |
| Protect `main` on GitHub                                                                              | Owner               | First merge         |
| Create an Anthropic key with a spending limit, and put it only in `apps/worker/.env` on your computer | Owner               | Live run in PR 2    |
| Accept the quality of real briefs                                                                     | Owner               | PR 3                |
| Agree that each project has its own tokens                                                            | Owner               | PR 8                |
| Prove the plugin on the owner's Figma account                                                         | Owner and developer | PR 11               |
| Finish the hosting safeguards                                                                         | Developer           | Any hosted database |
| Use invented data only                                                                                | Everyone            | Throughout Phase 3  |

The live runs happen on the owner's computer, because the key stays there.

When this proposal was written, nothing had been implemented. The status at the top says what has happened since.
