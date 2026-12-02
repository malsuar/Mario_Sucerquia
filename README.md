# Mario Sucerquia · Personal academic website

Live target: **https://malsuar.github.io/Mario_Sucerquia/**

English and Spanish academic portfolio with a research-system explorer, searchable bibliography, an ORCID academic-profile link and dated SciXplorer metrics. Custom academic adaptation of Astro Cactus; the upstream MIT notice is retained in `LICENSE-Cactus`.

## Current publishing setup

This repository already has GitHub Pages enabled. The deployable static pages are tracked at the repository root (`index.html`, `es/`, `assets/`, `.nojekyll`). They use the same content and assets as the Astro edition and need no dependency installation to render.

After changing content, regenerate the served files with Python 3.9+:

```sh
python3 scripts/prepare_pages.py
```

Commit the regenerated files with the source changes. The existing GitHub Pages publishing setup handles deployment. Do not claim a new deployment succeeded until the Pages run or public site has been checked.

## Optional Astro development

Requires Node 24+, npm and Python 3.9+.

```sh
npm install
npm run dev
npm run build
```

Astro compilation is a separate optional build path; the current static deployment does not require it. The canonical URL and base path for both paths live in `data/site.json`.

## Update content

- Replace `export-bibtex.bib` with a fresh export. Exact original citations are retained.
- The PDF CV is not published. The website links to the existing public ORCID profile; publishing a PDF copy requires separate approval for that exact file and destination.
- Update the bilingual biography, teaching and research text in `scripts/build_content.py`.
- Metrics are a dated snapshot in `data/metrics.json`. Preserve the source query, date and scope. Update the original annual CSV and JSON together; do not infer citation history or mix query scopes. Headline figures are read from JSON; the explanatory prose also needs updating for a new snapshot.
- Source provenance and limitations are documented in `data/sources.md`.

## Accessibility

Semantic landmarks, labelled controls, keyboard focus, a skip link and a chart data-table alternative are included. Content is readable without JavaScript. No autoplay animations are used, and reduced-motion preferences are respected. Orbital illustrations are explicitly schematic; theoretical objects are not presented as confirmed detections.

The social preview is a 1200 × 630 PNG, reproducible on macOS with `swift scripts/social-card.swift`.
