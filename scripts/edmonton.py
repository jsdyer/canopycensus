"""Read a stable edition of Edmonton's public tree inventory using projected CSV pages."""
import csv
import json
from urllib.parse import urlencode

from network import download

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
    n = 0
    size = 50000
    for offset in range(0, before[1], size):
        query = {'$select': ','.join(FIELDS), '$order': ':id', '$limit': size, '$offset': offset}
        path = download(BASE+'.csv?'+urlencode(query), temp/f'edmonton-trees-{offset}.csv')
        with path.open(encoding='utf-8-sig', newline='') as stream:
            reader = csv.DictReader(stream)
            if reader.fieldnames != FIELDS:
                raise ValueError('Unexpected Edmonton tree fields')
            for r in reader:
                flag = r['bears_edible_fruit'].strip().lower()
                if flag not in ('true', 'false', ''):
                    raise ValueError('Unknown Edmonton fruit flag')
                name = r['type_of_edible_fruit'].strip().splitlines()
                fruit = (('yes' if flag == 'true' else 'no' if flag == 'false' else 'unknown'),
                         name[0].strip() if flag == 'true' and name else '')
                yield (r['neighbourhood_name'], r['location_type'], r['species'], r['species_botanical'],
                       '', r['planted_date'], fruit)
                n += 1
    if n != before[1] or before != edition('end'):
        raise ValueError('Edmonton inventory changed or was incomplete during collection')
