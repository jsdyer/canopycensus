"""Aggregate the cities' public inventory rows without publishing civic numbers."""
import csv
from collections import defaultdict
from datetime import date
import json
from pathlib import Path
import re
import tempfile

from network import arcgis_rows, download

ROOT = Path(__file__).resolve().parents[1]
VAN = 'https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets/public-trees/exports/csv?select=asset_id%2Caddress%2Ccommon_name%2Cgenus_name%2Cspecies_name%2Clocal_area&delimiter=%3B'
MTL = 'https://donnees.montreal.ca/dataset/b89fd27d-4b49-461b-8e54-fa2b34a628c4/resource/64e28fe6-ef37-437a-972d-d1d3f1f7d891/download/arbres-publics.csv'
HRM = 'https://services2.arcgis.com/11XBiaBYA9Ep0yNJ/arcgis/rest/services/Public_Trees/FeatureServer/0'
CIVIC = re.compile(r'^\d+(?:[-–]\d+)?[a-z]?\s+', re.I)


def words(value):
    value = ' '.join(str(value or '').split())
    return value.title() if value.isupper() else value


def city_rows(city, temp):
    if city == 'halifax':
        fields = ['LOCATION', 'SP_COMM', 'SP_SCIEN', 'INSTYR', 'INSTYRCONF']
        for r in arcgis_rows(HRM, "ASSETCODE='TRE' AND ASSETSTAT='INS' AND OWNER='HRM'", fields,
                             'OBJECTID', temp, 'hfx-trees.jsonl'):
            yield ('Halifax Regional Municipality', CIVIC.sub('', words(r['LOCATION'])), r['SP_COMM'],
                   r['SP_SCIEN'], '', r['INSTYR'])
        return
    url, sep = (VAN, ';') if city == 'vancouver' else (MTL, ',')
    path = download(url, temp / (city + '-trees.csv'))
    with path.open(encoding='utf-8-sig', newline='') as stream:
        for r in csv.DictReader(stream, delimiter=sep):
            if city == 'vancouver':
                latin = ' '.join(x for x in [r['genus_name'].capitalize(), r['species_name'].lower()] if x)
                yield (r['local_area'], CIVIC.sub('', words(r['address'])), r['common_name'], latin, '', '')
            else:
                yield (r['ARROND_NOM'], r['Rue'] or r['NOM_PARC'], r['Essence_ang'] or r['Essence_fr'],
                       r['Essence_latin'], r['Essence_fr'], r['Date_Plantation'])


def aggregate(records, current_year):
    lookups = [{}, {}, {}]
    groups = defaultdict(lambda: [0, 0, None, None])
    for area, street, common, latin, french, raw_year in records:
        species = (words(common) or words(latin) or 'Unspecified tree', words(latin), words(french))
        values = [words(area) or 'Area unreported', words(street) or 'Street unreported', species]
        key = tuple(table.setdefault(value, len(table)) for table, value in zip(lookups, values))
        group = groups[key]
        group[0] += 1
        year = str(raw_year or '')[:4]
        if len(year) == 4 and year.isdigit() and 1600 <= int(year) <= current_year:
            year = int(year)
            group[1] += 1
            group[2] = min(group[2] or year, year)
            group[3] = max(group[3] or year, year)
    return dict(zip(('areas', 'streets', 'species'), [list(table) for table in lookups]),
                rows=[[*key,*totals] for key,totals in sorted(groups.items())])


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')


def refresh():
    config = json.loads((ROOT / 'config/explorer.json').read_text())
    dest = ROOT / 'web/data'
    checked = date.today()
    index = {'checked_at':checked.isoformat(), 'count':0, 'cities':{}}
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        temp = Path(tmp)
        for city, info in config['cities'].items():
            report = aggregate(city_rows(city, temp), checked.year)
            count = sum(r[3] for r in report['rows'])
            if count < 1000 or len(report['species']) < 10:
                raise ValueError(f'{city}: incomplete inventory')
            save(temp / (city + '.json'), report)
            index['cities'][city] = {**info, 'count':count}
            index['count'] += count
            print(city, count, flush=True)
        save(temp / 'index.json', index)
        for name in [*config['cities'], 'index']:
            (temp / (name + '.json')).replace(dest / (name + '.json'))


if __name__ == '__main__':
    refresh()
