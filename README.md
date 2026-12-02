# Mario Sucerquia · Personal academic website

Live target: **https://malsuar.github.io/Mario_Sucerquia/**

English and Spanish academic portfolio with a research-system explorer, searchable bibliography, a downloadable CV and dated SciXplorer metrics. Custom academic adaptation of Astro Cactus; the upstream MIT notice is retained in `LICENSE-Cactus`.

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
- The approved public CV is `public/assets/Mario-Sucerquia-CV.pdf`. Replace that file, then regenerate the static pages. The original local source PDF is ignored by Git.
- Update the bilingual biography, teaching and research text in `scripts/build_content.py`.
- Curate category membership by BibTeX key in `data/research-topics.json`. The complete Research reading lists and topic filters are generated from these assignments; journal articles and other resources are labelled separately.
- Metrics are a dated snapshot in `data/metrics.json`. Preserve the source query, date and scope. Update the original annual CSV and JSON together; do not infer citation history or mix query scopes. Headline figures are read from JSON; the explanatory prose also needs updating for a new snapshot.
- The four SciX visualisations use original exports in `data/scix/2026-12-02/`, processed by `scripts/scix_visuals.py`. Keep their query and snapshot date together. The paper-network CSV contains group summaries and principal references, not individual-paper edges; the site does not fabricate those edges. Author links are calculated from shared paper IDs in the author-network export.
- Source provenance and limitations are documented in `data/sources.md`.

## Accessibility

Semantic landmarks, labelled controls, keyboard focus, a skip link and a chart data-table alternative are included. Content is readable without JavaScript. No autoplay animations are used, and reduced-motion preferences are respected. Orbital illustrations are explicitly schematic; theoretical objects are not presented as confirmed detections.

The social preview is a 1200 × 630 PNG, reproducible on macOS with `swift scripts/social-card.swift`.
