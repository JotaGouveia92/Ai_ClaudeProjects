# 10. Agents run on a local provider until a real model is authorized

**Status:** accepted, 2026-12-24

**Context.** Stage B adds agents faster than they can be judged with a paid model, and the owner wants to build and test everything without spending money. Agents already know only the `StructuredLLM` interface, not who answers it.

**Decision.** `LocalProvider` implements that interface with one plain function per agent, which rearranges the agent's own input. Its answers pass through the same schemas and rules as a real model's. Outputs are stored with the model name `local-deterministic`. An agent without a local function fails, and nothing falls back to a paid provider. An import rule keeps network clients and provider SDKs out of `studio_orchestration.providers`, and `conftest.py` blocks connections outside this computer in every Python test.

**Consequences.** A whole workflow can be built, repeated exactly and tested for free. The local provider proves that the steps, contracts and rules fit together. It says nothing about the quality of research or strategy, and the prompts stay untested until the owner authorizes a run with a real model. The worker still uses the Claude gateway: choosing a provider arrives with the multi-stage workflow, in B3. A second real provider needs an adapter beside this one, and the error types now in `gateway.py` moved to a neutral module first.

**Rejected.** Recorded answers per test case. They are closer to real output, but only work for briefs recorded in advance, so nobody could try the product with their own.
