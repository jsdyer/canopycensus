// Only exact two-word scientific labels qualify. A municipal inventory can
// include horticultural varieties even when it records a species-level label.
export const provinces = Object.freeze({vancouver:'BC',montreal:'QC',edmonton:'AB',halifax:'NS'});
export const binomial = name => typeof name==='string' && /^[A-Z][a-z]+ [a-z][a-z-]+$/.test(name);

export function acceptedNames(ids) {
  const names = new Map();
  for (const [id,name] of Object.entries(ids)) {
    if (!/^\d+$/.test(id) || !binomial(name)) continue;
    names.set(name, names.has(name) ? null : id);
  }
  return names;
}
export function statusLink(names, city, name) {
  const taxon=names.get(name);
  if (!taxon || !Object.hasOwn(provinces,city)) return null;
  return '/plantatlas/?'+new URLSearchParams({taxon,species:name,province:provinces[city]})+'#native';
}
export function incoming(params,cities) {
  if (!params.has('species')) return null;
  const city=params.get('city'), name=params.get('species');
  if (!Object.hasOwn(cities,city) || !binomial(name) || params.getAll('species').length!==1 ||
      params.getAll('city').length!==1) return {invalid:true};
  return {city,name};
}
