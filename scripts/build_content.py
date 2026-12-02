"""Build the two language editions from a preserved BibTeX catalogue and dated metrics.

No credentials, browser requests or third-party Python packages are needed.
The --preview output uses the same content and assets as the Astro pages.
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
import re
import shutil
import unicodedata
from urllib.parse import urljoin
from scix_visuals import prepare_data, render_explorer

ROOT = Path(__file__).resolve().parents[1]
ESC = html.escape
METRICS = json.loads((ROOT / 'data/metrics.json').read_text())
SITE = json.loads((ROOT / 'data/site.json').read_text())
SCIENCE = 'https://nicolascuello.github.io/Stellar-MADE/'
SCIX = METRICS['url']
ORCID = 'https://orcid.org/0000-0002-8065-4199'
RESEARCH_TOPICS = json.loads((ROOT / 'data/research-topics.json').read_text())


def latex_plain(value: str) -> str:
    value = value.replace(r'\textquoteleft', '‘').replace(r'\textquoteright', '’')
    value = value.replace(r'\&', '&').replace(r'\_', '_').replace(r'\%', '%')
    value = value.replace(r'\i', 'i')
    accents = {"'": '\u0301', '`': '\u0300', '^': '\u0302', '~': '\u0303', '"': '\u0308'}
    value = re.sub(r'''\\(['`^~"])(?:\{([A-Za-z])\}|([A-Za-z]))''',
                   lambda m: unicodedata.normalize('NFC', (m[2] or m[3]) + accents[m[1]]), value)
    return re.sub(r'\s+', ' ', value.replace('{', '').replace('}', '').replace('~', ' ')).strip()


def read_bibtex() -> list[dict]:
    """Scan entries and nested/quoted values, retaining each exact original citation."""
    source = (ROOT / 'export-bibtex.bib').read_text()
    result = []
    for match in re.finditer(r'(?m)^@(\w+)\s*\{\s*([^,]+),', source):
        start, pos, depth = match.start(), match.end(), 1
        while pos < len(source) and depth:
            if source[pos] == '\\':
                pos += 2
                continue
            depth += (source[pos] == '{') - (source[pos] == '}')
            pos += 1
        raw = source[start:pos]
        fields = {}
        cursor = match.end() - start
        while cursor < len(raw) - 1:
            field_match = re.search(r'(\w+)\s*=\s*', raw[cursor:])
            if not field_match:
                break
            key = field_match[1].lower()
            cursor += field_match.end()
            opening = raw[cursor]
            if opening == '{':
                value_start = cursor + 1
                cursor += 1
                nesting = 1
                while cursor < len(raw) and nesting:
                    if raw[cursor] == '\\':
                        cursor += 2
                        continue
                    nesting += (raw[cursor] == '{') - (raw[cursor] == '}')
                    cursor += 1
                value = raw[value_start:cursor - 1]
            elif opening == '"':
                value_start = cursor + 1
                cursor += 1
                while cursor < len(raw):
                    if raw[cursor] == '\\':
                        cursor += 2
                    elif raw[cursor] == '"':
                        break
                    else:
                        cursor += 1
                value = raw[value_start:cursor]
                cursor += 1
            else:
                end = raw.find(',', cursor)
                if end == -1:
                    end = len(raw) - 1
                value = raw[cursor:end].strip()
                cursor = end + 1
            fields[key] = value
        title = latex_plain(fields.get('title', ''))
        source_kind = match[1].lower()
        kind = {'article': 'article', 'software': 'software', 'dataset': 'dataset',
                'inproceedings': 'conference', 'phdthesis': 'thesis'}.get(source_kind, 'other')
        if title.lower().startswith('correction:'):
            kind = 'correction'
        topics = [topic for topic, keys in RESEARCH_TOPICS.items() if match[2] in keys] or ['dynamics']
        journal_map = {r'\aap': 'Astronomy & Astrophysics', r'\apj': 'The Astrophysical Journal',
                       r'\apjl': 'The Astrophysical Journal Letters', r'\aj': 'The Astronomical Journal',
                       r'\mnras': 'MNRAS'}
        journal = fields.get('journal', fields.get('booktitle', fields.get('publisher', '')))
        journal = journal_map.get(journal, latex_plain(journal))
        authors = [latex_plain(author) for author in fields.get('author', '').split(' and ')]
        year = int(fields.get('year', '0'))
        assert title and year > 1900, f'Incomplete entry: {match[2]}'
        result.append(dict(id=match[2], title=title, year=year, authors=authors, journal=journal,
                           kind=kind, topics=topics, doi=fields.get('doi', ''),
                           arxiv=fields.get('eprint', '') if fields.get('archiveprefix', '').lower() == 'arxiv' else '',
                           adsurl=fields.get('adsurl', ''), raw=raw))
    assert len({p['id'] for p in result}) == len(result), 'Duplicate BibTeX keys'
    known_keys = {p['id'] for p in result}
    for topic, keys in RESEARCH_TOPICS.items():
        assert len(keys) == len(set(keys)), f'Duplicate entries in research category: {topic}'
        assert set(keys) <= known_keys, f'Unknown bibliography keys in category: {topic}'
    dois = [p['doi'] for p in result if p['doi']]
    assert len(set(dois)) == len(dois), 'Duplicate DOI'
    return sorted(result, key=lambda p: (-p['year'], p['kind'] != 'article', p['title']))


def orbital_svg(system: str, *, small: bool = False) -> str:
    common = '<circle cx="210" cy="155" r="3" class="planet" opacity=".3"/>'
    if system == 'multiple':
        drawing = '''<ellipse cx="210" cy="155" rx="164" ry="111" class="diagram-line"/>
        <ellipse cx="210" cy="155" rx="124" ry="82" class="diagram-line diagram-dash"/>
        <ellipse cx="210" cy="155" rx="54" ry="34" class="diagram-line"/>
        <path d="M210 27V283M32 155H388" class="diagram-line diagram-dash" opacity=".3"/>
        <circle cx="167" cy="135" r="15" class="star"/><circle cx="250" cy="175" r="10" class="star" opacity=".75"/>
        <circle cx="324" cy="75" r="7" class="planet"/>
        <circle cx="324" cy="75" r="13" class="diagram-line"/>
        <circle cx="89" cy="175" r="4" class="planet" opacity=".6"/>'''
    elif system == 'moons':
        drawing = '''<ellipse cx="210" cy="155" rx="150" ry="115" class="diagram-line diagram-dash"/>
        <ellipse cx="210" cy="155" rx="94" ry="71" class="diagram-line"/>
        <ellipse cx="210" cy="155" rx="63" ry="46" class="diagram-line"/>
        <circle cx="210" cy="155" r="27" class="planet"/>
        <path d="M192 137Q205 128 224 143" fill="none" stroke="var(--paper)" opacity=".4" stroke-width="3"/>
        <circle cx="287" cy="114" r="8" class="star"/>
        <circle cx="167" cy="189" r="5" class="planet"/>
        <path d="M287 114Q322 72 350 84" class="diagram-line diagram-dash"/>
        <circle cx="350" cy="84" r="3" class="star" opacity=".5"/>'''
    elif system == 'disruption':
        drawing = '''<ellipse cx="185" cy="155" rx="164" ry="108" class="diagram-line"/>
        <ellipse cx="126" cy="155" rx="86" ry="67" class="diagram-line diagram-dash"/>
        <circle cx="126" cy="155" r="31" class="star"/>
        <path d="M239 134C215 144 205 169 184 192C148 234 76 221 64 176C53 131 103 104 151 118" class="diagram-line"/>
        <path d="M239 134C218 131 202 126 186 121" fill="none" stroke="var(--blue)" stroke-width="3" opacity=".55"/>
        <ellipse cx="239" cy="134" rx="17" ry="11" transform="rotate(-20 239 134)" class="planet"/>
        <circle cx="211" cy="149" r="4" class="planet" opacity=".85"/>
        <circle cx="198" cy="164" r="3" class="planet" opacity=".65"/>
        <circle cx="183" cy="185" r="2.5" class="planet" opacity=".5"/>
        <circle cx="165" cy="204" r="2" class="planet" opacity=".4"/>
        <circle cx="302" cy="225" r="6" class="planet"/>
        <circle cx="302" cy="225" r="12" class="diagram-line"/>'''
    else:
        drawing = '''<ellipse cx="210" cy="155" rx="163" ry="110" class="diagram-line diagram-dash"/>
        <g transform="rotate(-28 210 155)">
        <ellipse cx="210" cy="155" rx="127" ry="42" class="diagram-line"/>
        <ellipse cx="210" cy="155" rx="112" ry="35" fill="none" stroke="var(--copper)" opacity=".5" stroke-width="9"/>
        <ellipse cx="210" cy="155" rx="97" ry="28" class="diagram-line"/>
        <circle cx="210" cy="155" r="38" class="planet"/>
        <path d="M83 155a127 42 0 0 0 254 0" fill="none" stroke="var(--copper)" stroke-width="3"/>
        </g><circle cx="355" cy="103" r="5" class="planet" opacity=".7"/>'''
    css = 'research-icon' if small else 'orbit'
    return f'<svg class="{css}" viewBox="0 0 420 310" aria-hidden="true">{common}{drawing}</svg>'


def publication_html(pub: dict, tr) -> str:
    kind_names = {'article': tr('Journal article', 'Artículo de revista'),
                  'correction': tr('Correction', 'Corrección'), 'software': 'Software',
                  'dataset': tr('Dataset', 'Datos'), 'conference': tr('Conference contribution', 'Congreso'),
                  'thesis': tr('Thesis', 'Tesis'), 'other': tr('Other', 'Otro')}
    authors = pub['authors']
    shown = authors if len(authors) <= 5 else authors[:4]
    authors_html = '; '.join(f'<strong>{ESC(a)}</strong>' if 'Sucerquia' in a else ESC(a) for a in shown)
    if len(authors) > 5:
        authors_html += '; et al.'
        if not any('Sucerquia' in a for a in shown):
            authors_html += tr(' (including M. Sucerquia)', ' (incluido M. Sucerquia)')
    url = f'https://doi.org/{pub["doi"]}' if pub['doi'] else pub['adsurl']
    title = f'<a href="{ESC(url)}">{ESC(pub["title"])}</a>' if url else ESC(pub['title'])
    links = []
    if pub['doi']:
        links.append(f'<a href="https://doi.org/{ESC(pub["doi"])}">DOI</a>')
    if pub['arxiv']:
        links.append(f'<a href="https://arxiv.org/abs/{ESC(pub["arxiv"])}">arXiv</a>')
    if pub['adsurl']:
        links.append(f'<a href="{ESC(pub["adsurl"])}">ADS / SciX</a>')
    search_string = f'{pub["title"]} {" ".join(authors)} {pub["journal"]} {pub["year"]} {pub["doi"]}'
    return f'''<article class="publication" data-year="{pub['year']}" data-kind="{pub['kind']}" data-topics="{' '.join(pub['topics'])}" data-search="{ESC(search_string, quote=True)}">
    <div class="pub-year">{pub['year']}</div><div><h3>{title}</h3>
    <p class="authors">{authors_html}</p><div class="pub-meta"><span>{ESC(pub['journal'])}</span><span class="badge">{kind_names[pub['kind']]}</span></div>
    <div class="pub-links">{' '.join(links)}</div><details><summary>BibTeX</summary><pre class="bibtex">{ESC(pub['raw'])}</pre>
    <button class="copy-button js-only" data-copy-bibtex>{tr('Copy citation', 'Copiar referencia')}</button> <span class="status" role="status"></span></details></div></article>'''


def research_links(records: list[dict], tr, *, resources: bool = False) -> str:
    """Use complete catalogue entries so research cards and filters stay in sync."""
    kind_labels = {
        'correction': tr('Correction', 'Corrección'),
        'software': 'Software',
        'dataset': tr('Dataset', 'Datos'),
        'conference': tr('Conference contribution', 'Congreso'),
        'thesis': tr('Thesis', 'Tesis'),
        'other': tr('Other', 'Otro'),
    }
    items = []
    for paper in records:
        url = f'https://doi.org/{paper["doi"]}' if paper['doi'] else paper['adsurl']
        label = f'{paper["title"]} · {paper["year"]}'
        link = f'<a href="{ESC(url)}">{ESC(label)}</a>' if url else ESC(label)
        kind = f'<span class="badge">{kind_labels[paper["kind"]]}</span>' if resources else ''
        items.append(f'<li>{link}{kind}</li>')
    return '<ul class="research-publications">' + ''.join(items) + '</ul>'


def build_body(lang: str, publications: list[dict], scix_data: dict) -> str:
    def tr(en, es): return es if lang == 'es' else en
    system_names = {'multiple': tr('Multiple stars', 'Estrellas múltiples'), 'moons': tr('Moons', 'Lunas'), 'rings': tr('Rings', 'Anillos'), 'disruption': tr('Disruption', 'Disrupción')}
    category_papers = {topic: [paper for paper in publications if topic in paper['topics'] and paper['kind'] == 'article'] for topic in system_names}
    category_resources = {topic: [paper for paper in publications if topic in paper['topics'] and paper['kind'] != 'article'] for topic in system_names}
    system_descriptions = {
        'multiple': tr('How do planets survive when their stars evolve? I study orbital stability, tidal evolution and the architectures of circumbinary systems.', '¿Cómo sobreviven los planetas cuando sus estrellas evolucionan? Estudio la estabilidad orbital, la evolución de mareas y las arquitecturas circumbinarias.'),
        'moons': tr('What happens to a moon as its planet migrates? I investigate satellite survival, tidal detachment and possible observational signatures.', '¿Qué le sucede a una luna cuando su planeta migra? Investigo su supervivencia, el desprendimiento por mareas y sus posibles señales observables.'),
        'rings': tr('Could a ring change the way we see a distant world? I model transit, scattered-light and polarimetric signatures of planetary rings.', '¿Podría un anillo cambiar cómo vemos un mundo distante? Modelo sus señales en tránsitos, luz dispersada y polarización.'),
        'disruption': tr('What happens as a giant planet approaches its star? I study tidal orbital evolution, the observable signatures of planetary disruption and the fate of the expelled gas.', '¿Qué sucede cuando un planeta gigante se acerca a su estrella? Estudio la evolución orbital por mareas, las señales observables de su disrupción y el destino del gas expulsado.')}
    explorer_graphics = ''.join(f'<div data-system-graphic="{key}" {"hidden" if key != "multiple" else ""}>{orbital_svg(key)}</div>' for key in system_names)
    explorer_buttons = ''.join(f'<button data-system-button="{key}" aria-pressed="{str(key == "multiple").lower()}" aria-controls="system-{key}">{label}</button>' for key,label in system_names.items())
    disruption_count = len(category_papers['disruption'])
    related_papers = f'''<details class="atlas-papers"><summary>{tr('Related papers', 'Artículos relacionados')} ({disruption_count})</summary>{research_links(category_papers['disruption'], tr)}</details>'''
    explorer_panels = ''.join(f'''<div id="system-{key}" data-system-panel="{key}" {"hidden" if key != "multiple" else ""}><h2>{tr('Tides & disruption', 'Mareas y disrupción') if key == 'disruption' else label}</h2><p>{system_descriptions[key]}</p>{related_papers if key == 'disruption' else ''}</div>''' for key, label in system_names.items())
    research_cards = []
    projects = [
        ('multiple', tr('A planet. More than one sun.', 'Un planeta. Más de un sol.'),
         tr('Binary tides and distant stellar companions reshape the orbits available to planets. My work connects this evolution with the architectures we can observe.', 'Las mareas binarias y las estrellas compañeras transforman las órbitas disponibles para los planetas. Mi trabajo conecta esa evolución con las arquitecturas observables.'),
         tr('The changing gravitational environment is part of the problem: stability boundaries evolve with the binary. In triple systems, a distant companion can also excite planetary eccentricity.', 'El entorno gravitatorio cambia: los límites de estabilidad evolucionan con la binaria. En sistemas triples, una estrella distante también puede excitar la excentricidad planetaria.'),
         ),
        ('moons', tr('The lives of distant moons.', 'La vida de las lunas lejanas.'),
         tr('From tidally detached ploonets to ringed cronomoons, I explore how satellites evolve and what their presence could reveal in astronomical observations.', 'Desde los ploonets desprendidos por mareas hasta las cronomoons con anillos, exploro la evolución de los satélites y sus posibles señales astronómicas.'),
         tr('Ploonets and cronomoons are theoretical scenarios, not confirmed detections. Dynamical modelling helps identify where such objects could survive and how to search for them.', 'Los ploonets y las cronomoons son escenarios teóricos, no detecciones confirmadas. Los modelos dinámicos ayudan a identificar dónde podrían sobrevivir y cómo buscarlos.'),
         ),
        ('rings', tr('Worlds beyond the silhouette.', 'Mundos más allá de la silueta.'),
         tr('Rings can alter a transit and scatter starlight. I develop models that link ring geometry and dynamics to photometric and polarimetric observables.', 'Los anillos pueden modificar un tránsito y dispersar luz estelar. Desarrollo modelos que conectan su geometría y dinámica con observables fotométricos y polarimétricos.'),
         tr('A ring signature depends on viewing geometry as well as physical properties. Combining transit and scattered-light predictions provides complementary ways to investigate these systems.', 'La señal de un anillo depende de la geometría de observación y de sus propiedades físicas. Los tránsitos y la luz dispersada ofrecen vías complementarias para investigar estos sistemas.'),
         ),
        ('disruption', tr('From orbital decay to planetary disruption.', 'Del decaimiento orbital a la disrupción planetaria.'),
         tr('I investigate how tides reshape close-in planetary orbits, how disrupted giants produce luminous transients, and how their expelled gas may enrich outer planets.', 'Investigo cómo las mareas transforman las órbitas de los planetas cercanos, cómo los gigantes en disrupción producen transitorios luminosos y cómo el gas expulsado puede enriquecer planetas exteriores.'),
         tr('TOI-2109b constrains tidal dissipation and possible orbital decay. Hydrodynamic models predict emission from planetary debris and test whether expelled hydrogen and helium can form transient atmospheres on outer low-mass worlds.', 'TOI-2109b permite restringir la disipación de mareas y su posible decaimiento orbital. Los modelos hidrodinámicos predicen la emisión de los restos planetarios y exploran si el hidrógeno y el helio expulsados pueden formar atmósferas transitorias en mundos exteriores de baja masa.'),
         )
    ]
    for key,title,description,detail in projects:
        papers = category_papers[key]
        resources = category_resources[key]
        supporting = f'<h4>{tr("Related resources", "Otros recursos relacionados")}</h4>{research_links(resources, tr, resources=True)}' if resources else ''
        research_cards.append(f'''<article class="research-card" id="research-{key}">{orbital_svg(key, small=True)}<span class="label">{system_names[key]}</span><h3>{title}</h3><p>{description}</p>
        <details><summary>{tr('Explore the research', 'Explorar la investigación')} <span class="badge">{len(papers)} {tr('papers', 'artículos')}</span></summary><p>{detail}</p>{research_links(papers, tr)}{supporting}</details></article>''')
    bars = ''.join(f'''<button class="year-bar" style="--ref:{row['refereed']};--other-count:{row['other']}" data-year="{row['year']}" data-refereed="{row['refereed']}" data-other="{row['other']}" aria-label="{row['year']}: {row['refereed']} {tr('refereed', 'arbitrados')}, {row['other']} {tr('other records', 'otros registros')}"><span class="count">{row['refereed']+row['other']}</span><span class="stack"><span class="segment other"></span><span class="segment refereed"></span></span><span class="year">{row['year']}</span></button>''' for row in METRICS['annual'])
    table_rows = ''.join(f'<tr><th scope="row">{r["year"]}</th><td>{r["refereed"]}</td><td>{r["other"]}</td><td>{r["refereed"]+r["other"]}</td></tr>' for r in METRICS['annual'])
    kind_options = [('article',tr('Journal articles','Artículos de revista')), ('correction',tr('Corrections','Correcciones')), ('software','Software'), ('dataset',tr('Datasets','Datos')), ('conference',tr('Conferences','Congresos')), ('thesis',tr('Theses','Tesis'))]
    topic_options = [('multiple',tr('Multiple stars','Estrellas múltiples')), ('moons',tr('Moons','Lunas')), ('rings',tr('Rings','Anillos')), ('disruption',tr('Tides & disruption','Mareas y disrupción')), ('dynamics',tr('Other dynamics','Otras dinámicas'))]
    year_options = ''.join(f'<option value="{year}">{year}</option>' for year in sorted({p['year'] for p in publications}, reverse=True))
    kind_select = ''.join(f'<option value="{value}">{label}</option>' for value,label in kind_options)
    topic_select = ''.join(f'<option value="{value}">{label}</option>' for value,label in topic_options)
    papers_html = ''.join(publication_html(pub, tr) for pub in publications)
    timeline_data = [
        ('2024–2027',tr('Postdoctoral researcher · IPAG / UGA','Investigador posdoctoral · IPAG / UGA'),tr('ERC Stellar-MADE · Grenoble, France','ERC Stellar-MADE · Grenoble, Francia')),
        ('2021–2024',tr('FONDECYT postdoctoral fellow','Investigador posdoctoral FONDECYT'),'Universidad de Valparaíso / Universidad Adolfo Ibáñez · Chile'),
        ('2019–2021',tr('Postdoctoral researcher','Investigador posdoctoral'),tr('Millennium Nucleus for Planetary Formation · Chile','Núcleo Milenio de Formación Planetaria · Chile')),
        ('2019',tr('Ph.D. in Physics','Doctorado en Física'),'Universidad de Antioquia · Colombia'),
        ('2016 / 2012',tr('M.Sc. / B.Sc. in Physics','Maestría / Pregrado en Física'),'Universidad de Antioquia · Colombia')]
    timeline = ''.join(f'<li><span class="date">{date}</span><h3>{title}</h3><p>{place}</p></li>' for date,title,place in timeline_data)
    skip = tr('Skip to content','Saltar al contenido')
    return f'''
<a class="skip" href="#main">{skip}</a>
<header class="site-header"><div class="wrap header-inner">
<a class="brand" href="{'/es/' if lang == 'es' else '/'}" aria-label="Mario Sucerquia · {tr('Home','Inicio')}"><svg viewBox="0 0 40 40" aria-hidden="true"><ellipse cx="20" cy="20" rx="18" ry="8" transform="rotate(-35 20 20)" fill="none" stroke="currentColor"/><circle cx="20" cy="20" r="4" fill="currentColor"/><circle cx="34" cy="10" r="2.5" fill="var(--copper)"/></svg>Mario Sucerquia</a>
<nav class="nav" id="site-nav" aria-label="{tr('Main navigation','Navegación principal')}"><a href="#research">{tr('Research','Investigación')}</a><a href="#publications">{tr('Publications','Publicaciones')}</a><a href="#about">{tr('About','Trayectoria')}</a><a href="#teaching">{tr('Teaching','Docencia')}</a><a href="#contact">{tr('Contact','Contacto')}</a></nav>
<div class="utilities"><a class="utility" href="{'/' if lang == 'es' else '/es/'}" lang="{'en' if lang == 'es' else 'es'}" aria-label="{tr('Leer en español','Read in English')}">{tr('ES','EN')}</a><button id="theme-toggle" class="utility js-only" aria-label="{tr('Use dark theme','Usar tema oscuro')}" aria-pressed="false">☾</button><button id="menu-toggle" class="utility menu-button js-only" aria-expanded="false" aria-controls="site-nav" aria-label="{tr('Toggle navigation','Mostrar navegación')}">☰</button></div></div></header>
<main id="main"><div class="wrap"><section class="hero" aria-labelledby="hero-title"><div>
<p class="eyebrow">{tr('Astrophysics / Planetary dynamics','Astrofísica / Dinámica planetaria')}</p>
<h1 id="hero-title">{tr('Small worlds.<br/><em>Complex orbits.</em>','Otros mundos.<br/><em>Órbitas complejas.</em>')}</h1>
<p class="hero-copy">{tr('I’m <strong>Mario Sucerquia</strong>, an astrophysicist studying the dynamics, evolution and detectability of moons, rings and planets in complex gravitational systems.', 'Soy <strong>Mario Sucerquia</strong>, astrofísico. Estudio la dinámica, evolución y detectabilidad de lunas, anillos y planetas en sistemas gravitatorios complejos.')}</p>
<div class="hero-links"><a class="button primary" href="#research">{tr('Explore my research','Explorar mi investigación')}</a><a class="button" href="/assets/Mario-Sucerquia-CV.pdf">{tr('Download CV','Descargar CV')} <span class="label">PDF</span></a></div>
<p class="affiliation">IPAG · Université Grenoble Alpes<br/>{tr('Postdoctoral researcher with','Investigador posdoctoral en')} <a href="{SCIENCE}">Stellar-MADE</a></p>
</div><div class="explorer"><div class="explorer-heading"><span class="label">{tr('A gravitational atlas','Un atlas gravitatorio')}</span><span>{tr('Explore a system','Explora un sistema')}</span></div>
{explorer_graphics}<p class="schematic-note">{tr('Schematic illustration · not to scale','Ilustración esquemática · sin escala')}</p>
<div class="system-buttons js-only" role="group" aria-label="{tr('Choose a system','Elegir un sistema')}">{explorer_buttons}</div><div class="explorer-caption" aria-live="polite">{explorer_panels}</div></div></section>
<div class="intro-line"><span>{tr('Celestial mechanics. Numerical experiments. Observable signatures.','Mecánica celeste. Experimentos numéricos. Señales observables.')}</span><a href="{ORCID}">ORCID 0000-0002-8065-4199</a></div>
<section class="section" id="research"><div class="section-heading"><div><p class="eyebrow">{tr('Research','Investigación')}</p><h2 class="research-title"><span>{tr('Gravity connects bodies.','La gravedad conecta cuerpos.')}</span> <span>{tr('Light tells stories.','La luz cuenta historias.')}</span></h2></div><p class="section-intro">{tr('From a satellite’s orbit to a planetary system with multiple suns: understanding how worlds evolve, and how we might find them.','Desde la órbita de un satélite hasta un sistema con varios soles: comprender cómo evolucionan los mundos y cómo podríamos encontrarlos.')}</p></div><div class="research-grid">{''.join(research_cards)}</div></section></div>
<div class="metrics-section"><section class="wrap section" id="impact"><div class="section-heading"><div><p class="eyebrow">{tr('Research in perspective','La investigación en perspectiva')}</p><h2>{tr('A growing body of work.','Una trayectoria en construcción.')}</h2></div><p class="section-intro">{tr('A dated view of the publication record, with its source and scope made explicit.','Una mirada a la producción científica, con fecha, fuente y alcance explícitos.')}</p></div>
<div class="metrics"><div class="metric"><strong>{METRICS["refereed"]}</strong><span>{tr('Refereed records','Registros arbitrados')}</span><small>{tr('SciX classification','Clasificación de SciX')}</small></div><div class="metric"><strong>{METRICS["citations"]}</strong><span>{tr('Total citations','Citas totales')}</span><small>{tr('Across all 42 search records','En los 42 registros de la búsqueda')}</small></div><div class="metric"><strong>{METRICS["h_index"]}</strong><span>{tr('h-index','Índice h')}</span><small>NASA ADS / SciXplorer</small></div><div class="metric"><strong>{len(METRICS["annual"])}</strong><span>{tr('Years covered','Años de cobertura')}</span><small>2014–2026</small></div></div>
<figure class="chart-card"><div class="chart-header"><h3>{tr('Publications over time','Producción a lo largo del tiempo')}</h3><div class="chart-tabs js-only" role="group" aria-label="{tr('Chart series','Series del gráfico')}"><button data-chart-mode="all" aria-pressed="true">{tr('All records','Todos')}</button><button data-chart-mode="refereed" aria-pressed="false">{tr('Refereed only','Arbitrados')}</button></div></div>
<div class="legend"><span>{tr('Refereed','Arbitrados')}</span><span class="other">{tr('Other indexed records','Otros registros indexados')}</span></div><div class="plot" aria-label="{tr('Annual publication counts, 2014 to 2026','Número anual de publicaciones, 2014 a 2026')}">{bars}</div><figcaption class="chart-caption" id="chart-caption" aria-live="polite">{tr('Select a year to inspect its publication counts.','Selecciona un año para consultar sus registros.')}</figcaption></figure>
{render_explorer(lang, scix_data, "/")}
<p class="metric-note">{tr('Source','Fuente')}: <a href="{ESC(SCIX)}">NASA ADS / SciXplorer</a> · {tr('Retrieved 2 December 2026','Consultado el 2 de diciembre de 2026')}. {tr('Snapshot; not a live feed.','Consulta puntual; sin actualización en tiempo real.')}</p>
<details class="methodology"><summary>{tr('Scope, methodology and accessible data table','Alcance, metodología y tabla de datos accesible')}</summary><p>{tr('Figures describe the supplied search author:"M. Sucerquia", not an ORCID-disambiguated bibliography. SciX reports 42 records, including 28 refereed records; corrections may be included. Of 355 citations, 351 are to refereed records. The total includes 56 self-citations. Counts are database-dependent and may change. The local BibTeX catalogue below is a separate export and may have different coverage.','Las cifras corresponden a la búsqueda author:"M. Sucerquia", sin desambiguación por ORCID. SciX muestra 42 registros, incluidos 28 arbitrados; pueden incluirse correcciones. De las 355 citas, 351 corresponden a registros arbitrados. El total incluye 56 autocitas. Las cifras dependen de la base de datos y pueden cambiar. El catálogo BibTeX de abajo es una exportación independiente y puede tener una cobertura distinta.')}</p>
<table><caption>{tr('Annual records from the SciXplorer export','Registros anuales exportados de SciXplorer')}</caption><thead><tr><th scope="col">{tr('Year','Año')}</th><th scope="col">{tr('Refereed','Arbitrados')}</th><th scope="col">{tr('Other','Otros')}</th><th scope="col">Total</th></tr></thead><tbody>{table_rows}</tbody></table><a href="/assets/scix-papers-2026-12-02.csv">{tr('Download source CSV','Descargar CSV original')}</a></details>
</section></div><div class="wrap"><section class="section" id="publications"><div class="section-heading"><div><p class="eyebrow">{tr('Publication catalogue','Catálogo de publicaciones')}</p><h2>{tr('Ideas, models & findings.','Ideas, modelos y resultados.')}</h2></div><p class="section-intro">{tr('Search the supplied bibliography by title, author or DOI. Filter by year, record type or research topic.','Busca en la bibliografía por título, autor o DOI. Filtra por año, tipo de registro o tema de investigación.')}</p></div>
<form class="filters js-only" role="search" onsubmit="return false"><div class="field"><label for="publication-search">{tr('Search publications','Buscar publicaciones')}</label><input id="publication-search" type="search" placeholder="{tr('Title, author or DOI…','Título, autor o DOI…')}" autocomplete="off"/></div><div class="field"><label for="year-filter">{tr('Year','Año')}</label><select id="year-filter"><option value="">{tr('All years','Todos los años')}</option>{year_options}</select></div><div class="field"><label for="kind-filter">{tr('Record type','Tipo de registro')}</label><select id="kind-filter"><option value="">{tr('All records','Todos los registros')}</option>{kind_select}</select></div><div class="field"><label for="topic-filter">{tr('Research topic','Tema')}</label><select id="topic-filter"><option value="">{tr('All topics','Todos los temas')}</option>{topic_select}</select></div></form>
<p class="results-count" id="results-count" role="status">{len(publications)} {tr('records in the supplied BibTeX catalogue','registros en el catálogo BibTeX proporcionado')}</p><div id="publication-list">{papers_html}</div><p class="no-results" id="no-results" hidden>{tr('No matching records. Try another term or clear the filters.','No hay coincidencias. Prueba otro término o cambia los filtros.')}</p><div class="publication-bottom"><button class="button js-only" id="show-all">{tr('Show all records','Mostrar todos los registros')}</button><a class="button" href="/assets/publications.bib">{tr('Download bibliography','Descargar bibliografía')}</a></div>
</section><section class="section" id="about"><div class="section-heading"><div><p class="eyebrow">{tr('About','Trayectoria')}</p><h2>{tr('A path through planetary science.','Un camino por las ciencias planetarias.')}</h2></div></div><div class="bio-grid"><div class="bio-copy"><p>{tr('I am a Colombian astrophysicist working at the Institut de Planétologie et d’Astrophysique de Grenoble, Université Grenoble Alpes, as part of the ERC-funded Stellar-MADE project.','Soy astrofísico colombiano e investigador en el Institut de Planétologie et d’Astrophysique de Grenoble, Université Grenoble Alpes, en el proyecto Stellar-MADE financiado por el ERC.')}</p><p>{tr('My research combines analytical models and numerical simulations to connect celestial mechanics with observations. I am particularly interested in the evolution and detectability of structures that are difficult to see: moons, rings and planets in multiple-star environments.','Mi investigación combina modelos analíticos y simulaciones numéricas para conectar la mecánica celeste con las observaciones. Me interesan especialmente la evolución y detectabilidad de estructuras difíciles de observar: lunas, anillos y planetas en entornos de estrellas múltiples.')}</p><p>{tr('I earned my Ph.D. in Physics at Universidad de Antioquia and held research positions in Chile before moving to France. Teaching, mentoring and science communication are also central to my work.','Obtuve mi doctorado en Física en la Universidad de Antioquia y trabajé como investigador en Chile antes de trasladarme a Francia. La docencia, la mentoría y la divulgación también son parte central de mi trabajo.')}</p><a class="button" href="/assets/Mario-Sucerquia-CV.pdf">{tr('Full curriculum vitae','Currículum completo')} · PDF</a></div><ol class="timeline">{timeline}</ol></div></section>
<section class="section" id="teaching"><div class="section-heading"><div><p class="eyebrow">{tr('Teaching & mentoring','Docencia y mentoría')}</p><h2>{tr('Science is a shared practice.','La ciencia es una práctica compartida.')}</h2></div></div><div class="teaching-grid"><div><h3>{tr('From the classroom to numerical experiments','Del aula a los experimentos numéricos')}</h3><p>{tr('I have taught physics, mathematics, programming and planetary sciences at secondary, undergraduate and graduate levels.','He enseñado física, matemáticas, programación y ciencias planetarias en educación secundaria, pregrado y posgrado.')}</p><ul class="mentoring"><li>Universidad de Antioquia <span>2012–2023 · {tr('Classical mechanics, programming, planetary science and other courses','Mecánica clásica, programación, ciencias planetarias y otros cursos')}</span></li><li>Universidad de Valparaíso <span>2019–2023 · {tr('Undergraduate and graduate astronomy','Astronomía de pregrado y posgrado')}</span></li><li>Instituto Musical Diego Echavarría <span>2012–2019 · {tr('Secondary physics and mathematics','Física y matemáticas en secundaria')}</span></li></ul></div><div><h3>{tr('Selected supervision & research mentoring','Selección de supervisiones y mentorías')}</h3><ul class="mentoring"><li>Romain Grane <span>{tr('Ph.D. co-supervision · Circumbinary planetary dynamics · UGA','Cosupervisión doctoral · Dinámica planetaria circumbinaria · UGA')}</span></li><li>Loïc Converset & Élie Desmartin <span>{tr('M1 projects · Habitability in triple-star systems · UGA','Proyectos M1 · Habitabilidad en sistemas triples · UGA')}</span></li><li>Constanza Magdalena Ureta Sandoval <span>{tr('Thesis co-supervision · Detached exomoons · Valparaíso','Cosupervisión de tesis · Exolunas desprendidas · Valparaíso')}</span></li><li>Ana María Agudelo <span>{tr('Thesis supervision · Volatiles and planetary atmospheres · Antioquia','Supervisión de tesis · Volátiles y atmósferas planetarias · Antioquia')}</span></li></ul><p><a href="{SCIENCE}">{tr('More about the Stellar-MADE team','Más sobre el equipo Stellar-MADE')}</a></p></div></div></section>
<section class="contact" id="contact"><p class="eyebrow">{tr('Get in touch','Contacto')}</p><h2>{tr('Let’s talk about other worlds.','Hablemos de otros mundos.')}</h2><p>{tr('Research collaborations, teaching and science communication.','Colaboración científica, docencia y divulgación.')}</p><a class="contact-email" href="mailto:mario.sucerquia@univ-grenoble-alpes.fr">mario.sucerquia@univ-grenoble-alpes.fr</a><div class="contact-links"><a href="{ORCID}">ORCID</a><a href="{ESC(SCIX)}">NASA ADS / SciX</a><a href="https://github.com/malsuar">GitHub</a><a href="{SCIENCE}">Stellar-MADE</a></div></section></div></main>
<footer class="site-footer"><div class="wrap footer-inner"><span>© 2026 Mario Sucerquia</span><span>{tr('Built with Astro · Adapted from','Hecho con Astro · Adaptado de')} <a href="https://github.com/chrismwilliams/astro-theme-cactus">Cactus</a></span><a href="#main">{tr('Back to top','Volver al inicio')}</a></div></footer>'''


def preview_document(body: str, lang: str) -> str:
    theme_component = (ROOT / 'src/components/ThemeProvider.astro').read_text()
    theme_script = re.search(r'<script is:inline>([\s\S]*?)</script>', theme_component)[1]
    # File-friendly URLs allow review without starting a local network server.
    body = body.replace(f'href="{SITE["base_path"]}', 'href="/')
    prefix = '../' if lang == 'es' else './'
    body = body.replace('href="/assets/', f'href="{prefix}assets/')
    body = body.replace('href="/es/"', f'href="{prefix}es/index.html"')
    body = body.replace('href="/"', f'href="{prefix}index.html"')
    style = (ROOT / 'public/assets/site.css').read_text()
    script = (ROOT / 'public/assets/site.js').read_text() + '\n' + (ROOT / 'public/assets/scix.js').read_text()
    return f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Mario Sucerquia · Planetary dynamics</title><link rel="icon" href="{prefix}icon.svg"><style>{style}</style><script>{theme_script}</script></head><body>{body}<script>{script}</script></body></html>'''


def static_document(body: str, lang: str) -> str:
    """Publish the same page content without requiring a framework build service."""
    component = (ROOT / 'src/components/ThemeProvider.astro').read_text()
    theme_script = re.search(r'<script is:inline>([\s\S]*?)</script>', component)[1]
    base = SITE['base_path']
    canonical = urljoin(SITE['url'], 'es/' if lang == 'es' else '')
    description = ('Mario Sucerquia, astrofísico. Dinámica planetaria, exolunas, anillos y sistemas múltiples.'
                   if lang == 'es' else 'Mario Sucerquia, astrophysicist. Planetary dynamics, exomoons, rings and multiple-star systems.')
    title = 'Mario Sucerquia · ' + ('Dinámica de otros mundos' if lang == 'es' else 'The dynamics of other worlds')
    return f'''<!doctype html><html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{description}"><meta name="author" content="Mario Sucerquia">
<meta property="og:type" content="website"><meta property="og:title" content="{title}"><meta property="og:description" content="{description}">
<meta property="og:url" content="{canonical}"><meta property="og:image" content="{urljoin(SITE['url'], 'assets/social.png')}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{canonical}"><link rel="alternate" hreflang="en" href="{SITE['url']}"><link rel="alternate" hreflang="es" href="{urljoin(SITE['url'], 'es/')}"><link rel="alternate" hreflang="x-default" href="{SITE['url']}">
<link rel="icon" type="image/svg+xml" href="{base}icon.svg"><link rel="stylesheet" href="{base}assets/site.css">
<script>{theme_script}</script></head><body>{body}<script src="{base}assets/site.js" defer></script><script src="{base}assets/scix.js" defer></script></body></html>'''


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--preview', action='store_true')
    parser.add_argument('--static', action='store_true', help='Build deployment-ready static pages in dist/')
    args = parser.parse_args()
    assert sum(r['refereed'] + r['other'] for r in METRICS['annual']) == METRICS['records']
    assert sum(r['refereed'] for r in METRICS['annual']) == METRICS['refereed']
    publications = read_bibtex()
    scix_data = prepare_data()
    generated = ROOT / 'src/generated'
    generated.mkdir(parents=True, exist_ok=True)
    assets = ROOT / 'public/assets'
    shutil.copyfile(ROOT / 'export-bibtex.bib', assets / 'publications.bib')
    shutil.copyfile(ROOT / 'data/scix-papers-2026-12-02.csv', assets / 'scix-papers-2026-12-02.csv')
    (assets / 'publications.json').write_text(json.dumps(publications, ensure_ascii=False, indent=2))
    (ROOT / 'public/sitemap.xml').write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>{SITE["url"]}</loc></url><url><loc>{urljoin(SITE["url"],"es/")}</loc></url></urlset>')
    (ROOT / 'public/robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {urljoin(SITE["url"], "sitemap.xml")}\n')
    if args.static:
        (ROOT / 'dist').mkdir(exist_ok=True)
        shutil.copytree(ROOT / 'public', ROOT / 'dist', dirs_exist_ok=True)
        (ROOT / 'dist/.nojekyll').write_text('')
    for lang in ('en', 'es'):
        body = build_body(lang, publications, scix_data).replace('href="/', f'href="{SITE["base_path"]}')
        (generated / f'{lang}.html').write_text(body)
        if args.static:
            target = ROOT / 'dist' / ('es' if lang == 'es' else '')
            target.mkdir(parents=True, exist_ok=True)
            (target / 'index.html').write_text(static_document(body, lang))
        if args.preview:
            target = ROOT / 'tmp/preview' / ('es' if lang == 'es' else '')
            target.mkdir(parents=True, exist_ok=True)
            (target / 'index.html').write_text(preview_document(body, lang))
    if args.preview:
        shutil.copytree(ROOT / 'public', ROOT / 'tmp/preview', dirs_exist_ok=True)
    kinds = {kind: sum(p['kind'] == kind for p in publications) for kind in sorted({p['kind'] for p in publications})}
    print(f'Generated English and Spanish editions: {len(publications)} catalogue records. Types: {kinds}')
    print(f'Metrics validated: {METRICS["records"]} records / {METRICS["refereed"]} refereed / {METRICS["citations"]} citations / h={METRICS["h_index"]}')


if __name__ == '__main__':
    main()
