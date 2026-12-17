import csv
import hashlib
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
import edmonton
import inventory
import refresh


class TreeImportTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cache = Path(folder.name)
        self.stage = self.cache/'stage'
        self.stage.mkdir()
        env = patch.dict(os.environ, {'COOLCODE_SOURCE_CACHE': str(self.cache)})
        env.start()
        self.addCleanup(env.stop)

    def save(self, name, value):
        (self.cache/name).write_text(json.dumps(value))

    def test_csv_requires_intact_rows_and_unique_headers(self):
        path = self.cache/'inventory.csv'
        for raw in ('id,id\n1,2\n', 'id,label\n1\n', 'id,label\n1,red,maple\n',
                    'id,label\n1,"unclosed', 'label\noak\n'):
            with self.subTest(raw=raw), self.assertRaises((ValueError, csv.Error)):
                path.write_text(raw)
                list(inventory.checked_csv(path, ['id']))
        path.write_text('label,id\n"red,\nmaple",1\n')
        self.assertEqual(list(inventory.checked_csv(path, ['id'])), [{'id':'1','label':'red,\nmaple'}])

    def test_vancouver_last_complete_row_loss_and_duplicate_substitution(self):
        self.save('vancouver-meta.json', {'dataset_id':'public-trees', 'metas':{'default':{'records_count':2}}})
        for ids, error in (([3], 'publisher reports'), ([3,3], 'repeated'), ([3,''], 'invalid')):
            with self.subTest(ids=ids), self.assertRaisesRegex(ValueError, error):
                (self.cache/'vancouver-trees.csv').write_text(';'.join(inventory.VAN_FIELDS)+'\n'+
                    ''.join(f'{key};Main;Maple;Acer;rubrum;West\n' for key in ids))
                list(refresh.city_rows('vancouver', self.stage))

    def test_montreal_numbers_repeat_between_inventories_and_file_must_match(self):
        path = self.cache/'montreal-trees.csv'
        head = ','.join(inventory.MTL_FIELDS)+'\n'
        row = ',6,West,Street,,Maple,Érable,Acer,\n'
        path.write_text(head+'R'+row+'H'+row)
        def edition():
            resource = {'id':inventory.MTL_RESOURCE, 'url':inventory.MTL, 'size':path.stat().st_size,
                        'hash':hashlib.md5(path.read_bytes(), usedforsecurity=False).hexdigest(),
                        'datastore_contains_all_records_of_source_file':True}
            self.save('montreal-meta.json', {'success':True, 'result':{'resources':[resource]}})
        self.save('montreal-count.json', {'success':True, 'result':{'resource_id':inventory.MTL_RESOURCE,
                  'total_was_estimated':False,'total':2}})
        edition()
        self.assertEqual(len(list(refresh.city_rows('montreal', self.stage))), 2)
        path.write_text(head+'R'+row+'R'+row)
        with self.assertRaisesRegex(ValueError, 'checksum'):
            list(refresh.city_rows('montreal', self.stage))
        edition()
        with self.assertRaisesRegex(ValueError, 'repeated'):
            list(refresh.city_rows('montreal', self.stage))

    @patch.object(edmonton, 'PAGE_SIZE', 1)
    def test_edmonton_same_length_page_replay(self):
        for tag in ('start','end'):
            self.save(f'edmonton-edition-{tag}.json', {'rowsUpdatedAt':100})
            self.save(f'edmonton-count-{tag}.json', [{'total':2}])
        head = ','.join(['check_id', *edmonton.FIELDS])+'\n'
        for offset in (0,1):
            (self.cache/f'edmonton-verified-{offset}.csv').write_text(head+'row1,West,Park,Apple,Malus,,true,apple\n')
        with self.assertRaisesRegex(ValueError, 'repeated Edmonton'):
            list(edmonton.edmonton_rows(self.stage))
        (self.cache/'edmonton-verified-1.csv').write_text(head+'row2,West,Park,Apple,Malus,,true,apple\n')
        records = list(edmonton.edmonton_rows(self.stage))
        self.assertEqual(len(records), 2)
        self.assertEqual(records[0], records[1])

    def test_bad_download_leaves_previous_public_capture_unchanged(self):
        (self.cache/'config').mkdir()
        (self.cache/'web/data').mkdir(parents=True)
        self.save('config/explorer.json', {'cities':{'vancouver':{}, 'montreal':{}}})
        prior = {'index.json':'last index', 'vancouver.json':'last city'}
        for name, body in prior.items():
            (self.cache/'web/data'/name).write_text(body)
        def source(city, temp):
            if city == 'vancouver':
                for i in range(1000):
                    yield ('Area','Street',str(i % 20),'Acer','','')
                return
            raise ValueError('incomplete second city')
        with patch.object(refresh, 'ROOT', self.cache), patch.object(refresh, 'city_rows', source):
            with self.assertRaisesRegex(ValueError, 'incomplete second city'):
                refresh.refresh()
        self.assertEqual({p.name:p.read_text() for p in (self.cache/'web/data').iterdir()}, prior)
