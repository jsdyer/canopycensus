import json
from pathlib import Path
import sys
import tempfile
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from genera import build_comparison


class SpeciesCounts(unittest.TestCase):
    def test_counts_match_source_and_keep_varieties_separate(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage=Path(tmp)
            (stage/'data').mkdir()
            index={'cities':{'test':{'name':'Test','count':10}},'checked_at':'2026-01-01'}
            blob={'species':[['Maple','Acer rubrum'],['Maple','Acer rubrum var. rubrum']],
                  'rows':[[0,0,0,2],[0,1,0,3],[0,2,1,5]]}
            (stage/'data/test.json').write_text(json.dumps(blob))
            build_comparison(stage,index)
            result=json.loads((stage/'data/tree-species.json').read_text())
            self.assertEqual(result['cities']['test']['counts'],{'Acer rubrum':5})
            index['cities']['test']['count']=9
            with self.assertRaises(ValueError):
                build_comparison(stage,index)
