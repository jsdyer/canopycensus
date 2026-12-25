export function fold(value) {
  return String(value).normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase();
}
export function options(data) {
  return [...data.areas].sort((a, b) => a.localeCompare(b, 'en-CA'));
}
export const extraKey = 'area';
export function genusMatches(scientific, genus) {
  return !genus || String(scientific).trim().split(/\s+/,1)[0].toLowerCase() === genus.toLowerCase();
}
export function search(data, query, area, fruit = '', exact = '', genus = '', locale = 'en-CA', streetOnly = '') {
  const french = locale === 'fr-CA';
  const fmt = num => num.toLocaleString(locale);
  const translate = value => french ? ({'Area unreported':'Arrondissement non renseigné','Street unreported':'Lieu non renseigné','Unspecified tree':'Arbre non précisé'})[value] || value : value;
  const terms = fold(query).trim().split(/\s+/).filter(Boolean);
  const matches = [];
  let base = 0, total = 0, dated = 0;
  for (const [a, s, t, n, k, lo, hi, f] of data.rows) {
    const district = data.areas[a], street = data.streets[s], species = data.species[t];
    if (area && district !== area || streetOnly && street !== streetOnly) continue;
    base += n;
    const [flag, kind] = data.fruits?.[f] || ['', ''];
    if (fruit && flag !== fruit) continue;
    const hay = fold([district, street, ...species, kind].join(' '));
    if (!genusMatches(species[1],genus) || (exact ? species[1] !== exact : !terms.every(term => hay.includes(term)))) continue;
    total += n;
    dated += k;
    const span = lo === hi ? String(lo) : lo + '–' + hi;
    const cells = [translate(street), french ? species[2] || species[1] || 'Essence non précisée' : species[0], translate(district), fmt(n), k ? span+' ('+fmt(k)+(french?' datés)':' dated)') : french?'Non renseignées':'Unreported'];
    if (data.fruits) cells.push(({yes:'Yes', no:'No', unknown:'Unreported'})[flag] + (kind ? ' · '+kind : ''));
    matches.push({n, cells, botanical:species[1]});
  }
  matches.sort((a,b) => b.n-a.n || a.cells[0].localeCompare(b.cells[0]) || a.cells[1].localeCompare(b.cells[1]));
  const share = base ? 100 * total / base : 0;
  const percent = share.toLocaleString(locale,{minimumFractionDigits:1,maximumFractionDigits:1});
  const place = [streetOnly, area].filter(Boolean).join(', ') || 'this city inventory';
  const summary = french
    ? fmt(total)+' érables recensés ('+percent+' % des '+fmt(base)+' fiches de '+(area?'l’arrondissement sélectionné':'l’inventaire consolidé')+'). '+fmt(dated)+' fiches comportent une année de plantation exploitable.'
    : fmt(total)+' matching inventory records ('+percent+'% of '+fmt(base)+' records in '+place+').'+(data.fruits ? ' '+fmt(dated)+' matching records have a reported planting date through the snapshot check.' : '');
  return {total, base, dated, botanical: matches.map(x=>x.botanical), cells: matches.map(x => x.cells), summary};
}
