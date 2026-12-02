'use strict';
(() => {
  const source = document.querySelector('#scix-data');
  if (!source) return;
  const data = JSON.parse(source.textContent);
  const es = document.documentElement.lang === 'es';
  const tr = (en, spanish) => es ? spanish : en;
  const svgNS = 'http://www.w3.org/2000/svg';
  const byCode = new Map(data.results.map(p => [p.bibcode, p]));
  const palette = ['var(--scix-1)','var(--scix-2)','var(--scix-3)','var(--scix-4)','var(--scix-5)'];
  function element(tag, attributes = {}, text = null) {
    const node = document.createElement(tag);
    for (const [key,value] of Object.entries(attributes)) node.setAttribute(key, value);
    if (text !== null) node.textContent = text;
    return node;
  }
  function svgElement(tag, attributes = {}, text = null) {
    const node = document.createElementNS(svgNS, tag);
    for (const [key,value] of Object.entries(attributes)) node.setAttribute(key, value);
    if (text !== null) node.textContent = text;
    return node;
  }
  function svgCanvas(label, width=720, height=400) {
    return svgElement('svg', {viewBox:`0 0 ${width} ${height}`,role:'group','aria-label':label,class:'scix-chart'});
  }
  function activate(node, callback) {
    node.setAttribute('role','button'); node.setAttribute('tabindex','0');
    node.addEventListener('click', callback);
    node.addEventListener('keydown', event => {if (event.key === 'Enter' || event.key === ' ') {event.preventDefault();callback();}});
  }
  function paperLink(code) {
    return element('a',{href:'https://scixplorer.org/abs/'+encodeURIComponent(code),target:'_blank',rel:'noopener'},byCode.get(code)?.title || code);
  }
  function stats(items) {
    const list=element('dl',{class:'scix-stats'});
    for (const [label,value] of items) {list.append(element('dt',{},label),element('dd',{},String(value)));}
    return list;
  }
  function paperList(codes) {
    const list=element('ul',{class:'scix-paper-list'});
    for(const code of codes){const item=element('li');item.append(paperLink(code));list.append(item);}
    return list;
  }
  function setView(key) {
    document.querySelectorAll('[data-scix-view]').forEach(panel=>panel.hidden=panel.dataset.scixView!==key);
    document.querySelectorAll('[data-scix-tab]').forEach(button=>button.setAttribute('aria-pressed',String(button.dataset.scixTab===key)));
  }
  document.querySelectorAll('[data-scix-tab]').forEach(button=>button.addEventListener('click',()=>setView(button.dataset.scixTab)));
  setView('concepts');

  function renderCloud() {
    const order=document.querySelector('#scix-concept-order').value;
    const limit=Number(document.querySelector('#scix-concept-limit').value);
    const terms=[...data.concepts].sort((a,b)=>b[order]-a[order] || b.frequency-a.frequency || a.term.localeCompare(b.term)).slice(0,limit);
    const maximum=Math.max(...terms.map(t=>t[order]));
    const cloud=document.querySelector('#scix-cloud');cloud.replaceChildren();
    terms.forEach((term,index)=>{
      const q=data.query+' AND "'+term.term+'"';
      const link=element('a',{class:'concept-word',href:'https://scixplorer.org/search?'+new URLSearchParams({q,d:'astrophysics'}),target:'_blank',rel:'noopener',title:tr('Exported frequency','Frecuencia exportada')+': '+term.frequency+' · IDF: '+term.specificity.toFixed(3)},term.term);
      link.style.fontSize=(.9+1.65*Math.sqrt(maximum ? term[order]/maximum : 0))+'rem';
      link.style.color=index%5===0?'var(--copper)':index%3===0?'var(--ink)':'var(--blue)';
      cloud.append(link);
    });
  }
  document.querySelector('#scix-concept-order').addEventListener('change',renderCloud);
  document.querySelector('#scix-concept-limit').addEventListener('change',renderCloud);
  renderCloud();

  function selectGroup(group) {
    const detail=document.querySelector('#scix-paper-detail');
    detail.replaceChildren(element('h5',{},tr('Group ','Grupo ')+group.id),element('p',{class:'scix-group-terms'},group.label.join(' · ')),stats([[tr('Records','Registros'),group.papers],[tr('Citations','Citas'),group.citations],[tr('Downloads','Descargas'),group.downloads]]),element('h6',{},tr('Principal references','Referencias principales')),paperList(group.references));
    document.querySelectorAll('[data-scix-group]').forEach(node=>node.classList.toggle('is-selected',node.dataset.scixGroup===group.id));
  }
  const paperSVG=svgCanvas(tr('Groups from shared references; select a group','Grupos de referencias compartidas; selecciona un grupo'),720,360);
  const groupPositions=[[130,110],[355,110],[575,110],[240,270],[480,270]];
  data.groups.forEach((group,index)=>{
    const [x,y]=groupPositions[index];const radius=30+Math.sqrt(group.papers)*17;
    const node=svgElement('g',{class:'scix-node',transform:`translate(${x} ${y})`,'data-scix-group':group.id,'aria-label':tr('Group ','Grupo ')+group.id+': '+group.papers+' '+tr('records','registros')});
    node.append(svgElement('circle',{r:radius,fill:palette[index],opacity:'.16'}),svgElement('circle',{r:radius,fill:'none',stroke:palette[index],'stroke-width':'2'}),svgElement('text',{'text-anchor':'middle',y:'3',class:'scix-group-number'},String(group.papers)),svgElement('text',{'text-anchor':'middle',y:'27',class:'scix-axis-label'},tr('Group ','Grupo ')+group.id));
    activate(node,()=>selectGroup(group));paperSVG.append(node);
  });
  document.querySelector('#scix-paper-chart').append(paperSVG);selectGroup(data.groups[0]);

  let selectedAuthor=[...data.authors].sort((a,b)=>b.papers.length-a.papers.length)[0].name;
  function selectAuthor(author) {
    selectedAuthor=author.name;
    const detail=document.querySelector('#scix-author-detail');
    detail.replaceChildren(element('h5',{},author.name),stats([[tr('Listed papers','Trabajos listados'),author.papers.length],[tr('Citations in export','Citas en la exportación'),author.citations],[tr('SciX group','Grupo de SciX'),author.group]]),paperList(author.papers));
    document.querySelectorAll('[data-scix-author]').forEach(node=>node.classList.toggle('is-selected',node.dataset.scixAuthor===author.name));
  }
  function renderAuthors() {
    const count=Number(document.querySelector('#scix-author-limit').value);
    const overlay=document.querySelector('#scix-author-edges').checked;
    const authors=[...data.authors].sort((a,b)=>b.papers.length-a.papers.length || a.name.localeCompare(b.name)).slice(0,count);
    const canvas=svgCanvas(tr('Coauthor network','Red de coautores'),720,440);
    const positions=authors.map((author,index)=>{const angle=index/authors.length*Math.PI*2-Math.PI/2;return {author,x:360+Math.cos(angle)*245,y:220+Math.sin(angle)*160};});
    positions.forEach(({author,x,y})=>canvas.append(svgElement('line',{x1:360,y1:220,x2:x,y2:y,stroke:'var(--line)','stroke-width':Math.max(1,Math.sqrt(author.papers.length)/2)})));
    if(overlay) positions.forEach((a,i)=>positions.slice(i+1).forEach(b=>{const shared=a.author.papers.filter(p=>b.author.papers.includes(p)).length;if(shared>=2)canvas.append(svgElement('line',{x1:a.x,y1:a.y,x2:b.x,y2:b.y,stroke:palette[(Number(a.author.group)-1)%palette.length],opacity:'.25','stroke-width':Math.min(3,Math.sqrt(shared))}));}));
    canvas.append(svgElement('circle',{cx:360,cy:220,r:43,fill:'var(--paper)',stroke:'var(--blue)','stroke-width':2}),svgElement('text',{x:360,y:217,'text-anchor':'middle',class:'scix-centre-label'},'M. Sucerquia'),svgElement('text',{x:360,y:237,'text-anchor':'middle',class:'scix-axis-label'},'42 '+tr('records','registros')));
    positions.forEach(({author,x,y},index)=>{
      const radius=count<=12?9+Math.sqrt(author.papers.length)*3:6+Math.sqrt(author.papers.length)*2;
      const node=svgElement('g',{class:'scix-node',transform:`translate(${x} ${y})`,'data-scix-author':author.name,'aria-label':author.name+': '+author.papers.length+' '+tr('listed papers','trabajos listados')});
      node.append(svgElement('title',{},author.name+' · '+author.papers.length),svgElement('circle',{r:radius,fill:palette[(Number(author.group)-1)%palette.length],stroke:'var(--paper)','stroke-width':2}));
      if(count<=12){const right=x>=360;node.append(svgElement('text',{x:right?-radius-5:radius+5,y:5,'text-anchor':right?'end':'start',class:'scix-author-label'},author.name));}
      activate(node,()=>selectAuthor(author));canvas.append(node);
    });
    document.querySelector('#scix-author-chart').replaceChildren(canvas);
    selectAuthor(authors.find(a=>a.name===selectedAuthor) || authors[0]);
  }
  document.querySelector('#scix-author-limit').addEventListener('change',renderAuthors);
  document.querySelector('#scix-author-edges').addEventListener('change',renderAuthors);
  renderAuthors();

  let selectedResult=[...data.results].sort((a,b)=>b.citations-a.citations)[0].bibcode;
  function selectResult(record) {
    selectedResult=record.bibcode;
    const detail=document.querySelector('#scix-result-detail');
    detail.replaceChildren(element('h5',{},record.title),stats([[tr('Publication date','Fecha de publicación'),record.date],[tr('Citations','Citas'),record.citations],[tr('90-day reads','Lecturas en 90 días'),record.reads]]),paperLink(record.bibcode));
    document.querySelectorAll('[data-scix-result]').forEach(node=>node.classList.toggle('is-selected',node.dataset.scixResult===record.bibcode));
  }
  function renderResults() {
    const metric=document.querySelector('#scix-result-metric').value;
    const width=720,height=390,left=65,right=20,top=35,bottom=50;
    const xMin=2014,xMax=2027;
    const maximum=Math.max(...data.results.map(p=>p[metric]));
    const rawStep=maximum/4 || 1, magnitude=10**Math.floor(Math.log10(rawStep)), normalised=rawStep/magnitude;
    const step=(normalised<=1?1:normalised<=2?2:normalised<=5?5:10)*magnitude;
    const yMax=Math.ceil(maximum/step)*step || step;
    const x=value=>left+(value-xMin)/(xMax-xMin)*(width-left-right);
    const y=value=>height-bottom-value/yMax*(height-top-bottom);
    const canvas=svgCanvas(tr('Publication dates and ','Fechas de publicación y ')+(metric==='citations'?tr('citations','citas'):tr('90-day reads','lecturas en 90 días')),width,height);
    [2014,2017,2020,2023,2026].forEach(year=>canvas.append(svgElement('text',{x:x(year),y:height-22,'text-anchor':'middle',class:'scix-axis-label'},String(year))));
    for(let value=0;value<=yMax;value+=step){canvas.append(svgElement('line',{x1:left,y1:y(value),x2:width-right,y2:y(value),stroke:'var(--line)'}),svgElement('text',{x:left-10,y:y(value)+5,'text-anchor':'end',class:'scix-axis-label'},String(value)));}
    canvas.append(svgElement('text',{x:left,y:20,class:'scix-axis-label'},metric==='citations'?tr('Citations','Citas'):tr('Reads in the last 90 days','Lecturas en los últimos 90 días')));
    data.results.forEach(record=>{
      const [year,month]=record.date.split('-').map(Number);
      const node=svgElement('g',{class:'scix-node','data-scix-result':record.bibcode,'aria-label':record.title+' · '+record.date+' · '+record[metric]});
      node.append(svgElement('title',{},record.title+' · '+record[metric]),svgElement('circle',{cx:x(year+(Math.max(1,month)-1)/12),cy:y(record[metric]),r:6,fill:'var(--blue)',opacity:'.7',stroke:'var(--paper)','stroke-width':1}));
      activate(node,()=>selectResult(record));canvas.append(node);
    });
    document.querySelector('#scix-result-chart').replaceChildren(canvas);
    selectResult(byCode.get(selectedResult));
  }
  document.querySelector('#scix-result-metric').addEventListener('change',renderResults);
  renderResults();
})();
