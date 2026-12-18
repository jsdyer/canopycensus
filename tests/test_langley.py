from pathlib import Path
import json
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from langley import ROOT, aggregate, distance
from walk import walk_card


class LangleyWalk(unittest.TestCase):
    def test_distance_includes_ends_and_repeated_vertices(self):
        self.assertEqual(distance((1, 2), (0, 0), (2, 0)), 2)
        self.assertEqual(distance((5, 4), (0, 0), (2, 0)), 5)
        self.assertEqual(distance((5, 4), (2, 0), (2, 0)), 5)

    def test_walk_snapshot_and_an_added_clue(self):
        data = json.loads((ROOT / 'config/langley-counts.json').read_text())
        clues = json.loads((ROOT / 'config/langley-clues.json').read_text())
        self.assertEqual((data["total"], data["heritage"]), (30416, 48))
        self.assertEqual([sum(g["counts"][i] for g in data["groups"]) for i in range(3)], [12,42,47])
        self.assertNotIn("coordinates", json.dumps(data))
        extra = dict(name="Maple & friends", prefix="Acer ", clue="Look up", source="https://example.org/")
        self.assertIn("Maple &amp; friends", walk_card(data, clues + [extra]))
        with self.assertRaises(ValueError):
            walk_card(data, clues + [dict(extra, prefix="No match")])

    def test_checks_both_id_and_count(self):
        trail = dict(properties=dict(OBJECTID=362, TrailName="Fort to Fort Trail"),
                     geometry=dict(type="LineString", coordinates=[[-122.581334, 49.173423],
                         [-122.58030, 49.17271], [-122.578167, 49.171789]]))
        tree = dict(properties=dict(OBJECTID=1, TreeName="Acer sp."),
                    geometry=dict(type="Point", coordinates=[-122.581334,49.173423]))
        data = dict(count=dict(count=1), total=dict(count=50), heritage=dict(count=0),
                    trail=dict(features=[trail]), trees=dict(features=[tree]))
        self.assertEqual(aggregate(data, "2026-12-18")["groups"][0]["counts"], [1, 1, 1])
        data["count"]["count"] = 2
        with self.assertRaisesRegex(ValueError, "Incomplete"):
            aggregate(data, "2026-12-18")
        data["trees"]["features"].append(tree)
        with self.assertRaisesRegex(ValueError, "Repeated ID"):
            aggregate(data, "2026-12-18")
