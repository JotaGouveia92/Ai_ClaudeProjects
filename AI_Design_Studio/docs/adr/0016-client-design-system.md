# 16. One set of components and more ways to open a page, in every client's look

**Status:** proposed, 2026-12-24. Waits for the Product Owner's review. Builds on [ADR 0014](0014-page-layout.md) and [ADR 0015](0015-design-library.md)

**Context.** The owner asked for a design system that is the base for client sites. The library already had palettes, fonts, looks and page sections, but only three components (button, field, status) and openings that differed little in composition. The owner's references include a sheet of components, eight wireframe openings and a whole page on a computer and a phone.

**Decision.**

- **Components** cover what a small business site needs: buttons, tags, form fields, choices, rows that open, list entries, notes, and finding the way. They use token names only, so each one follows the client's look. They are the browser's own controls underneath and need no script.
- **Eight openings** come from the owner's wireframes and are drawn again with our tokens: `frame`, `stairs`, `between`, `woven`, `slant`, `divide`, `arch`, `seal`. They work calm and bold.
- **Seven section versions:** `offer.leading`, `offer.strip`, `offer.folded`, `proof.portraits`, `gallery.strip`, and a new kind, `facts`, for figures. Code checks that every item of a `facts` block has a figure in its title.
- **A picture's place** is marked with a cross and what it should show, in the client's colours.
- **A long word shrinks** a calm headline too, so it can no longer run into the picture beside it.
- **One page shows it all** in any look: `/studio/library/<look>/parts`.
- The Trade, bold look uses stripes in place of the wheel, after the owner rejected the wheel in a studio example. Stored directions keep theirs.

**Consequences.** The UI designer receives the new blocks through the catalog, with no change to its prompt. Layouts stored before keep their sections; closed questions now show a plus sign, picture places show a cross, and a calm headline with a long word can be smaller.

**Left out.** Payment marks and country flags, which belong to others and depend on the client. Star ratings, which invite invented scores. A contact form section: where its answers go is not decided. Figma: the components are not there yet, and code remains the source.

**What this rests on.** The owner's references and professional judgement. No client or visitor has tested it.
