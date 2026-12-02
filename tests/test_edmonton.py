from datetime import date
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from refresh import aggregate


class EdmontonCaptureTests(unittest.TestCase):
    def test_future_and_invalid_dates_stay_undated(self):
        def record(value, flag):
            return ('West', 'Park', 'Apple', 'Malus', '', value, (flag, ''))
        report = aggregate([record('2026-02-01','yes'), record('2026-02-02','yes'),
                            record('2026-02-30','no'), record('', 'unknown')], date(2026,2,1))
        self.assertEqual(sum(r[3] for r in report['rows']),4)
        self.assertEqual(sum(r[4] for r in report['rows']),1)
        self.assertEqual({f for f,_ in report['fruits']},{'yes','no','unknown'})
