export function fold(value) {
  return String(value).normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase();
}
export function options(data) {
  return [...data.areas].sort((a, b) => a.localeCompare(b, 'en-CA'));
}
export const extraKey = 'area';
export function search(data, query, area) {
  const terms = fold(query).trim().split(/\s+/).filter(Boolean);
  const matches = [];
  let base = 0, total = 0;
  for (const [a, s, t, n, k, lo, hi] of data.rows) {
    const district = data.areas[a], street = data.streets[s], species = data.species[t];
    if (area && district !== area) continue;
    base += n;
    const hay = fold([district, street, ...species].join(' '));
    if (!terms.every(term => hay.includes(term))) continue;
    total += n;
    const span = lo === hi ? String(lo) : lo + '–' + hi;
    matches.push({n, cells: [street, species[0], district, n.toLocaleString('en-CA'), k ? span+' ('+k.toLocaleString('en-CA')+' dated)' : 'Unreported']});
  }
  matches.sort((a,b) => b.n-a.n || a.cells[0].localeCompare(b.cells[0]) || a.cells[1].localeCompare(b.cells[1]));
  const share = base ? (100 * total / base).toFixed(1) : '0.0';
  return {cells: matches.map(x => x.cells), summary: total.toLocaleString('en-CA')+' matching inventory records ('+share+'% of '+base.toLocaleString('en-CA')+' records in '+(area || 'this city inventory')+').'};
}
