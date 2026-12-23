import {search} from './model.mjs?v=genus2';

const id = name => document.getElementById(name);
const form = id('search'), query = id('q'), area = id('extra');
const status = id('fr-status'), pageSize = 25;
const format = n => n.toLocaleString('fr-CA');
let data, result, offset = 0;

function paint() {
  id('summary').textContent = result.summary;
  const rows = result.cells.slice(offset, offset + pageSize).map((cells,i) => {
    const row = document.createElement('tr');
    cells.forEach(value => {
      const cell = document.createElement('td');
      cell.textContent = value;
      row.append(cell);
    });
    const botanical = document.createElement('i');
    botanical.textContent = result.botanical[offset+i];
    row.cells[1].append(botanical);
    return row;
  });
  id('records').replaceChildren(...rows);
  status.hidden = rows.length !== 0;
  status.textContent = rows.length ? '' : 'Aucun érable ne correspond à ces critères. Essayez un autre lieu, une autre essence ou effacez les filtres.';
  id('paging').hidden = result.cells.length <= pageSize;
  id('prev').disabled = offset === 0;
  id('next').disabled = offset + pageSize >= result.cells.length;
  id('range').textContent = format(offset+1)+'–'+format(Math.min(offset+pageSize,result.cells.length))+' sur '+format(result.cells.length)+' groupes';
}

function apply() {
  if (!data) return;
  result = search(data, query.value, area.value, '', '', 'Acer', 'fr-CA');
  offset = 0;
  paint();
}
async function init() {
  const response = await fetch(new URL('./data/montreal.json',import.meta.url));
  if (!response.ok) throw new Error('Snapshot unavailable');
  data = await response.json();
  if (!Array.isArray(data.rows)) throw new Error('Invalid snapshot');
  id('reset').hidden = false;
  apply();
  form.addEventListener('submit', event => {event.preventDefault(); apply();});
  area.addEventListener('change', apply);
  id('reset').addEventListener('click', () => {query.value='';area.value='';apply();query.focus();});
  id('prev').addEventListener('click', () => {offset=Math.max(0,offset-pageSize);paint();});
  id('next').addEventListener('click', () => {offset+=pageSize;paint();});
}
init().catch(() => {
  status.hidden = false;
  status.textContent = 'Impossible de charger les filtres. Les premiers résultats et les sources demeurent disponibles. Réessayez en rechargeant la page.';
  form.addEventListener('submit', event => event.preventDefault());
});
