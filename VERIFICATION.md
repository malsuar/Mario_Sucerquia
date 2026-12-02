# Verification · 2026-12-02

## Passed

- Generated English and Spanish content successfully using Python 3.9.
- Parsed all 42 supplied BibTeX entries, preserving exact original citations.
- Catalogue classification: 26 journal articles, 1 correction, 9 conference contributions, 4 software records, 1 dataset and 1 thesis. These catalogue types are separate from SciX's refereed classification.
- Checked unique DOM IDs, one primary heading per language, labels for all filter controls, internal anchor targets, and all referenced local downloadable assets.
- Compared every annual metrics row against the original SciXplorer CSV; verified 42 total and 28 refereed records.
- Checked JavaScript syntax with Node 24.22.3.
- Executed interaction logic against a small DOM fixture using the actual shipped JavaScript: initial six-record limit, show-all control, combined year/type filtering, title search, empty search results, accent-insensitive author search and chart series switching.
- Generated a 1200 × 630 PNG social preview.

## Publication and browser verification

- GitHub Pages deployed the new website successfully at https://malsuar.github.io/Mario_Sucerquia/.
- Confirmed the live English and Spanish pages in the browser.
- Visually reviewed the desktop homepage; tested system switching, publication search and the refereed-series chart control.
- Replaced the obsolete Jekyll Docker check with a reproducible static-site validation workflow.
- The public CV PDF was explicitly approved for publication on 2026-12-02 and is linked from both language editions. The original local source filename remains ignored by Git.

## Optional or unverified

- Production dependency installation and Astro compilation. The terminal cannot resolve external hosts and npm is unavailable in this environment. No claim is made that an Astro build has passed.
- Mobile viewport and comprehensive browser accessibility audit remain unverified. Desktop visual review and primary interactions passed on the live site.
- No additional repository creation or account changes are required: the existing GitHub Pages repository was updated, preserving its history.

GitHub source was published through the connected GitHub integration; no credentials are stored in the repository.
