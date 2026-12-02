'use strict';
document.documentElement.classList.add('js');

const language = document.documentElement.lang;
const es = language === 'es';
const text = (en, spanish) => es ? spanish : en;

const themeButton = document.querySelector('#theme-toggle');
function syncThemeButton() {
  const dark = document.documentElement.dataset.theme === 'dark';
  themeButton?.setAttribute('aria-pressed', String(dark));
  themeButton?.setAttribute('aria-label', text(dark ? 'Use light theme' : 'Use dark theme', dark ? 'Usar tema claro' : 'Usar tema oscuro'));
  if (themeButton) themeButton.textContent = dark ? '☀' : '☾';
}
themeButton?.addEventListener('click', () => {
  document.dispatchEvent(new CustomEvent('theme-change', {detail: {theme: document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark'}}));
  syncThemeButton();
});
syncThemeButton();
new MutationObserver(syncThemeButton).observe(document.documentElement, {attributes:true, attributeFilter:['data-theme']});

const menuButton = document.querySelector('#menu-toggle');
const nav = document.querySelector('#site-nav');
menuButton?.addEventListener('click', () => {
  const expanded = menuButton.getAttribute('aria-expanded') !== 'true';
  menuButton.setAttribute('aria-expanded', String(expanded));
  nav?.classList.toggle('open', expanded);
});
nav?.querySelectorAll('a').forEach(link => link.addEventListener('click', () => {
  nav.classList.remove('open'); menuButton?.setAttribute('aria-expanded', 'false');
}));

document.querySelectorAll('[data-system-button]').forEach(button => button.addEventListener('click', () => {
  const key = button.dataset.systemButton;
  document.querySelectorAll('[data-system-button]').forEach(item => item.setAttribute('aria-pressed', String(item === button)));
  document.querySelectorAll('[data-system-panel]').forEach(panel => panel.hidden = panel.dataset.systemPanel !== key);
  document.querySelectorAll('[data-system-graphic]').forEach(graphic => graphic.hidden = graphic.dataset.systemGraphic !== key);
}));

const plot = document.querySelector('.plot');
document.querySelectorAll('[data-chart-mode]').forEach(button => button.addEventListener('click', () => {
  const refereed = button.dataset.chartMode === 'refereed';
  plot?.classList.toggle('refereed-only', refereed);
  document.querySelectorAll('[data-chart-mode]').forEach(item => item.setAttribute('aria-pressed', String(item === button)));
  document.querySelectorAll('.year-bar').forEach(bar => {
    const ref = Number(bar.dataset.refereed);
    const other = Number(bar.dataset.other);
    bar.querySelector('.count').textContent = String(ref + (refereed ? 0 : other));
  });
}));
document.querySelectorAll('.year-bar').forEach(bar => {
  const update = () => {
    const caption = document.querySelector('#chart-caption');
    if (caption) caption.textContent = `${bar.dataset.year}: ${bar.dataset.refereed} ${text('refereed', 'arbitrados')} · ${bar.dataset.other} ${text('other records', 'otros registros')}`;
  };
  bar.addEventListener('focus', update); bar.addEventListener('mouseenter', update); bar.addEventListener('click', update);
});

const search = document.querySelector('#publication-search');
const yearFilter = document.querySelector('#year-filter');
const kindFilter = document.querySelector('#kind-filter');
const topicFilter = document.querySelector('#topic-filter');
const publications = [...document.querySelectorAll('.publication')];
const showAllButton = document.querySelector('#show-all');
let showAll = false;
const normalise = value => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
function filterPublications() {
  const query = normalise(search?.value.trim() || '');
  const year = yearFilter?.value || '';
  const kind = kindFilter?.value || '';
  const topic = topicFilter?.value || '';
  const filtered = publications.filter(pub =>
    normalise(pub.dataset.search || '').includes(query)
    && (!year || pub.dataset.year === year)
    && (!kind || pub.dataset.kind === kind)
    && (!topic || (pub.dataset.topics || '').split(' ').includes(topic))
  );
  const visible = new Set(showAll ? filtered : filtered.slice(0, 6));
  publications.forEach(pub => pub.hidden = !visible.has(pub));
  const count = document.querySelector('#results-count');
  if (count) count.textContent = text(`Showing ${visible.size} of ${filtered.length} matching records`, `Mostrando ${visible.size} de ${filtered.length} registros coincidentes`);
  document.querySelector('#no-results').hidden = filtered.length !== 0;
  if (showAllButton) {
    showAllButton.hidden = filtered.length <= 6;
    showAllButton.textContent = showAll ? text('Show fewer', 'Mostrar menos') : text(`Show all ${filtered.length} records`, `Mostrar los ${filtered.length} registros`);
  }
}
[search,yearFilter,kindFilter,topicFilter].forEach(field => field?.addEventListener(field === search ? 'input' : 'change', () => {showAll = false;filterPublications();}));
showAllButton?.addEventListener('click', () => {showAll = !showAll;filterPublications();});
filterPublications();

document.querySelectorAll('[data-copy-bibtex]').forEach(button => button.addEventListener('click', async () => {
  const code = button.closest('details').querySelector('pre');
  const status = button.closest('details').querySelector('[role=status]');
  try {
    await navigator.clipboard.writeText(code.textContent);
    status.textContent = text('Citation copied.', 'Referencia copiada.');
  } catch {
    const selection = window.getSelection();
    const range = document.createRange(); range.selectNodeContents(code); selection.removeAllRanges(); selection.addRange(range);
    status.textContent = text('Select and copy the highlighted citation.', 'Copia la referencia seleccionada.');
  }
}));
