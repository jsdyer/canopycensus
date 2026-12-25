import {setupStreets} from './streets.mjs';
import {extraKey, options, search} from './model.mjs?v=streets1';
import {acceptedNames, statusLink, incoming} from './species.mjs';

const byId = id => document.getElementById(id);
const form = byId('search');
const city = byId('city'), query = byId('q'), extra = byId('extra');
const fruit = byId('fruit-filter');
const cached = new Map();
const params = new URLSearchParams(location.search);
let streetOnly='', streetsReady=false;
let index, data, result, offset = 0, requestId = 0;
const pageSize = 25;
let names=new Map(), exact='', genusFilter='', invalid=false;

function linkFor(name) {
  const href=statusLink(names,city.value,name);
  if (!href) return null;
  const a=document.createElement('a');
  a.href=href;
  a.referrerPolicy='no-referrer';
  a.textContent='Check provincial status in Plant Atlas →';
  a.setAttribute('aria-label','Check '+name+' in Plant Atlas');
  return a;
}

async function json(path) {
  const response = await fetch(new URL('./data/'+path+'.json', import.meta.url));
  if (!response.ok) throw Error('Snapshot unavailable');
  return response.json();
}
function paint() {
  const message=byId('tree-match');
  message.replaceChildren();
  if (invalid) {
    message.textContent='This link needs one city and a full scientific name. Choose a city and search again.';
    byId('summary').textContent='';
    byId('records').replaceChildren();
    byId('paging').hidden=true;
    return;
  }
  if (exact) {
    if (result.cells.length) {
      message.append('Exact scientific name · '+exact+' · '+index.cities[city.value].name+' ');
      const link=linkFor(exact);
      if (link) message.append(link);
    } else {
      message.textContent='No exact inventory match for '+exact+' with these filters. Search again to include other names.';
    }
  }
  if (genusFilter && !exact) message.textContent='Botanical genus: '+genusFilter+' · Search within this genus or clear filters to browse all trees.';
  if (streetOnly) {
    const link = document.createElement('a');
    link.href = '#streets';
    link.textContent = 'Back to street signs';
    message.replaceChildren('Exact street · '+streetOnly+(genusFilter ? ' · '+genusFilter : '')+' · ', link, '. Clear filters for a new search.');
  }
  byId('summary').textContent = result.summary;
  const rows = result.cells.slice(offset, offset+pageSize).map((cells,i) => {
    const tr = document.createElement('tr');
    for (const value of cells) {
      const td = document.createElement('td');
      td.textContent = value;
      tr.append(td);
    }
    const name=result.botanical[offset+i];
    if (name && !exact) {
      const td=tr.cells[1], label=document.createElement('i');
      label.textContent=name;
      td.append(label);
      const a=linkFor(name);
      if (a) td.append(a);
    }
    return tr;
  });
  byId('records').replaceChildren(...rows);
  byId('paging').hidden = result.cells.length <= pageSize;
  byId('range').textContent = (offset+1).toLocaleString()+'–'+Math.min(offset+pageSize,result.cells.length).toLocaleString()+' of '+result.cells.length.toLocaleString();
  byId('prev').disabled = offset === 0;
  byId('next').disabled = offset+pageSize >= result.cells.length;
}
function apply(updateUrl = true) {
  if (!data) return;
  result = search(data, query.value, extra.value, data.fruits ? fruit.value : '', exact, genusFilter, 'en-CA', streetOnly);
  offset = 0;
  paint();
  if (updateUrl) {
    const url = new URL(location.href);
    const previous = url.searchParams;
    const selection = [...previous].filter(([key])=>['first','second','tree','measure'].includes(key));
    url.search = city.value==='vancouver' ? new URLSearchParams(selection) : '';
    if (url.hash==='#streets') url.hash='#search';
    url.searchParams.set('city', city.value);
    if (exact) url.searchParams.set('species',exact);
    else if (query.value.trim()) url.searchParams.set('q',query.value.trim());
    if (streetOnly) url.searchParams.set('street',streetOnly);
    if (genusFilter) url.searchParams.set('genus',genusFilter);
    if (extra.value) url.searchParams.set(extraKey,extra.value);
    if (data.fruits && fruit.value) url.searchParams.set('fruit',fruit.value);
    history.replaceState(null,'',url);
  }
}
async function loadCity(selected, updateUrl) {
  const sequence = ++requestId, name = city.value;
  data = null;
  const streets = byId('streets');
  const visibilityChanged = streets.hidden !== (name!=='vancouver');
  streets.hidden = name!=='vancouver';
  byId('tree-match').replaceChildren();
  byId('coverage').textContent = 'Loading '+index.cities[name].name+'…';
  byId('records').replaceChildren();
  byId('summary').textContent = '';
  byId('paging').hidden = true;
  try {
    const loaded = cached.get(name) || await json(name);
    if (requestId !== sequence) return;
    cached.set(name,loaded);
    data = loaded;
    byId('fruit-control').hidden = !data.fruits;
    byId('fruit-heading').hidden = !data.fruits;
    extra.replaceChildren(new Option('All', ''),...options(data).map(v => new Option(v,v)));
    if (selected && [...extra.options].some(opt => opt.value === selected)) extra.value = selected;
    const source = index.cities[name];
    byId('coverage').textContent = source.scope+(source.source_updated_at ? ' City data updated '+source.source_updated_at.slice(0,10)+' UTC.' : '')+' Checked '+(source.checked_at || index.checked_at)+'.'+(source.first ? ' Available '+source.first+' to '+source.last+'.' : '');
    apply(updateUrl);
    if (name==='vancouver' && !streetsReady) {
      setupStreets(loaded,params);
      streetsReady = true;
    }
    if (updateUrl ? visibilityChanged : location.hash==='#search') form.scrollIntoView();
  } catch {
    if (requestId === sequence) byId('coverage').textContent = 'This snapshot could not load. Search again to retry or open a saved city result below.';
  }
}
async function start() {
  const [catalogue, defaults] = await Promise.all([json('index'),json('presets')]);
  index = catalogue;
  const requestedCity = params.get('city') || defaults.city;
  city.value = Object.hasOwn(index.cities,requestedCity) ? requestedCity : defaults.city;
  const selected=incoming(params,index.cities);
  exact=selected?.name || '';
  invalid=!!selected?.invalid;
  genusFilter=!exact && /^[A-Za-z]{2,30}$/.test(params.get('genus')||'') ? params.get('genus') : '';
  if (city.value==='vancouver' && !selected) streetOnly = params.get('street') || '';
  byId('botany').hidden=false;
  const preset = !streetOnly && !selected && !params.has('city') && !params.has('q') && !params.has(extraKey) && !genusFilter;
  query.value = selected ? exact : preset ? defaults.q : params.get('q') || '';
  fruit.value = ['yes','no','unknown'].includes(params.get('fruit')) ? params.get('fruit') : '';
  fruit.addEventListener('change', () => apply());
  city.addEventListener('change', () => {invalid=false;streetOnly='';query.value=exact;fruit.value='';loadCity('', true);});
  extra.addEventListener('change',() => apply());
  form.addEventListener('submit',event => {event.preventDefault(); exact='';invalid=false; if (data) apply(); else loadCity('',true);});
  const reset = byId('reset');
  reset.hidden = false;
  reset.addEventListener('click', () => {
    invalid = false;
    streetOnly = genusFilter = exact = query.value = extra.value = fruit.value = '';
    if (data) apply();
    else loadCity('', true);
    query.focus();
  });
  byId('prev').onclick = () => {offset=Math.max(0,offset-pageSize);paint();};
  byId('next').onclick = () => {offset+=pageSize;paint();};
  const genus = byId('genus');
  let genusCounts;
  genus.addEventListener('change', async () => {
    try {
      genusCounts ||= await json('genera');
      const chosen = genusCounts[genus.value];
      const rows = Object.entries(index.cities).map(([city, info]) => {
        const n = chosen[city] || 0;
        const tr = document.createElement('tr');
        for (const value of [info.name, n.toLocaleString('en-CA'), info.count.toLocaleString('en-CA'), (100*n/info.count).toFixed(1)+'%']) {
          const td = document.createElement('td');
          td.textContent = value;
          tr.append(td);
        }
        return tr;
      });
      byId('genus-results').replaceChildren(...rows);
    } catch {
      genus.value='Acer';
      byId('coverage').textContent='The genus comparison could not load. Try changing the genus again.';
    }
  });
  fetch('/plantatlas/data/canonical-names.json',{referrerPolicy:'no-referrer',credentials:'omit'})
    .then(r=>{if (!r.ok) throw Error();return r.json();})
    .then(ids=>{names=acceptedNames(ids);if(data && result) paint();})
    .catch(()=>{byId('tree-tip').textContent='Plant Atlas links are unavailable. You can still search the municipal records.';});
  await loadCity(preset ? defaults[extraKey] : params.get(extraKey), false);
}
start().catch(() => {byId('coverage').textContent = 'The interactive data could not load. The saved city results remain available below.';});

function showMapleChange() {
  const note = document.querySelector('#maple-change details');
  if (location.hash === '#maple-change' && note) {
    note.open = true;
    note.parentElement.scrollIntoView({block:'start'});
  }
}
showMapleChange();
addEventListener('hashchange', showMapleChange);
