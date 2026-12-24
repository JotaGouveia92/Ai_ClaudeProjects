# 11. Each specialist is a stage with its own approval

**Status:** accepted, 2026-12-24

**Context.** The brief is now followed by research and a page plan, and more specialists come later. The owner approves every stage personally, wants approved work left alone, and allows no payment of any kind in this build.

**Decision.** A new workflow, `site_design`, runs one stage per specialist. Each stage is the same three steps: check that the work it builds on is approved, generate, wait for a person. Each allows three versions. Adding a specialist means adding one entry to a list. The first workflow, `landing_page`, keeps its name and its steps so that runs paused in it can finish.

- **Provenance.** `artifact_sources` records which approved versions each deliverable was made from. The database refuses research or a page plan without the approved work it needs, whatever the application does.
- **Out of date.** When a source has a newer approved version, later deliverables are marked. The mark is worked out on reading, and nothing is rewritten: a person decides whether to start again.
- **Material.** People paste text into `project_materials`, at most 20 pieces of 8,000 characters. It can be added until the research is approved, and a second version of the research sees what was added after the first.
- **Provider.** `AI_PROVIDER` chooses who answers. It defaults to `local`, the free simulator, in every environment, and then no client for a paid service is even created. A key alone changes nothing. The browser tests refuse to start with any other value. Every simulated output is labelled on screen.

**Consequences.** The whole path runs for free, in Portuguese and English. The simulator writes other languages in English, and it records a change request instead of carrying it out. Material and provenance are append-only, so pasted text cannot be removed until the audited erasure procedure of phase 5 exists; the form says so. Apply the migration and deploy the API, the worker and the web app together, because an older worker does not know the new workflow.

**Rejected.** One workflow run per stage: simpler graphs, but the order of approvals would live in the application instead of one place. Rewriting later stages when a brief changes: it would alter approved work without asking.
