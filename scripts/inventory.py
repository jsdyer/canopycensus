"""Reject incomplete public tree inventories before replacing grouped results."""
import csv
import hashlib
import json

from network import download

VAN_META = 'https://opendata.vancouver.ca/api/explore/v2.1/catalog/datasets/public-trees'
VAN = VAN_META + '/exports/csv?select=asset_id%2Caddress%2Ccommon_name%2Cgenus_name%2Cspecies_name%2Clocal_area&delimiter=%3B'
MTL_DATASET = 'b89fd27d-4b49-461b-8e54-fa2b34a628c4'
MTL_RESOURCE = '64e28fe6-ef37-437a-972d-d1d3f1f7d891'
MTL = f'https://donnees.montreal.ca/dataset/{MTL_DATASET}/resource/{MTL_RESOURCE}/download/arbres-publics.csv'
MTL_META = f'https://donnees.montreal.ca/api/3/action/package_show?id={MTL_DATASET}'
MTL_COUNT = f'https://donnees.montreal.ca/api/3/action/datastore_search?resource_id={MTL_RESOURCE}&limit=0'
VAN_FIELDS = 'asset_id address common_name genus_name species_name local_area'.split()
MTL_FIELDS = 'INV_TYPE EMP_NO ARROND_NOM Rue NOM_PARC Essence_ang Essence_fr Essence_latin Date_Plantation'.split()


def checked_csv(path, required, delimiter=','):
    """Allow reordered headers and quoted multiline fields. Never pad or discard columns."""
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream, delimiter=delimiter, strict=True)
        fields = next(reader, [])
        if not set(required).issubset(fields) or len(set(fields)) != len(fields) or '' in fields:
            raise ValueError(f'{path.name}: missing or duplicate tree fields')
        for record in reader:
            if len(record) != len(fields):
                raise ValueError(f'{path.name} line {reader.line_num}: expected {len(fields)} fields, found {len(record)}')
            yield dict(zip(fields, record))


def check_montreal(path, temp):
    package = json.loads(download(MTL_META, temp/'montreal-meta.json').read_text())
    page = json.loads(download(MTL_COUNT, temp/'montreal-count.json').read_text())
    resource, = [r for r in package['result']['resources'] if r['id'] == MTL_RESOURCE]
    result = page['result']
    if (not package['success'] or not page['success'] or resource['url'] != MTL
            or result['resource_id'] != MTL_RESOURCE or result.get('total_was_estimated') is not False
            or not resource['datastore_contains_all_records_of_source_file']):
        raise ValueError('Montréal tree inventory needs an exact count for the selected CSV')
    # CKAN supplies an MD5 checksum for this export. Compare bytes before interpreting fields.
    with path.open('rb') as stream:
        digest = hashlib.md5(usedforsecurity=False)
        for chunk in iter(lambda: stream.read(1024*1024), b''):
            digest.update(chunk)
    if path.stat().st_size != resource['size'] or digest.hexdigest() != resource['hash']:
        raise ValueError('Montréal tree CSV differs from the published file size or checksum')
    return result['total']


def inventory_rows(city, temp):
    if city == 'vancouver':
        meta = json.loads(download(VAN_META, temp/'vancouver-meta.json').read_text())
        if meta['dataset_id'] != 'public-trees':
            raise ValueError('Unexpected Vancouver tree dataset')
        expected = meta['metas']['default']['records_count']
        rows = checked_csv(download(VAN, temp/'vancouver-trees.csv'), VAN_FIELDS, ';')
    elif city == 'montreal':
        path = download(MTL, temp/'montreal-trees.csv')
        expected = check_montreal(path, temp)
        rows = checked_csv(path, MTL_FIELDS)
    else:
        raise ValueError(f'Unknown tree inventory: {city}')
    seen = set()
    for row in rows:
        # Montréal reuses the same location number across its two inventories.
        code = row['asset_id' if city == 'vancouver' else 'EMP_NO'].strip()
        kind = row['INV_TYPE'].strip() if city == 'montreal' else city
        key = kind, code
        if not kind or not code.isdigit() or key in seen:
            raise ValueError(f'{city}: invalid or repeated inventory key at row {len(seen)+1}')
        seen.add(key)
        yield row
    if len(seen) != expected:
        raise ValueError(f'{city}: {len(seen)} tree records, publisher reports {expected}')
