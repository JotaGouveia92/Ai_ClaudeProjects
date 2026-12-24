# 15. A library of looks to start from, and sections that adjust

**Status:** accepted, 2026-12-24. Builds on [ADR 0013](0013-client-design-systems.md) and [ADR 0014](0014-page-layout.md)

**Context.** Every client had a different design system in principle, but the art director started each one from nothing, with three font families, and each section had two or three fixed versions. Very different businesses ended up with pages that looked related. The owner asked for ready-made components, fonts and palettes, and for sections that can serve any client, in a calm and in a bold intensity.

**Decision.**

- **One library file**, `design_library.json` in `studio_schemas`, holds palettes (light and dark), font pairings, component styles, and starting points that combine them for a kind of business. The agents, the web app and the tests read that same file. Loading it checks that every part a starting point names exists, and the tests check every palette for contrast.
- **A starting point is not a result.** The art director receives the library, may adapt or ignore it, and returns complete values as before. The direction only notes where it began. Changing the library never changes a stored direction.
- **Intensity** is part of a direction. In the brief, a person can ask for calm or bold, or leave it to the art director; code checks that the request was followed. Some section versions are for bold pages only.
- **Sections adjust** through a fixed list of options: tone, heading size, alignment, columns, picture side, and a strip of the client's drawing. The catalog says which options each version has, and the web tests check that by rendering them.
- **A tone renames colours.** Inside a toned area the same names (`foreground`, `primary`, `border`) hold other values, in `styles.css`. Strong tones use one checked pair for all text, so no combination of section and tone can become unreadable. Areas with different tones stand beside each other, never inside one another.
- **Bold headlines fit by rule.** Their size comes from the longest word, the length of the text and the width of the page, so a long word shrinks instead of being cut off.
- **Drawings** (waves, arcs, wheel and others) belong to the design system and take the client's colours. They stand where no picture has been supplied yet and are never presented as the client's own pictures.
- **Fonts** are served by the studio from npm packages under the SIL Open Font License. Nothing is requested from a font service.

**Consequences.** Every new field is optional or has a default, so directions and layouts stored before still validate and keep their look. A new palette or starting point is an entry in the file. A new font needs its package, an import and an entry in `theme.ts`. The font rules add to the one stylesheet, but a browser only downloads the families a page uses.

**What this rests on.** The owner asked for the library and approved the visual direction and the two intensities from images. The contents are the studio's own professional judgement: which kinds of business it covers, the 20 palettes, the font pairings and the drawings. No user research or test with real clients supports them yet. So the library is reference material: the art director decides from the business first, may use none of it, and says which starting point it used.

**Rejected.** Free values for each section, such as any colour or size: that would lose the contrast guarantee and the shared system. A table in the database for the library: it is the studio's own, changes with the code, and holds nothing of any client.
