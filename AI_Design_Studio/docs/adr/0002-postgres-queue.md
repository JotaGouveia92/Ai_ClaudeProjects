# 2. PostgreSQL is the queue

**Status:** accepted, 2026-12-23

**Context.** Runs must survive restarts, start exactly when their row is saved, and never be worked on twice at once.

**Decision.** Workers claim rows with `for update skip locked`, hold a renewable lease, and prove they still hold it before each write. LangGraph checkpoints go to the same database.

**Consequences.** Queueing a run and saving it are one transaction, and there is no broker to operate or secure. Pickup takes up to the poll interval (two seconds). Agent runs are few and long, so this is far from PostgreSQL's limits. If volume changes that, only `claim_next_run` and the worker loop need replacing.

**Rejected.** Redis or SQS (a second system that can disagree with the database). LangGraph Platform (client content and state would leave our tenancy controls).
