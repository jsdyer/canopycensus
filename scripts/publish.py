"""Publish crawlable results calculated from the same snapshots as the interactive tool."""
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import urlencode
from streets import street_panel, maple_change
from walk import walk_card, walk_sources
from fruit import neighbourhoods
from genera import build_comparison
import montreal
from view import example, HEADINGS, HEADLINE, SEARCH_TITLE, LEAD, METHOD, FILTER, QUERY, PLACEHOLDER

def load(path):
    return json.loads(path.read_text(encoding='utf-8'))

def link(url, label):
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'

def table(rows, fruit=False):
    headings = ''.join(f'<th scope="col">{escape(h)}</th>' for h in HEADINGS)
    headings += '<th scope="col" id="fruit-heading"'+('' if fruit else ' hidden')+'>City edible-fruit flag</th>'
    cells = ''.join('<tr>'+''.join(f'<td>{escape(str(c))}</td>' for c in row)+'</tr>' for row in rows)
    return f'<div class="table-scroll" tabindex="0" aria-label="Scrollable results"><table><thead><tr>{headings}</tr></thead><tbody id="records">{cells}</tbody></table></div>'


def specimen_links(examples, cities, home, path, prefix):
    """Shortcuts to illustrated city examples. All examples also have full text links."""
    if path == 'langley/':
        return ''
    plates = {
        'kwanzan-cherries-dunbar-southlands': ('cherry', 'Cherries'),
        'montreal-maple-trees': ('maple', 'Maples'),
        'halifax-oak-trees': ('oak', 'Oaks'),
        'edmonton-edible-fruit-trees': ('fruit', 'Fruit trees'),
    }
    links = []
    for item in examples:
        if item['slug'] not in plates:
            continue
        symbol, label = plates[item['slug']]
        route = 'results/'+item['slug']+'/'
        current = ' aria-current="page"' if path == route else ''
        city = escape(cities[item['city']]['name'])
        links.append(f'<a href="{home}{route}"{current}>'
                     f'<svg aria-hidden="true" viewBox="0 0 144 140"><use href="{prefix}specimens.svg#{symbol}"/></svg>'
                     f'<strong>{label}</strong><span>{city}</span></a>')
    if not links:
        return ''
    return ('<nav class="specimens" aria-label="Illustrated city results">'
            '<p>Explore by city</p>' + ''.join(links) + '</nav>')


