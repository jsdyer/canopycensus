"""Read a stable edition of Edmonton's public tree inventory using projected CSV pages."""
import json
from urllib.parse import urlencode

from network import download
from inventory import checked_csv

PAGE_SIZE = 50000
BASE = 'https://data.edmonton.ca/resource/eecg-fc54'
META = 'https://data.edmonton.ca/api/views/eecg-fc54'
FIELDS = ['neighbourhood_name', 'location_type', 'species', 'species_botanical', 'planted_date',
          'bears_edible_fruit', 'type_of_edible_fruit']


def edmonton_rows(temp):
    def edition(tag):
        meta = json.loads(download(META, temp/f'edmonton-edition-{tag}.json').read_text())
        count_url = BASE+'.json?'+urlencode({'$select': 'count(*) as total'})
        count = json.loads(download(count_url, temp/f'edmonton-count-{tag}.json').read_text())
        return meta['rowsUpdatedAt'], int(count[0]['total'])

    before = edition('start')
    seen = set()
    for offset in range(0, before[1], PAGE_SIZE):
        query = {'$select': ':id as check_id,' + ','.join(FIELDS), '$order': ':id', '$limit': PAGE_SIZE, '$offset': offset}
        path = download(BASE+'.csv?'+urlencode(query), temp/f'edmonton-verified-{offset}.csv')
        # The portal row ID is only a page consistency check inside this one edition.
        for r in checked_csv(path, ['check_id', *FIELDS]):
            key = r['check_id'].strip()
            if not key or key in seen:
                raise ValueError(f'Empty or repeated Edmonton record on page at offset {offset}')
            seen.add(key)
            flag = r['bears_edible_fruit'].strip().lower()
            if flag not in ('true', 'false', ''):
                raise ValueError('Unknown Edmonton fruit flag')
            name = r['type_of_edible_fruit'].strip().splitlines()
            fruit = (('yes' if flag == 'true' else 'no' if flag == 'false' else 'unknown'),
                     name[0].strip() if flag == 'true' and name else '')
            yield (r['neighbourhood_name'], r['location_type'], r['species'], r['species_botanical'],
                   '', r['planted_date'], fruit)
        if len(seen) != min(offset + PAGE_SIZE, before[1]):
            raise ValueError(f'Unexpected Edmonton page length at offset {offset}')
    if not seen or before != edition('end'):
        raise ValueError('Edmonton inventory changed or was incomplete during collection')
