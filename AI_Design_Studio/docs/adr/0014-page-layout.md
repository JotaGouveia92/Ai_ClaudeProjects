# 14. A page layout chooses template sections and holds none of the page's words

**Status:** accepted, 2026-12-24. Builds on [ADR 0012](0012-copy-and-visual-direction.md) and [ADR 0013](0013-client-design-systems.md)

**Context.** The UI designer turns the approved plan, copy and visual direction into a page. It must not change what was approved, invent components, or produce code that would have to run.

**Decision.**

- **A layout is a list of choices.** For each section of the approved copy: one block of the template, such as `hero.split`, what each picture should show, and why. It also names the header, the footer, the business, and the section where buttons lead. A block name comes from a fixed list, and there is no field for a style, a colour or a piece of markup.
- **Words stay in the copy.** The web app joins the layout with the exact versions of the plan, copy and direction it was made from, so a layout cannot alter a text.
- **Rules in code:** every section once and in order; a block with a list exactly where the copy has one, so no approved word is dropped; the right number of pictures; one opening; testimonials only from words found in the evidence; the business's name as the approved work writes it.
- **One catalog** in `studio_schemas.layout` says what each block is for and what it shows. The agent receives it with every request. `pnpm contracts` writes it to a file, and the web tests render every block to check that it is true.
- **Preview** is the real page made of the real sections, on a screen of its own at phone, tablet and desktop width. Links lead only to places on the same page.

**Consequences.** A new block needs an entry in the catalog, and the tests fail until it has one. A design the template cannot express is not possible: the designer says so in its questions, and the template grows instead. Pictures are still labelled places. Where the last button leads outside the page, such as a form, is decided when the site is built.

**Rejected.** A free tree of components and properties, as first planned: it allows many pages that are broken or off the system, and none that the sections cannot already make. Generated HTML: it would have to be cleaned or run in a sandbox.
