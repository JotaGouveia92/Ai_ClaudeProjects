# Architecture

## What the platform has to do

Turn a client's brief into a finished website through specialised AI agents, for many client organizations at once, with a person approving each stage. Three properties drive the design:

- **One organization must never see another's work,** even when application code has a bug.
- **Agent output is untrusted until it is validated,** and final only once a person approves it.
- **Work takes minutes to days.** Runs wait for people, so they must survive restarts and deploys.

## System

```mermaid
flowchart LR
  B[Browser] -->|HttpOnly session cookie| W[web<br/>Next.js server]
  W -->|person's access token| A[api<br/>FastAPI]
  W --> S[Supabase Auth]
  A -->|public keys| S
  A -->|studio_api role, RLS| D[(PostgreSQL)]
  K[worker<br/>LangGraph] -->|studio_worker role, RLS| D
  K -.->|only if AI_PROVIDER=anthropic| C[Claude API]
```

The browser talks only to the Next.js server. The API and worker never call each other: the API queues a run in PostgreSQL and the worker claims it.

| Process  | Holds                                                 | Cannot do                                                         |
| -------- | ----------------------------------------------------- | ----------------------------------------------------------------- |
| Browser  | Nothing readable by scripts                           | Reach the API, database or Claude                                 |
| `web`    | Session cookies in transit, Supabase publishable key  | Reach the database or Claude                                      |
| `api`    | Password for `studio_api`                             | Call Claude (no key, no SDK installed), bypass row level security |
| `worker` | Password for `studio_worker`, Anthropic key if chosen | Bypass row level security, read a tenant without naming it        |

The Supabase secret key, which bypasses row level security, is used nowhere. The API and worker also refuse to work through a database login that bypasses it.

## Packages

Dependencies point one way, and `import-linter` fails the build when they do not:

`worker → orchestration → workflows → agents → prompts → schemas`

- `agents` is pure definition and validation. It knows a `StructuredLLM` protocol, not Anthropic.
- `workflows` decides order and approval gates. It reaches storage through a `WorkflowServices` protocol.
- `orchestration` implements both protocols, and is the only package that imports the Anthropic SDK.
- `api` may not import any of these. Its routes may not import the database driver either: they call services, which hold the business rules.

## Tenancy

An organization is the tenant. People join through memberships with a role: owner, admin and editor can write, viewer can only read. Isolation has four layers:

1. **Service checks** give people a clear answer. Another tenant's data answers 404, so ids cannot be probed.
2. **Row level security** runs in every query. A transaction sets who is asking, and policies look up membership. With nothing set, queries return no rows.
3. **Column grants** limit writes. The API role cannot change a token limit, a membership, the text of a brief or a deliverable's status, even in its own organization.
4. **Composite foreign keys** include the organization id, so a row cannot reference another tenant's project.

Tables live in a `studio` schema that Supabase's Data API does not expose, and its public roles have no privileges there. The worker's one cross-tenant operation is a database function that claims the next run and returns two ids.

`tests/test_tenant_isolation.py` attacks the database directly, below the application code. It also fails if a new table arrives without row level security.

## The guided steps

A run goes through six specialists: creative brief, research, page plan, page copy, visual direction, page layout. Each stage checks that the work it builds on is approved, generates one version, and waits for a person, up to three versions. The database refuses a deliverable whose approved sources are missing, records what each one was made from, and later work is marked out of date when a source gets a newer approved version. See [ADR 0011](adr/0011-guided-steps.md) [ADR 0012](adr/0012-copy-and-visual-direction.md) for copy and direction, and [ADR 0014](adr/0014-page-layout.md) for the layout.

An approved visual direction fills the design system template with one client's values. The web app serves them as a stylesheet that reaches only elements marked with that version's id, so no client affects another or the studio. See [ADR 0013](adr/0013-client-design-systems.md). The art director starts from a library of palettes, font pairings, component styles and complete looks, calm or bold, and adapts it to the client. People can browse it at `/studio/library`. See [ADR 0015](adr/0015-design-library.md).

People can paste material into a project until the research is approved. It is untrusted client text, isolated by organization like everything else.

## A run, step by step

```mermaid
stateDiagram-v2
  [*] --> queued: person submits a brief
  queued --> running: worker claims it
  running --> awaiting_approval: draft saved
  awaiting_approval --> queued: person decides
  running --> queued: temporary failure, retried later
  running --> succeeded: last stage approved
  running --> failed: not recoverable
  succeeded --> [*]
  failed --> [*]
```

- **Starting is idempotent.** The form carries a key, so a double click starts one run.
- **Claims are leases.** The worker renews its lease while it works. If it dies, another worker takes over from the last checkpoint. A worker that lost its lease cannot write.
- **Steps do not repeat paid calls.** Each step looks for its own earlier result before calling Claude.
- **State holds ids, not content.** LangGraph checkpoints have no row level security, so client content stays in tenant tables. That includes a reviewer's comment, which the next step loads by itself. A test searches the checkpoint tables for client text.
- **Decisions cannot be lost.** Deciding and pausing lock the same row, so a decision made while the worker is still pausing resumes the run.
- **Failures are sorted.** Outages and rate limits retry up to four times with growing delays, or longer when Anthropic asks for it, up to an hour. The queue does all the retrying, so one attempt is one request. Refusals, a missing key, a spending limit, spent budgets and data the database cannot store stop at once with a stable code, so none of them is paid for twice. An invalid answer gets one correction, then stops.
- **A person approves what they see.** A project can have several runs waiting. The page pairs each approval with the version it belongs to, and shows them all.

