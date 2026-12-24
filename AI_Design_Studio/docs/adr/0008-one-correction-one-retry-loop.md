# 8. One correction per answer, and one place that retries

**Status:** accepted, 2026-12-24. The limit on paid answers is completed by [ADR 9](0009-two-paid-answers-per-draft.md).

**Context.** Claude's API follows a JSON schema but does not enforce text lengths or list maximums. An answer over a limit therefore reached our own validation, and ended the run without a second chance. Separately, the SDK retried inside each of the queue's attempts, so an outage could cost up to 12 requests, and a missing key looked like an outage.

**Decision.** An answer that breaks its schema is treated like one that breaks an agent's rule: the problems go back to the agent once. Both kinds share that single correction, so a call is never paid for more than twice. The run queue does all the retrying, and waits as long as Anthropic asks, up to an hour. Only what a wait can fix is retried. A missing key, a spending limit and a refusal stop the run with their own code.

**Consequences.** An outage costs at most four requests, and every wait is visible in the run's history. A short network fault now costs a wait of 15 seconds, where the SDK would have tried again within one. The problems sent back name the field and the limit, and never enter an exception message, because LangGraph stores those in checkpoints that have no row level security.

**Rejected.** One SDK retry inside each attempt. It doubles the requests, and holds a worker for as long as Anthropic asks it to wait.
