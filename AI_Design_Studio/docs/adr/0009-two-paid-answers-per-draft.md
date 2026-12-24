# 9. Two paid answers per draft, across all attempts

**Status:** accepted, 2026-12-24

**Context.** ADR 8 promised that a call is never paid for more than twice. That held within one attempt. When the first answer broke a limit and the service then failed during the correction, the queue started the step again and paid for a new first answer, on each of its four attempts.

**Decision.** Before each call, the worker counts the answers this run has paid for since its last saved draft. After two, the run stops with `draft_answer_limit_reached`. The count comes from the usage ledger, so it holds across attempts, restarts and workers.

**Consequences.** A draft costs at most two answers, and a new version starts a new count. A retry after an outage still asks for a fresh answer, not a correction, because the earlier problems are not kept. An outage can cost five requests in the worst case: four attempts, and one answer paid for before it. A request that fails without an answer is not in the ledger, so it is not counted.

**Rejected.** Keeping the problems for the next attempt. The worker cannot read the run's history, and the checkpoints have no row level security, so it would need a new table for a rare case.
