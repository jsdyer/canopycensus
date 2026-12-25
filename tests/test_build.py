import gzip
import json
from pathlib import Path
import sys
import unittest
from xml.etree import ElementTree
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from build import ROOT, build, metadata
from montreal import PATH, maple_groups, number

class BuildTests(unittest.TestCase):
    def test_december_maples_keep_the_two_dated_totals_and_unchanged_count(self):
        from streets import maple_change
        saved=json.loads((ROOT/'web/data/maple-december-2026.json').read_text())
        html=maple_change(saved)
        self.assertIn('154 of 414 records',html)
        self.assertIn('154 of 415 records',html)
        self.assertIn('Endeavor Elm',html)
        saved['groups'].reverse()
        self.assertEqual(maple_change(saved),html)
        saved['groups'][0][4]+=1
        with self.assertRaises(ValueError):
            maple_change(saved)

    def test_saved_results_have_canonical_sources_and_real_rows(self):
        build()
        examples=json.loads((ROOT/'config/explorer.json').read_text())['examples']
        paths=['','results/']+['results/'+p['slug']+'/' for p in examples]+[PATH,'langley/']
        tool=metadata()
        sitemap=ElementTree.parse(ROOT/'dist/sitemap.xml')
        urls=[n.text for n in sitemap.findall('.//{*}loc')]
        self.assertEqual(urls,['https://coolcode.ca'+tool['url']+p for p in paths])
        for p,url in zip(paths,urls):
            html=(ROOT/'dist'/p/'index.html').read_text()
            self.assertIn('rel="canonical" href="'+url+'"',html)
            self.assertIn('data-coolcode-commitments',html)
            self.assertIn('Sources et couverture' if p == PATH else 'Sources and coverage',html)
            self.assertNotIn('{{',html)
            if p == PATH:
                self.assertIn('lang="fr-CA"',html)
                self.assertIn('Résultats par lieu',html)
                self.assertIn('Comparer les arrondissements',html)
                self.assertIn('<tbody id="records"><tr>',html)
                self.assertIn('hreflang="en-CA"',html)
            elif p not in ('','results/','langley/'):
                self.assertIn('<tbody id="records"><tr>',html)
                self.assertIn('Explore all matching records',html)

    def test_coverage_matches_all_publishable_cities(self):
        index=json.loads((ROOT/'web/data/index.json').read_text())
        self.assertEqual(index['count'],sum(info['count'] for info in index['cities'].values()))
        for city,info in index['cities'].items():
            path=ROOT/'web/data'/(city+'.json')
            data=json.loads(path.read_bytes() if path.exists() else gzip.decompress(path.with_suffix('.json.gz').read_bytes()))
            self.assertEqual(info['count'], sum(row[3] for row in data['rows']))
            self.assertTrue(data['rows'])
            self.assertGreater(info['count'],0)

    def test_exact_genus_and_french_summary_reconcile(self):
        data=json.loads((ROOT/'web/data/montreal.json').read_text())
        rows, inventory, maple, dated=maple_groups(data)
        expected=sum(r[3] for r in data['rows'] if data['species'][r[2]][1].split(' ',1)[0].casefold()=='acer')
        self.assertEqual(sum(maple.values()),expected)
        self.assertEqual(sum(r[0] for r in rows),expected)
        self.assertEqual(sum(inventory.values()),sum(r[3] for r in data['rows']))
        build()
        french=(ROOT/'dist'/PATH/'index.html').read_text()
        english=(ROOT/'dist/results/montreal-maple-trees/index.html').read_text()
        self.assertIn(number(expected)+' érables recensés',french)
        self.assertIn(f'{expected:,} matching inventory records',english)
        self.assertIn('genus=Acer',english)
        self.assertIn('hreflang="fr-CA"',english)
        sample={'areas':['X'],'streets':['Acer'],'species':[['Plane','Platanus x acerifolia','Platane'],['Maple','Acer saccharum','Érable à sucre']],
                'rows':[[0,0,0,15,0,None,None],[0,0,1,2,1,2003,2003]]}
        rows,_,maples,dated=maple_groups(sample)
        self.assertEqual(sum(maples.values()),2)
        self.assertEqual(rows[0][2],'Érable à sucre')
        self.assertEqual(dated,1)
