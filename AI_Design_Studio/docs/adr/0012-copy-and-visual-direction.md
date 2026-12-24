# 12. A visual direction is a set of values for known token names

**Status:** accepted, 2026-12-24. What it left open, and its way of drawing the sample, are settled by [ADR 0013](0013-client-design-systems.md)

**Context.** The copywriter and the art director join the guided steps. The art director has to be precise enough for a designer to build from, without inventing values that bypass the design system. The owner also wants, later, a design system template that adapts to each client.

**Decision.**

- **Copy** has one text per section of the approved plan, in the same order. Code rejects numbers and quotations that the approved work does not contain, and requires the approved call to action. Facts nobody supplied are listed as missing.
- **A visual direction** holds a concept, principles linked to the research, guidance on space and images, and values for token names that already exist in `tokens.json`. No other name is accepted, and sizes, corners and fonts stay within fixed ranges. Every text and control pair must meet WCAG AA contrast in the light and the dark theme. Status colours keep the design system's values.
- **The sample** on the review screen shows the approved words in the proposed look. It is drawn as SVG with colours as attributes, so the studio's own tokens, the ban on inline styles and the content security policy all stay as they are.
- **Fonts** are Instrument Sans, which is already in the repository, or the visitor's own system fonts. Neither needs a licence, a download or a payment.

**Not decided.** Nothing applies these values. They are stored with the approved version as a proposal for one project, and [ADR 0005](0005-canonical-tokens.md) is unchanged: `tokens.json` remains the only source for what the studio renders. Giving each client project its own token values changes that decision, so it goes to the owner with the proposal for step 6, together with the design system template. Because the names match, an approved direction can then fill the template without being rewritten.

**Consequences.** Adding a colour to a direction means adding a token first. A project that finished before these stages existed is offered a new start. The rules catch unsupported numbers and quotations, not every unsupported claim: a person still reads the copy.

**Rejected.** Free-form colours and styles from the art director: they could not be checked or reused. Overriding the studio's CSS variables for the sample: it needs inline styles, which the content security policy blocks.
