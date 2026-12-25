# CAYA Travel

Site, design system and iconography for **CAYA Travel**, a Portuguese online travel agency (RNAVT 13678) founded by Inês and Bruno.

> A tua viagem. O nosso cuidado.

## What's in here

| Folder | What it is |
|---|---|
| `site/` | The finished static site: Home, Sobre, Viagens, Contactos and the four legal pages (Condições Gerais, Ficha Informativa, Política de Privacidade, Reclamações). Plain HTML and JS, no build step needed. |
| `source/canvas/` | The page sources from the Claude design canvas (`*.dc.html`): Home, Sobre, Viagens, Contactos, plus the shared Header and Footer. |
| `source/legal/` | The legal pages' official text (`content.py`) and the generator that turns it into canvas pages with the design system's legal-page template (`gen_legal.py`). |
| `source/build/` | The script that turns the canvas sources into `site/`, and the site's small scripts: page runtime, navbar and page transitions (`navanim.js`), scroll reveal (`scrollfx.js`). |
| `design-system/` | Colour and type tokens (`tokens.json`, `tokens.css`), component docs and previews for desktop, tablet and mobile, and the brand guide (`README.md`). |
| `design-system/icons/` | The 48-icon family. `svg/` holds the final icons: crisp, filter-free vectors that are ready to use. `source/` holds the masters with the hand-cut filter, and `gen_icons.py` is the generator. |

## Run the site locally

```bash
cd site
python3 -m http.server 8000
# open http://localhost:8000
```

## Notes

- **Domain.** The canonical links, `sitemap.xml`, `robots.txt` and social previews use `https://cayatravel.pt/`. If the site goes live at another address, change `SITE` in `source/build/build.py` and rebuild, or edit those files directly.
- **SEO and accessibility.**
  - Every page has a title, a description, Open Graph tags and `TravelAgency` structured data.
  - Contactos also has `FAQPage` structured data.
  - There is a skip link, visible focus rings, and colours that meet WCAG AA contrast.
  - Animations respect `prefers-reduced-motion`.
- **Design-system previews.** The component previews load images from the artifact's asset store (`/_blob/…`), so they only show in the Claude design system viewer. The icons and site images are also included here as plain files.
- **Build script paths.** `build.py` uses absolute paths from the workspace where it was written. Adjust the paths at the top before you run it elsewhere.
