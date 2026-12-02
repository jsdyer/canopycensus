"""Compare the municipality's own fruit classification with its neighbourhood denominator."""
from collections import Counter, defaultdict
from html import escape
from urllib.parse import urlencode


def neighbourhoods(data, home):
    areas = defaultdict(Counter)
    for a, _, _, n, dated, _, _, f in data['rows']:
        area = areas[data['areas'][a]]
        flag, _ = data['fruits'][f]
        area['all'] += n
        area[flag] += n
        if flag == 'yes':
            area['dated'] += dated
    top = sorted(areas.items(), key=lambda item: (-item[1]['yes'], item[0]))[:15]
    rows = []
    for name, counts in top:
        url = home + '?' + urlencode({'city':'edmonton','area':name,'fruit':'yes'})
        rows.append(f'<tr><th scope="row"><a href="{escape(url,quote=True)}">{escape(name)}</a></th>'
                    f'<td>{counts["yes"]:,}</td><td>{counts["all"]:,}</td>'
                    f'<td>{100*counts["yes"]/counts["all"]:.1f}%</td><td>{counts["dated"]:,}</td></tr>')
    return ('<section class="panel"><h2>Edmonton neighbourhoods with the most flagged records</h2>'
            '<p>The table ranks the first 15 neighbourhoods by flagged records. The percentage divides flagged entries by all inventoried trees in that neighbourhood. Select a name to inspect its species and location types.</p>'
            '<div class="table-scroll" tabindex="0"><table><thead><tr><th>Neighbourhood</th><th>Flagged</th><th>All records</th><th>Flagged share</th><th>Flagged with dates</th></tr></thead><tbody>'
            + ''.join(rows) + '</tbody></table></div>'
            '<p>The date column counts reported planting dates through the check date. Many Edmonton records share June 1, 1990. Treat a recorded year as an inventory field rather than a verified tree age. A fruit label alone cannot establish ripeness, safe identification or harvesting permission.</p></section>')
