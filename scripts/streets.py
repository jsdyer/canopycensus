"""Vancouver street signs and a first comparison readable without scripts."""
from html import escape
import json

from view import genus_matches


def street_panel(config, data, info):
    trees, pairs = config['trees'], config['pairs']
    streets = set(data['streets'])
    for left, right, genus in pairs:
        if left == right or left not in streets or right not in streets or genus not in trees:
            raise ValueError('Review Vancouver street pair')
    first, second, tree = pairs[0]
    totals = {first: [0, 0], second: [0, 0]}
    for _, s, t, n, *_ in data['rows']:
        street = data['streets'][s]
        if street in totals:
            totals[street][1] += n
            if genus_matches(data['species'][t][1], tree):
                totals[street][0] += n
    summary = ' '.join(f'{escape(street)} has {count:,} matches in {total:,} records ({100*count/total:.1f}%).'
                       for street, (count, total) in totals.items())
    rows = ''.join(f"""
      <div class="sign-row">
        <select class="sign" aria-label="{name} Vancouver street"></select>
        <a class="sign-result" href="#search">
          <span class="track" aria-hidden="true"><span></span></span>
          <strong></strong>
        </a>
        <a class="all-street" href="#search"></a>
      </div>""" for name in ['First', 'Second'])
    return f"""
    <section class="panel streets" id="streets" aria-labelledby="street-title"
             data-config="{escape(json.dumps(config))}">
      <p class="sign-date">Vancouver · Public trees · <span>Checked {escape(info['checked_at'])}</span></p>
      <h2 id="street-title">Which street has more {escape(trees[tree].lower())}?</h2>
      <p id="sign-fallback">{summary} Compare exact street labels and the botanical genus {escape(tree)}.</p>
      <div id="sign-game" hidden>
        <div class="sign-controls">
          <select aria-label="Tree group" id="street-genus"></select>
          <div class="sign-mode" role="group" aria-label="Measure">
            <button type="button" id="street-count">Count</button>
            <button type="button" id="street-share">Share</button>
          </div>
        </div>
        <div class="sign-rows">{rows}</div>
        <p id="sign-verdict" role="status"></p>
        <button type="button" id="next-sign"></button>
        <a id="sign-link" href="#streets">Link to this comparison</a>
      </div>
      <details class="sign-notes">
        <summary>How to check the numbers</summary>
        <p>In the <a href="{escape(info['source'])}">City of Vancouver public trees file</a>,
        group <code>address</code> by street after removing the civic number. Match the whole
        label across all neighbourhoods. Count rows with the selected <code>genus_name</code>
        and divide by all rows for that label, including stumps and unnamed entries, for the share.
        In Count, the larger value fills its bar. Select a bar for matching groups or the total for every group.</p>
        <p>These are public inventory records by address. A zero means no recorded match.
        Private trees, street lengths and the origins of street names are outside this comparison.
        The city may update the file after the check date.</p>
      </details>
    </section>"""


def maple_change(edition):
    """Recheck the claim against the pinned groups, independent of later city refreshes."""
    groups = edition['groups']
    changed = [row for row in groups if row[3] != row[4]]
    if (changed != [['Shaughnessy', 'Endeavor Elm', 'Ulmus xx', 0, 1]]
            or len({tuple(row[:3]) for row in groups}) != len(groups)
            or any(type(n) is not int or n < 0 for row in groups for n in row[3:])):
        raise ValueError('Review the Maple St groups and the elm comparison')
    counts = []
    for i, key, expected in [(3, 'before', 414), (4, 'after', 415)]:
        total = sum(row[i] for row in groups)
        maples = sum(row[i] for row in groups if genus_matches(row[2], 'Acer'))
        if (maples, total) != (154, expected):
            raise ValueError('Review December Maple St denominators')
        counts.append(f'<li>{escape(edition[key]["checked"])} · {maples} of {total} records · <strong>{100 * maples / total:.1f}%</strong></li>')
    return f"""
    <aside id="maple-change" aria-label="Two December checks on Maple St">
      <details>
        <summary>Maple St’s maple share fell from 37.2% to 37.1%. Did it lose a maple?</summary>
        <p><strong>The maple count stayed at 154.</strong> One group changed between our two checks of Vancouver’s inventory.</p>
        <ul>{''.join(counts)}</ul>
        <p>Shaughnessy gained one <strong>Endeavor Elm</strong> record on Maple St. That extra entry raised the total by one. The file can’t tell us when the tree was planted.</p>
        <p>These two checks are fixed. The street comparison above follows the regular city refreshes.</p>
        <p><a href="./data/maple-december-2026.json">Compare all {len(groups)} groups</a> ·
          <a href="https://opendata.vancouver.ca/explore/dataset/public-trees/">City of Vancouver · Public Trees</a> ·
          <a href="#maple-change">Link to this question</a></p>
      </details>
    </aside>"""
