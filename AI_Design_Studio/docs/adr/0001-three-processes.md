# 1. Separate web, API and worker processes

**Status:** accepted, 2026-12-23

**Context.** Agent work takes minutes and waits for people. The Anthropic key must stay away from anything that faces the internet.

**Decision.** Next.js serves the browser, FastAPI serves Next.js, and a worker runs agents. The API and worker communicate only through PostgreSQL. The API image does not contain the Anthropic SDK or any agent code.

**Consequences.** A compromised API cannot spend on Claude directly, and slow agent work cannot exhaust web capacity. There are three things to deploy instead of one, and the browser cannot call the API directly, so every new feature needs a server-side call in Next.js.
