"""Accessible visualisations from native SciX CSV exports, without an API token."""
from __future__ import annotations

import csv
import html
import json
from pathlib import Path
import shutil
from urllib.parse import quote, urlencode

ROOT = Path(__file__).resolve().parents[1]
DATE = '2026-12-02'
QUERY = 'author:"M. Sucerquia"'
EXPORTS = ('word-cloud.csv', 'paper-network.csv', 'author-network.csv', 'results-graph.csv')


def scix_url(view: str) -> str:
    return 'https://scixplorer.org/search/' + view + '?' + urlencode({'q': QUERY, 'd': 'astrophysics'})


def prepare_data() -> dict:
    source = ROOT / 'data/scix' / DATE
    target = ROOT / 'public/assets/scix'
    target.mkdir(parents=True, exist_ok=True)
    rows = {}
    for name in EXPORTS:
        with (source / name).open() as stream:
            rows[name] = list(csv.DictReader(stream, skipinitialspace=True))
        shutil.copyfile(source / name, target / name)
    concepts = [dict(term=r['Word'], frequency=int(r['Total Occurrences']),
                     specificity=float(r['Idf']), record_count=int(r['Record Count'])) for r in rows['word-cloud.csv']]
    groups = [dict(id=r['group'], label=r['label'].split(','), papers=int(r['paper_count']),
                   references=r['top_references'].split(','), citations=int(r['citations']),
                   downloads=int(r['download count'])) for r in rows['paper-network.csv']]
    authors = [dict(name=r['author'], group=r['group'], papers=r['papers'].split(','),
                    citations=int(r['citation count']), downloads=int(r['download count'])) for r in rows['author-network.csv']]
    results = [dict(bibcode=r['bibcode'], date=r['pubdate'][:7], title=r['title'],
                    reads=int(r['read_count']), citations=int(r['citation_count'])) for r in rows['results-graph.csv']]
    assert len({p['bibcode'] for p in results}) == len(results) == 42
    assert sum(p['citations'] for p in results) == 355
    assert all(set(a['papers']) <= {r['bibcode'] for r in results} for a in authors)
    assert all(g['papers'] > 0 for g in groups)
    data = dict(date=DATE, query=QUERY, concepts=concepts, groups=groups, authors=authors, results=results)
    (target / 'visualisations.json').write_text(json.dumps(data, ensure_ascii=False, indent=2))
    return data


