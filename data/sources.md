# Content provenance

- `Curriculum_VitaeDec2026.pdf`: appointments, education, teaching, mentoring, professional email, ORCID. Do not copy self-assessed language levels or application-specific draft notes to the website.
- `export-bibtex.bib`: publication metadata, DOI, arXiv, author lists. Publication status here supersedes the older accepted/submitted labels in the CV when journal volume and DOI are supplied.
- https://malsuar.wixsite.com/mario-sucerquia: professional biography and research interests.
- https://nicolascuello.github.io/Stellar-MADE/: project context, team membership and mentoring; consulted 2026-12-02.
- SciXplorer author search supplied by Mario: live Papers, Citations and Indices tables consulted 2026-12-02. Annual counts downloaded with the Papers CSV control and preserved in `data/scix-papers-2026-12-02.csv`.

## Bibliometric scope

The SciXplorer snapshot contains 42 records, 28 classified as refereed, 355 total citations, 351 citations to refereed records, and h-index 11. These are query-level figures, not a fully disambiguated ORCID result. Annual totals sum to the same snapshot. The BibTeX file is a separate catalogue and must not be forced to match these counts. Corrections, software, datasets, theses and conference contributions remain separately labelled. Citation data must not be inferred from publication counts.

No per-paper citation values or citation history were retrieved. Do not fabricate these or derive h-index from incomplete data. Metrics are a dated snapshot, not automatically refreshed. Any future API token must be a GitHub Actions secret; never ship it to browsers or commit it.

## Design and code

Custom academic adaptation of Astro Cactus, downloaded from https://github.com/chrismwilliams/astro-theme-cactus on 2026-12-02 (version 8.3.0). Retains its Astro foundation and theme initialisation component; the presentation, research explorer, bibliography and metrics components are custom. Upstream MIT notice is preserved in `LICENSE-Cactus`.

Research diagrams are schematic, not integrations or measured systems. No pictures of third parties are reused. Publication topic assignments are editorial categories, not SciX network clusters.

## Tides and planetary disruption · 2026-12-02

The fourth atlas category and its three related papers were requested by Mario. The repeated observational-signatures link is included only once. Descriptions were checked against the primary abstracts at https://arxiv.org/abs/2505.18941, https://arxiv.org/abs/2601.12501 and https://arxiv.org/abs/2507.11693. TOI-2109b is described as constraining tidal dissipation and possible orbital decay; it is not presented as a confirmed planetary disruption. The other papers model disruption observables and volatile transfer, respectively.

Mario explicitly requested publication of his CV PDF on 2026-12-02. The exact provided PDF is served as `assets/Mario-Sucerquia-CV.pdf`, with the authoritative public copy in `public/assets/`. The original local source is not committed separately.

## Expanded Research reading lists · 2026-12-02

Research categories are explicitly curated by BibTeX key in `data/research-topics.json`. Each card lists every journal article assigned to that category, newest first. Corrections, theses, software, datasets and conference contributions are labelled as related resources. Shared-topic articles can appear in more than one category. The atlas reading list and publication filters use the same assignments. The tidal-evolution category also includes the 2021 article on orbital decay of ultra-short-period planets; unrelated planetary dynamics records remain available in the full catalogue.

Research heading supplied by Mario: “Gravity connects bodies. Light tells stories.” Spanish edition: “La gravedad conecta cuerpos. La luz cuenta historias.”

## Native SciX visualisations · 2026-12-02

Source query: `author:"M. Sucerquia"`, astrophysics discipline. Original downloads are preserved in `data/scix/2026-12-02/` and served with each visualisation. The interface adapts these exports to the website design; it is not an embedded/live SciX application.

- `word-cloud.csv`: 100 terms. The frequency view uses the column named `Total Occurrences` in the export, while the specificity view uses `Idf`. The original `Record Count` column is also preserved. These scores are not citation measures; case variants are not silently merged.
- `paper-network.csv`: 5 groups, totalling 24 records, with labels, principal reference IDs, citations and download counts. The complete search contains 42 records. The export does not include per-paper membership or a reference-edge list, so the website shows selectable group summaries and links to the full SciX paper network. It does not derive citation links from title similarity.
- `author-network.csv`: 33 coauthors (the query author is not a CSV row). Colours use the supplied collaboration-group IDs. Paper lists are all subsets of the 42-record results export. The graph centres the query author; optional coauthor links require at least two intersecting listed paper IDs. Names and aliases remain as exported.
- `results-graph.csv`: all 42 query records, with publication month, title, citations and recent read counts. Total exported citations equal 355, independently matching the metrics snapshot. The SciX Results Graph labels the read series as a 90-day count. Unknown publication days are not invented; the website plots publication month.

Each view has a source CSV, accessible table and link back to the matching SciX visualisation. Primary method descriptions: https://scixplorer.org/scixhelp/actions-scix/ and https://ui.adsabs.harvard.edu/help/actions/visualize. The native UI and exports were inspected directly; the graphs are dated snapshots.
