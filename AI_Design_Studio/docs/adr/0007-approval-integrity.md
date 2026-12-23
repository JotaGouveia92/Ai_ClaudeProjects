# 7. The database owns decisions, and recovery only adds rows

**Status:** accepted, 2026-12-23

**Context.** Approved work is what a client signed off and what later stages build on. Its protection and the validity of a decision depended partly on application code. There was no defined way to bring approved work back.

**Decision.**

- A deliverable's status follows its approval. Services may record a decision, but no service role may write the status itself. The database applies it, and stamps the person and the time.
- Constraints reject an incomplete decision, a rejection without a reason, and a deliverable whose status differs from its recorded decision. They apply to every role.
- Approved work, decisions and audit tables cannot be changed, deleted or truncated.
- Restoring an earlier approved version copies it into a new version, with its own approval and an audit record. Only organization owners and admins can do it. Nothing is overwritten.
- Rows lost to an owner-level accident come back through one owner-only function, which writes the audit record in the same transaction.
- Services refuse to work through an administrator's login, because it would bypass all of this.

**Alternatives.** Reopening or overwriting an old version is simpler to show but destroys history. A second copy of approved work in the same database would share the fate of the first, since the same owner controls both, so off-site backups cover that case.

**Consequences.** A decision takes one statement and cannot be half recorded. Erasing a client's data must be a designed procedure (phase 5). The database owner can still remove any protection on purpose: [recovery.md](../recovery.md) states the limits and the safeguards production needs.
