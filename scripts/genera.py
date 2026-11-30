"""Compare the same recorded botanical genus across differently scoped inventories."""
from collections import Counter
from html import escape
import json
import re

def build_comparison(stage, index):
    by_genus = {}
    for city in index['cities']:
        data = json.loads((stage/'data'/(city+'.json')).read_text())
        totals = Counter()
        for _,_,species,n,*_ in data['rows']:
            genus = data['species'][species][1].split(' ',1)[0].capitalize()
            if re.fullmatch('[A-Z][a-z]{2,}',genus) and genus not in ('Unknown','Unidentified','Unspecified','Other'):
                totals[genus] += n
        for genus,n in totals.items():
            by_genus.setdefault(genus,{})[city] = n
    (stage/'data/genera.json').write_text(json.dumps(by_genus,ensure_ascii=False,separators=(',',':')))
    selected = 'Acer'
    options = ''.join('<option'+(' selected' if g==selected else '')+'>'+escape(g)+'</option>' for g in sorted(by_genus))
    rows = ''
    for city,info in index['cities'].items():
        value = by_genus[selected].get(city,0)
        rows += f'<tr><td>{escape(info["name"])}</td><td>{value:,}</td><td>{info["count"]:,}</td><td>{value/info["count"]*100:.1f}%</td></tr>'
    return ('<section class="panel"><h2>Compare a genus across cities</h2><p>What share of each public inventory belongs to the same botanical genus? Acer is maple, Quercus is oak and Prunus includes cherries and plums. Each city surveys a different area.</p>'
            '<label>Recorded genus<select id="genus">'+options+'</select></label><div class="table-scroll"><table><thead><tr><th>City</th><th>Matching records</th><th>All records</th><th>Share</th></tr></thead><tbody id="genus-results">'+rows+'</tbody></table></div></section>')