def render_explorer(lang: str, data: dict, base: str) -> str:
    def tr(en, es): return es if lang == 'es' else en
    esc = html.escape
    headings = dict(concepts=tr('Concept cloud', 'Nube de conceptos'),
                    papers=tr('Paper network', 'Red de artículos'),
                    authors=tr('Author network', 'Red de autores'),
                    results=tr('Results graph', 'Gráfico de resultados'))
    query_url = lambda word: 'https://scixplorer.org/search?' + urlencode({'q': QUERY + ' AND "' + word + '"', 'd': 'astrophysics'})
    concepts = sorted(data['concepts'], key=lambda x: (-x['frequency'], x['term']))[:40]
    maximum = max(c['frequency'] for c in concepts)
    cloud = ''.join(f'<a href="{esc(query_url(c["term"]))}" target="_blank" rel="noopener" class="concept-word" style="font-size:{.9 + 1.65*(c["frequency"]/maximum)**.5:.3f}rem">{esc(c["term"])}</a>' for c in concepts)
    cloud_rows = ''.join(f'<tr><th scope="row">{esc(c["term"])}</th><td>{c["frequency"]}</td><td>{c["specificity"]:.3f}</td></tr>' for c in sorted(data['concepts'],key=lambda x:-x['frequency']))
    result_rows = ''.join(f'<tr><th scope="row"><a href="https://scixplorer.org/abs/{quote(p["bibcode"])}">{esc(p["title"])}</a></th><td>{p["date"]}</td><td>{p["citations"]}</td><td>{p["reads"]}</td></tr>' for p in data['results'])
    author_rows = ''.join(f'<tr><th scope="row">{esc(a["name"])}</th><td>{len(a["papers"])}</td><td>{a["citations"]}</td></tr>' for a in sorted(data['authors'],key=lambda a:-len(a['papers'])))
    group_rows = ''.join(f'<tr><th scope="row">{g["id"]}: {esc(", ".join(g["label"]))}</th><td>{g["papers"]}</td><td>{g["citations"]}</td></tr>' for g in data['groups'])
    def source_link(view, filename):
        return f'<div class="scix-source-links"><a href="{esc(scix_url(view))}" target="_blank" rel="noopener">{tr("Open in SciX", "Abrir en SciX")}</a><a href="{base}assets/scix/{filename}">{tr("Download source CSV", "Descargar CSV original")}</a></div>'
    def accessible_table(headers, rows, caption):
        cells = ''.join('<th scope="col">' + h + '</th>' for h in headers)
        return f'<details class="scix-data-table"><summary>{tr("Accessible data table", "Tabla de datos accesible")}</summary><div class="scix-table-scroll" tabindex="0"><table><caption>{caption}</caption><thead><tr>{cells}</tr></thead><tbody>{rows}</tbody></table></div></details>'
    tabs = ''.join(f'<button type="button" data-scix-tab="{key}" aria-controls="scix-{key}" aria-pressed="{str(key == "concepts").lower()}">{label}</button>' for key,label in headings.items())
    raw_json = json.dumps(data, ensure_ascii=False).replace('<', '\\u003c')
    return f'''
<div class="scix-explorer" id="scix-explorer">
  <div class="scix-intro"><h3>{tr('Explore the connections.', 'Explora las conexiones.')}</h3><p>{tr('Concepts, shared references and collaborations in the SciX author search.', 'Conceptos, referencias compartidas y colaboraciones en la búsqueda de autor de SciX.')}</p></div>
  <div class="scix-tabs js-only" role="group" aria-label="{tr('Choose a visualisation', 'Elegir una visualización')}">{tabs}</div>
  <section class="scix-view" id="scix-concepts" data-scix-view="concepts" aria-labelledby="scix-concepts-title">
    <div class="scix-view-heading"><div><h4 id="scix-concepts-title">{headings['concepts']}</h4><p>{tr('Terms from titles and abstracts. Select a term to explore it within the same author search.', 'Términos de títulos y resúmenes. Selecciona uno para explorarlo dentro de la misma búsqueda de autor.')}</p></div>
    <div class="scix-controls js-only"><label for="scix-concept-order">{tr('Order', 'Orden')}<select id="scix-concept-order"><option value="frequency">{tr('Frequency', 'Frecuencia')}</option><option value="specificity">{tr('Specificity (IDF)', 'Especificidad (IDF)')}</option></select></label><label for="scix-concept-limit">{tr('Terms', 'Términos')}<select id="scix-concept-limit"><option>40</option><option>60</option><option>100</option></select></label></div></div>
    <div class="concept-cloud" id="scix-cloud">{cloud}</div>
    <p class="scix-caption">{tr('Size follows the selected exported score. Frequency and IDF are separate views; neither is a citation measure.', 'El tamaño sigue la puntuación exportada seleccionada. Frecuencia e IDF son vistas distintas; ninguna mide citas.')}</p>
    {source_link('concept_cloud','word-cloud.csv')}
    {accessible_table([tr('Term','Término'),tr('Exported frequency','Frecuencia exportada'),'IDF'],cloud_rows,tr('Concept-cloud export','Exportación de la nube de conceptos'))}
  </section>
  <section class="scix-view" id="scix-papers" data-scix-view="papers" aria-labelledby="scix-papers-title">
    <div class="scix-view-heading"><div><h4 id="scix-papers-title">{headings['papers']}</h4><p>{tr('Groups found by SciX from shared references. Select a group to inspect its principal references.', 'Grupos identificados por SciX a partir de referencias compartidas. Selecciona uno para consultar sus referencias principales.')}</p></div></div>
    <div class="scix-chart-grid"><div class="scix-chart-scroll" id="scix-paper-chart"></div><aside class="scix-detail" id="scix-paper-detail" aria-live="polite"></aside></div>
    <p class="scix-caption">{tr('The export contains 5 groups covering 24 records, within a 42-record search. This is a group summary; the full paper-level network remains available in SciX.', 'La exportación contiene 5 grupos que abarcan 24 registros, dentro de una búsqueda de 42. Esta es una síntesis por grupos; la red completa de artículos está disponible en SciX.')}</p>
    {source_link('paper_network','paper-network.csv')}
    {accessible_table([tr('Group and SciX terms','Grupo y términos de SciX'),tr('Records','Registros'),tr('Citations','Citas')],group_rows,tr('Groups exported by SciX','Grupos exportados de SciX'))}
  </section>
  <section class="scix-view" id="scix-authors" data-scix-view="authors" aria-labelledby="scix-authors-title">
    <div class="scix-view-heading"><div><h4 id="scix-authors-title">{headings['authors']}</h4><p>{tr('Coauthors and shared publications in the SciX network export. Select an author to inspect the listed papers.', 'Coautores y publicaciones compartidas en la exportación de SciX. Selecciona un autor para consultar los trabajos listados.')}</p></div>
    <div class="scix-controls js-only"><label for="scix-author-limit">{tr('Authors shown','Autores visibles')}<select id="scix-author-limit"><option value="12">12</option><option value="33">{tr('All 33','Los 33')}</option></select></label><label class="scix-check"><input type="checkbox" id="scix-author-edges">{tr('Show shared-paper links','Mostrar enlaces por trabajos compartidos')}</label></div></div>
    <div class="scix-chart-grid"><div class="scix-chart-scroll" id="scix-author-chart"></div><aside class="scix-detail" id="scix-author-detail" aria-live="polite"></aside></div>
    <p class="scix-caption">{tr('The exported network lists 33 coauthors. Colours retain SciX group IDs; optional links connect authors sharing at least two listed papers. Name variants are preserved.', 'La red exportada incluye 33 coautores. Los colores conservan los grupos de SciX; los enlaces opcionales unen autores con al menos dos trabajos compartidos. Se conservan las variantes de nombres.')}</p>
    {source_link('author_network','author-network.csv')}
    {accessible_table([tr('Author','Autor'),tr('Listed papers','Trabajos listados'),tr('Citations','Citas')],author_rows,tr('Authors present in the SciX export','Autores presentes en la exportación de SciX'))}
  </section>
  <section class="scix-view" id="scix-results" data-scix-view="results" aria-labelledby="scix-results-title">
    <div class="scix-view-heading"><div><h4 id="scix-results-title">{headings['results']}</h4><p>{tr('Each point is a record. Compare citations or recent reads against publication date.', 'Cada punto es un registro. Compara sus citas o lecturas recientes con la fecha de publicación.')}</p></div>
    <div class="scix-controls js-only"><label for="scix-result-metric">{tr('Vertical axis','Eje vertical')}<select id="scix-result-metric"><option value="citations">{tr('Citations','Citas')}</option><option value="reads">{tr('Reads in the last 90 days','Lecturas en los últimos 90 días')}</option></select></label></div></div>
    <div class="scix-chart-grid"><div class="scix-chart-scroll" id="scix-result-chart"></div><aside class="scix-detail" id="scix-result-detail" aria-live="polite"></aside></div>
    {source_link('results_graph','results-graph.csv')}
    {accessible_table([tr('Record','Registro'),tr('Date','Fecha'),tr('Citations','Citas'),tr('90-day reads','Lecturas en 90 días')],result_rows,tr('All 42 search records','Los 42 registros de la búsqueda'))}
  </section>
  <p class="metric-note">{tr('Adapted from native SciX CSV exports, retrieved 2 December 2026. Author-name search; not ORCID-disambiguated. These are dated snapshots, not live feeds.', 'Adaptado de los CSV originales de SciX, consultados el 2 de diciembre de 2026. Búsqueda por nombre, sin desambiguación por ORCID. Son consultas fechadas, sin actualización en tiempo real.')}</p>
  <script type="application/json" id="scix-data">{raw_json}</script>
</div>'''