def publish(root, stage, page, tool, render):
    config = load(root/'config/explorer.json')
    index = load(stage/'data/index.json')
    examples = config['examples']
    all_urls = []
    home = tool['url']
    result_path = 'results/'
    for item in examples:
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', item['slug']):
            raise ValueError('Invalid example URL')
    if len({i['slug'] for i in examples}) != len(examples):
        raise ValueError('Duplicate saved result')
    cards = '<ul class="cards">' + ''.join('<li>'+link(home+result_path+i['slug']+'/',i['title'])+'<p>'+escape(i['description'])+'</p></li>' for i in examples)+'</ul>'
    notes = '<section class="sources"><h2>Sources and coverage</h2><p>'+escape(METHOD)+'</p><p>Oldest city check '+escape(index['checked_at'])+'. Searches run in your browser.</p><ul>'
    for info in index['cities'].values():
        date_range = ' · '+info['first']+' to '+info['last'] if 'first' in info else ''
        edition = ' City data updated '+info['source_updated_at'][:10]+' UTC.' if info.get('source_updated_at') else ''
        notes += '<li><strong>'+escape(info['name'])+'</strong>'+escape(date_range)+'<p>'+escape(info['scope'])+' Checked '+escape(info.get('checked_at',index['checked_at']))+'.'+escape(edition)+'</p>'+link(info['source'],info['publisher'])+' · '+link(info['licence'],'Use terms')+'</li>'
    notes += '</ul></section>'
    related = '<nav aria-label="Related reading"><h2>Related tools and field notes</h2>'+ ' · '.join(link(url,title) for title,url in config['related'])+'</nav>'
    def write(path, prefix, headline, description, content, search_title, script=False, sources=None):
        view = page.replace('<!--headline-->', escape(headline)).replace('<!--lead-->',escape(description))
        if not path:
            view = view.replace('href="/{{TOOL_ID}}/#search"', 'href="#search"')
        view = view.replace('<!--specimens-->', specimen_links(examples, index['cities'], home, path, prefix))
        view = view.replace('<!--content-->', content).replace('<!--sources-->',sources or notes).replace('<!--related-->',related)
        view = view.replace('<!--search-title-->', escape(search_title))
        if path == montreal.ENGLISH:
            alternates = (
                '<link rel="alternate" hreflang="en-CA" href="https://coolcode.ca'+home+montreal.ENGLISH+'">'
                '<link rel="alternate" hreflang="fr-CA" href="https://coolcode.ca'+home+montreal.PATH+'">')
            view = view.replace('</head>', alternates+'</head>')
        view = view.replace('<!--interactive-->', '<script type="module" src="./app.mjs?v=streets2"></script>' if script else '')
        record = dict(tool, url=home+path, description=description)
        if path:
            if path != 'langley/':
                record['title'] = headline
                view = view.replace(' · {{TITLE}} · CoolCode</title>', ' · '+escape(tool['title'])+' · CoolCode</title>')
        target = stage/path
        target.mkdir(exist_ok=True, parents=True)
        (target/'index.html').write_text(render(view, record, prefix), encoding='utf-8')
        all_urls.append('https://coolcode.ca'+home+path)
    def preview(preset):
        data = load(stage/'data'/ (preset['city']+'.json'))
        summary, rows = example(data,preset)
        return '<p id="summary" aria-live="polite">'+escape(summary)+'</p>'+table(rows, bool(data.get('fruits')))
    first = examples[0]
    params = {k:first[k] for k in ('city','q','area','fruit') if first.get(k)}
    options = ''.join(f'<option value="{escape(k)}">{escape(v["name"])}</option>' for k,v in index['cities'].items())
    controls = ('<div class="lookup"><div class="search-title"><h2>Search the records</h2>'
                '<button id="reset" type="button" hidden>Clear filters</button></div>')
    controls += '<form id="search"><label>City<select name="city" id="city">'+options+'</select></label><label>'+escape(QUERY)+'<input name="q" id="q" type="search" value="'+escape(first['q'],quote=True)+'" placeholder="'+escape(PLACEHOLDER,quote=True)+'"></label><label>'+escape(FILTER)+'<select id="extra"><option value="">All</option></select></label><label id="fruit-control" hidden>City edible-fruit flag<select id="fruit-filter"><option value="">All records</option><option value="yes">Yes</option><option value="no">No</option><option value="unknown">Unreported</option></select></label><button type="submit">Search</button></form></div>'
    controls += ('<div id="botany" hidden><p id="tree-match" role="status"></p>'
                 '<p id="tree-tip">Is a tree native to this province? Try '
                 '<a href="?city=halifax&amp;species=Acer+rubrum#search">red maple in Halifax</a>. '
                 'Plant Atlas links use the recorded scientific name. A planted tree can grow outside its native range.</p></div>'
                 '<p id="coverage"></p>')
    output = street_panel(load(root/'config/streets.json'), load(stage/'data/vancouver.json'), index['cities']['vancouver'])
    output += maple_change(load(stage/'data/maple-december-2026.json'))
    output += '<section class="panel">'+controls+preview(first)+'<div id="paging" hidden><button type="button" id="prev">Previous</button><span id="range"></span><button type="button" id="next">Next</button></div></section>'
    output += '<noscript><p>The displayed example is available without JavaScript. Open a saved result for its full source notes.</p></noscript>'
    output += build_comparison(stage, index)
    output += '<section><h2>Saved city results</h2>'+cards+'</section>'
    (stage/'data/presets.json').write_text(json.dumps(params,ensure_ascii=False), encoding='utf-8')
    write('', './', HEADLINE, LEAD, output, SEARCH_TITLE, True)
    write(result_path, '../', 'Saved city results', 'Explore precomputed city results from '+tool['title']+'.', cards, tool['title']+' city results')
    for item in examples:
        params = {k:item[k] for k in ('city','q','area','fruit','genus') if item.get(k)}
        body = '<section class="panel"><h2>What the records show</h2>'+preview(item)+ '<p>'+link(home+'?'+urlencode(params),'Explore all matching records')+'</p></section>'
        if item['slug'] == 'montreal-maple-trees':
            body = '<p class="language-switch"><a lang="fr-CA" hreflang="fr-CA" href="'+home+montreal.PATH+'">Version française — Les érables recensés à Montréal</a></p>'+body
            body = body.replace('>Records</th>', '>Tree inventory records</th>').replace('>Area</th>', '>Borough</th>')
            body += ('<section class="panel"><h2>How to read these records</h2>'
                     '<p>Each count is a group of tree inventory entries for the same recorded location, species and borough. Location is the street name, or the park name when the street is missing and a park is supplied. The location labels do not all identify parks.</p>'
                     '<p>The maple selection uses the botanical genus <i>Acer</i> exactly, rather than a text search. A planting-year range covers only records with a usable recorded year. Coverage is the consolidated inventory, not all trees or all Montréal boroughs.</p></section>')
        if item.get('fruit') == 'yes':
            body += neighbourhoods(load(stage/'data'/(item['city']+'.json')), home)
        body += '<section><h2>More city results</h2>'+cards+'</section>'
        write(result_path+item['slug']+'/', '../../', item['title'], item['description'], body, item['title'])
    french_template = (root/'config/montreal-fr.html').read_text(encoding='utf-8')
    french_content = montreal.content(load(stage/'data/montreal.json'),index['cities']['montreal'])
    french_record = dict(tool, url=home+montreal.PATH, title=montreal.TITLE, description=montreal.DESCRIPTION)
    french_path = stage/montreal.PATH
    french_path.mkdir(parents=True,exist_ok=True)
    (french_path/'index.html').write_text(render(french_template.replace('<!--content-->',french_content),
                                                   french_record,'../../../'),encoding='utf-8')
    all_urls.append('https://coolcode.ca'+home+montreal.PATH)
    from xml.etree.ElementTree import Element, SubElement, ElementTree
    walk = load(root/'config/langley-counts.json')
    clues = load(root/'config/langley-clues.json')
    write('langley/', '../', 'Fort to Fort tree hunt',
          'Compare the trees in Langley’s municipal inventory with what you can see from a public trail.',
          walk_card(walk, clues) + '<script type="module" src="../walk.mjs"></script>',
          'Fort Langley tree walk', sources=walk_sources(walk))
    urlset = Element('urlset', xmlns='http://www.sitemaps.org/schemas/sitemap/0.9')
    for url in all_urls:
        SubElement(SubElement(urlset,'url'),'loc').text=url
    ElementTree(urlset).write(stage/'sitemap.xml', encoding='utf-8', xml_declaration=True)