## Agents

An agent is an `AgentSpec`: role, typed input, typed output, prompt version and at least one validation rule. An agent without rules cannot be constructed. Every call goes through the same path:

1. Validate the input.
2. Check the organization's monthly token limit.
3. Call Claude with the output schema enforced by the API.
4. Record token use, including for answers that turn out unusable.
5. Check the stop reason, validate against the Pydantic model, then run the agent's own rules.
6. If the answer breaks its schema or a rule, send the problems back once. If the next answer is also wrong, stop. Anthropic does not enforce text lengths or list maximums, so an answer over a limit is caught here.

Client text is sent as data in the user message, never mixed into the system prompt. The current agent has no tools, so text that tries to instruct it has nothing to act on. The interface renders agent output as plain text.

**Provider.** `AI_PROVIDER` defaults to `local`, a free simulator on the same computer, and no client for a paid service is created. A key alone does not change that. Simulated outputs are labelled on screen.

**Model.** With `AI_PROVIDER=anthropic`, the default is `claude-opus-5-6` at medium effort, set by `ANTHROPIC_MODEL`. Anthropic keeps requests to this model for 30 days, which belongs in your privacy terms with clients. Server-side fallback is on: if a safety classifier declines a request, Anthropic retries it on another permitted model, and the model that answered is stored with the result.

## Deliverables

Every output is a numbered version that records its model, prompt version and run. Database triggers make content immutable from creation, make decisions final, and refuse deletes and truncation. They also stop the table owner's mistakes, though an owner can remove them on purpose. A revision is a new version. Prompts work the same way: released files are locked by hash, and the worker refuses to load an edited one.

**Decisions.** A draft waits behind a pending approval, which is a request and not an approval. Deciding means `approved` or `rejected`, and a rejection needs a reason. The API contract checks this and so do database constraints. The database stamps the person and the time, then sets the deliverable's status to match. No service role can set that status itself, and a mismatch between the two is refused for every role.

**Recovery.** An organization owner or admin can bring an earlier approved version back as a new version. The history stays, and a permanent record names who did it, when and why. [recovery.md](recovery.md) has the procedures, the limits of the database owner and the safeguards production needs.

Because deletion is blocked, removing a client's data on request needs a deliberate, audited procedure. It is in phase 5 of the plan and must exist before real clients use the platform.

## Contracts

Pydantic models in `packages/schemas` are the source. FastAPI publishes them as OpenAPI, and TypeScript types are generated from that, so a changed field breaks the web build instead of a customer's page. Unknown fields and null characters, which PostgreSQL cannot store, are rejected. Errors use one shape (RFC 9457) with a stable `code` and a request id. CI regenerates everything and fails on a difference.

## Design system and Figma

`packages/design-system/tokens/tokens.json` is the canonical source, in the W3C design token format that Figma tools exchange. It generates the CSS variables and Tailwind theme. Tailwind's own palette, type scale, radii and container widths are removed, so a class outside the system does nothing. A test rejects arbitrary values in components and pages, and checks contrast in light and dark themes.

Figma follows the file, not the other way round. The sync itself is phase 3: a job that writes the tokens to Figma variables, and proposes a designer's Figma changes as a pull request.

## Security summary

- **Tokens:** asymmetric signatures only (ES256 or RS256), with issuer, audience and expiry checked.
- **Browser:** per-request nonce policy with no inline scripts, HttpOnly SameSite cookies, no framing, no cross-origin API access.
- **Secrets:** one environment file per process. Outside development the worker needs its own key and accepts only Anthropic's official address. A refused setting is reported without its value. The web build scans every file a browser downloads for keys. Logs are redacted by field name and by pattern.
- **Abuse:** 64 KB request limit, three active runs per organization, a monthly token limit, three owned organizations per person, idempotency keys.
- **Supply chain:** lockfiles enforced, install scripts blocked by default, CI actions pinned by commit, containers run unprivileged and read-only.

## Observability

Logs are JSON with request, organization, run and trace ids. The API stores its trace context on the run, so a browser request and the worker's later Claude calls share one trace. Spans carry model, prompt version, token counts and timing, never prompts or outputs. Set `OTEL_EXPORTER_OTLP_ENDPOINT` to export them.

Run events and token use are append-only tables, which gives people a timeline and finance a ledger that does not depend on logs.

## Known limits

- Restoring an earlier version works through the API and has no button yet.
- The page polls every three seconds while an agent works. Event streaming is planned for phase 3.
- Inviting members, cancelling a run and archiving a project have no interface yet.
- The token limit is checked before each call, so runs in parallel can pass it by a few calls.
- Sign-up is open, so the organization limit holds per email address, not per human being.
- There is no per-person rate limit in the API. Put one at the edge before a public launch.
