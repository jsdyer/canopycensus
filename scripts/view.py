from unicodedata import normalize, combining

HEADINGS = ['Recorded location', 'Tree', 'Area', 'Records', 'Planting years']
FILTER = 'Neighbourhood or borough'
QUERY = 'Street, park or species'
PLACEHOLDER = 'e.g. Kwanzan, oak or Érable'
HEADLINE = 'Which trees line your street?'
LEAD = 'Search municipal tree inventories by species, street or neighbourhood.'
SEARCH_TITLE = 'Public trees by street and species in Vancouver, Edmonton, Montréal and Halifax'
COLOUR = '#284739'
METHOD = 'Counts refer to inventory entries. City survey areas and the treatment of parks differ. A planting-year range covers only entries with a valid reported year. These inventories do not measure canopy cover, tree age or flowering dates.'


def fold(text):
    return ''.join(c for c in normalize('NFKD', text.casefold()) if not combining(c))


def genus_matches(scientific, genus):
    """Use the first botanical-name token, not an arbitrary substring."""
    return not genus or scientific.strip().split(' ', 1)[0].casefold() == genus.casefold()


def example(data, preset):
    entries = []
    query = fold(preset['q']).split()
    denominator = total = known = 0
    for a,s,t,n,k,lo,hi,*extra in data['rows']:
        area,street = data['areas'][a],data['streets'][s]
        species = data['species'][t]
        if preset.get('area') and area != preset['area']:
            continue
        denominator += n
        flag, kind = data['fruits'][extra[0]] if extra else ('', '')
        if preset.get('fruit') and flag != preset['fruit']:
            continue
        hay = fold(' '.join([area,street,*species,kind]))
        if not genus_matches(species[1], preset.get('genus')) or not all(term in hay for term in query):
            continue
        total += n
        known += k
        year = (str(lo) if lo == hi else f'{lo}–{hi}') + f' ({k:,} dated)' if k else 'Unreported'
        cells = [street, species[0], area, f'{n:,}', year]
        if extra:
            cells.append((flag.title() if flag != 'unknown' else 'Unreported') + (' · '+kind if kind else ''))
        entries.append((n,cells))
    entries.sort(key=lambda row:(-row[0],row[1][0],row[1][1]))
    if not entries:
        raise ValueError('No inventory records for ' + preset['slug'])
    share = total / denominator * 100
    scope = preset.get('area') or 'the selected city inventory'
    summary = f'{total:,} matching inventory records, or {share:.1f}% of the {denominator:,} records in {scope}.'
    if 'fruits' in data:
        summary += f' {known:,} matching records have a reported planting date through the snapshot check.'
    return summary, [cells for n,cells in entries[:12]]
