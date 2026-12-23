# 4. LangGraph for flow, the Anthropic SDK for calls

**Status:** accepted, 2026-12-23

**Context.** LangGraph gives persisted state and approval pauses. LangChain's model wrappers add a layer that has to learn each new Claude model before it sends valid requests.

**Decision.** LangGraph runs the workflow. A small gateway calls Claude through the official SDK, with schema-enforced output, metering and error sorting in one place. Agents depend on a one-method protocol.

**Consequences.** New Claude features are available as soon as the SDK has them, and tests replace one method. We maintain about 150 lines that LangChain would otherwise provide.

**Rejected.** Claude Managed Agents, which would also host the loop. Its session history is stored outside our database, and the approval gates and versioned deliverables here need to live beside tenant data. Revisit it for the build stage in phase 4.
