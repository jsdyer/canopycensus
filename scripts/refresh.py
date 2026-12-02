"""Aggregate the cities' public inventory rows without publishing civic numbers."""
import csv
import gzip
from collections import defaultdict
from datetime import date, datetime, timezone
import json
from pathlib import Path
import re
import tempfile

from network import arcgis_rows, download
from edmonton import edmonton_rows

ROOT = Path(__file__).resolve().parents[1]
VAN = 'https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets/public-trees/exports/csv?select=asset_id%2Caddress%2Ccommon_name%2Cgenus_name%2Cspecies_name%2Clocal_area&delimiter=%3B'
MTL = 'https://donnees.montreal.ca/dataset/b89fd27d-4b49-461b-8e54-fa2b34a628c4/resource/64e28fe6-ef37-437a-972d-d1d3f1f7d891/download/arbres-publics.csv'
HRM = 'https://services2.arcgis.com/11XBiaBYA9Ep0yNJ/arcgis/rest/services/Public_Trees/FeatureServer/0'
CIVIC = re.compile(r'^\d+(?:[-–]\d+)?[a-z]?\s+', re.I)


def words(value):
    value = ' '.join(str(value or '').split())
    return value.title() if value.isupper() else value


def city_rows(city, temp):
    if city == 'edmonton':
        yield from edmonton_rows(temp)
        return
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


def aggregate(records, checked):
    lookups = [{}, {}, {}]
    groups = defaultdict(lambda: [0, 0, None, None])
    fruits = {}
    for area, street, common, latin, french, raw_year, *fruit in records:
        species = (words(common) or words(latin) or 'Unspecified tree', words(latin), words(french))
        values = [words(area) or 'Area unreported', words(street) or 'Street unreported', species]
        key = tuple(table.setdefault(value, len(table)) for table, value in zip(lookups, values))
        if fruit:
            key += (fruits.setdefault(fruit[0], len(fruits)),)
        group = groups[key]
        group[0] += 1
        if fruit and raw_year:
            try:
                planted = date.fromisoformat(raw_year[:10])
                raw_year = planted.year if planted <= checked else ''
            except ValueError:
                raw_year = ''
        year = str(raw_year or '')[:4]
        if len(year) == 4 and year.isdigit() and 1600 <= int(year) <= checked.year:
            year = int(year)
            group[1] += 1
            group[2] = min(group[2] or year, year)
            group[3] = max(group[3] or year, year)
    data = dict(zip(('areas', 'streets', 'species'), [list(table) for table in lookups]),
                rows=[[*key[:3], *totals, *key[3:]] for key, totals in sorted(groups.items())])
    if fruits:
        data['fruits'] = list(fruits)
    return data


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
            report = aggregate(city_rows(city, temp), checked)
            count = sum(r[3] for r in report['rows'])
            if count < 1000 or len(report['species']) < 10:
                raise ValueError(f'{city}: incomplete inventory')
            save(temp / (city + '.json'), report)
            if city == 'edmonton':
                path = temp / (city + '.json')
                path.with_suffix('.json.gz').write_bytes(gzip.compress(path.read_bytes(), mtime=0))
                edition = json.loads((temp / 'edmonton-edition-end.json').read_text())['rowsUpdatedAt']
                info = {**info, 'source_updated_at': datetime.fromtimestamp(edition, timezone.utc).isoformat().replace('+00:00','Z')}
            index['cities'][city] = {**info, 'count':count, 'checked_at':checked.isoformat()}
            index['count'] += count
            print(city, count, flush=True)
        save(temp / 'index.json', index)
        for name in [*config['cities'], 'index']:
            suffix = '.json.gz' if name == 'edmonton' else '.json'
            (temp / (name + suffix)).replace(dest / (name + suffix))


if __name__ == '__main__':
    refresh()
