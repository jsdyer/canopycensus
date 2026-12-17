export function fold(value) {
  return String(value).normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase();
}
export function options(data) {
  return [...data.areas].sort((a, b) => a.localeCompare(b, 'en-CA'));
}
export const extraKey = 'area';
export function search(data, query, area, fruit = '', exact = '') {
  const terms = fold(query).trim().split(/\s+/).filter(Boolean);
  const matches = [];
  let base = 0, total = 0, dated = 0;
  for (const [a, s, t, n, k, lo, hi, f] of data.rows) {
    const district = data.areas[a], street = data.streets[s], species = data.species[t];
    if (area && district !== area) continue;
    base += n;
    const [flag, kind] = data.fruits?.[f] || ['', ''];
    if (fruit && flag !== fruit) continue;
    const hay = fold([district, street, ...species, kind].join(' '));
    if (exact ? species[1] !== exact : !terms.every(term => hay.includes(term))) continue;
    total += n;
    dated += k;
    const span = lo === hi ? String(lo) : lo + '–' + hi;
    const cells = [street, species[0], district, n.toLocaleString('en-CA'), k ? span+' ('+k.toLocaleString('en-CA')+' dated)' : 'Unreported'];
    if (data.fruits) cells.push(({yes:'Yes', no:'No', unknown:'Unreported'})[flag] + (kind ? ' · '+kind : ''));
    matches.push({n, cells, botanical:species[1]});
  }
  matches.sort((a,b) => b.n-a.n || a.cells[0].localeCompare(b.cells[0]) || a.cells[1].localeCompare(b.cells[1]));
  const share = base ? (100 * total / base).toFixed(1) : '0.0';
  return {botanical: matches.map(x=>x.botanical), cells: matches.map(x => x.cells), summary: total.toLocaleString('en-CA')+' matching inventory records ('+share+'% of '+base.toLocaleString('en-CA')+' records in '+(area || 'this city inventory')+').'+(data.fruits ? ' '+dated.toLocaleString('en-CA')+' matching records have a reported planting date through the snapshot check.' : '')};
}
