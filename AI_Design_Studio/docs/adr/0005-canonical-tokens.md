# 5. One token file is the design source

**Status:** accepted, 2026-12-23. Extended by [ADR 0013](0013-client-design-systems.md): client projects have their own values for the same names

**Context.** Figma and code drift apart when both can be edited, and AI-generated pages drift faster.

**Decision.** `tokens.json` in the W3C design token format is canonical. Code is generated from it now, and Figma variables will be in phase 3. Tailwind's default palette and scales are removed.

**Consequences.** A designer's change becomes a reviewed pull request. Common Tailwind classes such as `text-3xl` or `bg-red-500` do nothing here, which surprises people once. shadcn/ui components are adapted to our tokens when added.
