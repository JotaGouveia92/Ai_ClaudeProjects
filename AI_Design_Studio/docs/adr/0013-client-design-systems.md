# 13. One design system template, with each client's own values

**Status:** accepted by the owner, 2026-12-24. Extends [ADR 0005](0005-canonical-tokens.md)

**Context.** `tokens.json` describes the studio's own look. Used as it is, every client's site would look like the studio. The owner asked for a template that adapts to each client.

**Decision.**

- **Shared:** `tokens.json` still defines every token name, and the studio's values. The template is a set of page sections in `packages/design-system/src/sections`, each in two or three versions, that use token names only.
- **Per client:** colours in both themes, fonts, text sizes, corners and density, taken from the project's visual direction. There is no new table: the approved, versioned artifact already is the client's design system, so a change is a new version and an approved one stays as it was.
- **Delivery:** the web app turns one version into a stylesheet at `/studio/…/theme/<version>`. Its rules apply only inside elements marked with that version's id. It is behind the same sign-in and organization check as the project, and holds nothing but checked colours, numbers and names from fixed lists.
- **Density** is a choice of three levels. The design system holds the sizes, so an agent never sets one.
- **Width:** sections respond to the element around them, not to the window. A preview at phone width is therefore the real phone layout.

**Consequences.** Two clients, or two versions, can be on one page without mixing. A new section or version is available to every client at once. Fonts are still limited to the one in the repository and the visitor's own. Directions made before density existed count as `regular`. Pictures are labelled places until the client supplies them. The sample on the review screen now uses real sections and replaces the SVG drawing of ADR 0012.

**Rejected.** Inline styles or a `<style>` element: the content security policy blocks the first, and a page's nonce no longer matches after navigating inside the app. A copy of the design system per client: fixes would have to be repeated in each.
