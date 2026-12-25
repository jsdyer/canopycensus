import {genusMatches} from './model.mjs?v=streets1';

// Count each inventory entry once, including rows with no usable genus in the base.
export function streetCounts(data, genus) {
  const hits = data.species.map(([,latin]) => genusMatches(latin,genus));
  const groups = new Map();
  for (const [,s,t,n] of data.rows) {
    const label = data.streets[s];
    if (!groups.has(label)) groups.set(label,{label, count:0, total:0});
    const group = groups.get(label);
    group.total += n;
    if (hits[t]) group.count += n;
  }
  return groups;
}

export function compareStreets(a, b, share) {
  // Compare exact fractions to keep small differences even if labels round alike.
  const diff = share ? a.count*b.total - b.count*a.total : a.count - b.count;
  const scale = Math.max(1,a.count,b.count);
  const values = [a,b].map(group=>({
    ...group,
    width: 100*group.count/(share ? group.total : scale)
  }));
  return {values, winner:diff===0 ? '' : diff>0 ? a.label : b.label};
}

const number = n => n.toLocaleString('en-CA');
const id = key => document.getElementById(key);

export function setupStreets(data, params) {
  const panel = id('streets');
  const {trees,pairs} = JSON.parse(panel.dataset.config);
  const rows = [...panel.querySelectorAll('.sign-row')];
  const signs = rows.map(row=>row.querySelector('select'));
  const tree = id('street-genus'), next = id('next-sign');
  const labels = data.streets.filter(s=>s!=='Street unreported').sort(new Intl.Collator('en-CA',{numeric:true}).compare);
  for (const sign of signs) sign.replaceChildren(...labels.map(s=>new Option(s,s)));
  tree.replaceChildren(...Object.entries(trees).map(([g,name])=>new Option(name+' ('+g+')',g)));
  let share = params.get('measure')==='share';
  let counts, cachedGenus, nextIndex;

  function applyPair([first, second, genus]) {
    signs[0].value = first;
    signs[1].value = second;
    tree.value = genus;
  }

  function update(write=true) {
    const [first,second] = signs.map(sign=>sign.value);
    const genus = tree.value;
    if (genus!==cachedGenus) {
      counts = streetCounts(data,genus);
      cachedGenus = genus;
    }
    const {values,winner} = compareStreets(counts.get(first),counts.get(second),share);
    const name = trees[genus].toLowerCase();
    id('street-title').textContent = share ? 'Where do '+name+' make up a larger share?' : 'Which street has more '+name+'?';
    id('street-count').setAttribute('aria-pressed',String(!share));
    id('street-share').setAttribute('aria-pressed',String(share));
    const selection = new URLSearchParams({first,second,tree:genus,measure:share?'share':'count'});
    const href = '?'+selection+'#streets';
    id('sign-link').href = href;
    if (write) {
      const current = new URL(location.href);
      for (const [key,value] of selection) current.searchParams.set(key,value);
      current.hash='streets';
      history.replaceState(null,'',current);
    }
    values.forEach(({label,count,total,width},i)=>{
      const row = rows[i];
      const filter = new URLSearchParams(selection);
      filter.set('city','vancouver');
      filter.set('street',label);
      const all = row.querySelector('.all-street');
      all.href = '?'+filter+'#search';
      all.textContent = (share ? number(count)+' of ' : 'of ')+number(total)+' records';
      all.setAttribute('aria-label','All '+number(total)+' records on '+label);
      const result = row.querySelector('.sign-result');
      filter.set('genus',genus);
      result.href = '?'+filter+'#search';
      const value = share ? width.toFixed(1)+'%' : number(count);
      result.querySelector('strong').textContent = value;
      result.querySelector('.track span').style.width = width+'%';
      result.setAttribute('aria-label',label+' · '+name+' · '+value+' · See matching records');
    });
    const gap = Math.abs(values[0].count-values[1].count);
    let verdict = 'The two streets tie.';
    if (winner && share) {
      const countLeader = compareStreets(...values,false).winner;
      verdict = winner+' has the larger share'+(countLeader && countLeader!==winner ? ', even with fewer matches.' : '.');
    } else if (winner) {
      verdict = winner+' has '+number(gap)+' more '+(gap===1 ? 'match.' : 'matches.');
    }
    const scale = share ? 'A full bar is 100% of that street’s records.' : 'Try Share to compare the proportion on each street.';
    id('sign-verdict').textContent = verdict+' '+scale;
    nextIndex = (1+pairs.findIndex(([a,b,g])=>first===a && second===b && genus===g))%pairs.length;
    const [a,b,g] = pairs[nextIndex];
    next.textContent = 'Try '+trees[g].toLowerCase()+' on '+(b===second || b===first ? a : b)+' →';
    next.title = a+' and '+b+' · '+trees[g];
    // Avoid comparing a street against itself.
    signs.forEach((sign,i)=>{
      const old = sign.querySelector('option:disabled');
      if (old) old.disabled = false;
      sign.options[signs[1-i].selectedIndex].disabled = true;
    });
  }
  const requested = [params.get('first'),params.get('second'),params.get('tree')];
  const valid = labels.includes(requested[0]) && labels.includes(requested[1]) &&
    requested[0]!==requested[1] && Object.hasOwn(trees,requested[2]);
  applyPair(valid ? requested : pairs[0]);
  for (const control of [...signs,tree]) control.addEventListener('change',()=>update());
  id('street-count').onclick = ()=>{share=false;update();};
  id('street-share').onclick = ()=>{share=true;update();};
  next.onclick = ()=>{applyPair(pairs[nextIndex]);update();};
  update(false);
  if (!valid && params.has('first')) id('sign-verdict').textContent = 'That pair is unavailable. Showing the opening example instead.';
  id('sign-fallback').hidden = true;
  id('sign-game').hidden = false;
}
