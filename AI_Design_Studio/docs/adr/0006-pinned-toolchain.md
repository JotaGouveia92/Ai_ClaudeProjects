# 6. TypeScript 5.9 and ESLint 9 for now

**Status:** accepted, 2026-12-23

**Context.** TypeScript 7 and ESLint 10 are current. `typescript-eslint` accepts TypeScript below 6.1, `openapi-typescript` accepts only 5.x, and Next.js's ESLint plugins do not all support ESLint 10.

**Decision.** Use the newest versions every tool supports: TypeScript 5.9 and ESLint 9.

**Consequences.** Type checking is slower than TypeScript 7 would be. Move up when both tools support it.
