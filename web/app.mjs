import {extraKey, options, search} from './model.mjs';

const byId = id => document.getElementById(id);
const form = byId('search');
const city = byId('city'), query = byId('q'), extra = byId('extra');
const fruit = byId('fruit-filter');
const cached = new Map();
const params = new URLSearchParams(location.search);
let index, data, result, offset = 0, requestId = 0;
const pageSize = 25;

async function json(path) {
  const response = await fetch(new URL('./data/'+path+'.json', import.meta.url));
  if (!response.ok) throw Error('Snapshot unavailable');
  return response.json();
}
function paint() {
  byId('summary').textContent = result.summary;
  const rows = result.cells.slice(offset, offset+pageSize).map(cells => {
    const tr = document.createElement('tr');
    for (const value of cells) {
      const td = document.createElement('td');
      td.textContent = value;
      tr.append(td);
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
  result = search(data, query.value, extra.value, data.fruits ? fruit.value : '');
  offset = 0;
  paint();
  if (updateUrl) {
    const url = new URL(location.href);
    url.search = '';
    url.searchParams.set('city', city.value);
    if (query.value.trim()) url.searchParams.set('q',query.value.trim());
    if (extra.value) url.searchParams.set(extraKey,extra.value);
    if (data.fruits && fruit.value) url.searchParams.set('fruit',fruit.value);
    history.replaceState(null,'',url);
  }
}
async function loadCity(selected, updateUrl) {
  const sequence = ++requestId, name = city.value;
  data = null;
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
  } catch {
    if (requestId === sequence) byId('coverage').textContent = 'This snapshot could not load. Search again to retry or open a saved city result below.';
  }
}
async function start() {
  const [catalogue, defaults] = await Promise.all([json('index'),json('presets')]);
  index = catalogue;
  const requestedCity = params.get('city') || defaults.city;
  city.value = Object.hasOwn(index.cities,requestedCity) ? requestedCity : defaults.city;
  const preset = !params.has('city') && !params.has('q') && !params.has(extraKey);
  query.value = preset ? defaults.q : params.get('q') || '';
  fruit.value = ['yes','no','unknown'].includes(params.get('fruit')) ? params.get('fruit') : '';
  fruit.addEventListener('change', () => apply());
  city.addEventListener('change', () => {query.value='';fruit.value='';loadCity('', true);});
  extra.addEventListener('change',() => apply());
  form.addEventListener('submit',event => {event.preventDefault(); if (data) apply(); else loadCity('',true);});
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
  await loadCity(preset ? defaults[extraKey] : params.get(extraKey), false);
}
start().catch(() => {byId('coverage').textContent = 'The interactive data could not load. The saved city results remain available below.';});
