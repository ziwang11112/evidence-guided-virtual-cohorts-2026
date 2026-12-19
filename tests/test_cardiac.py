"""Validate the two distinct comparisons in the NHIS worked example."""
import csv
from itertools import combinations
import json
from pathlib import Path
import sys
import unittest

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "studies" / "reuse"
sys.path.insert(0, str(BASE))
import cardiac
from placement import X


class TestCardiac(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.s = json.loads((BASE / "studies.json").read_bytes())["NHIS"]
        cls.pred, cls.ref, cls.gain = cardiac.calculate()

    def test_source_and_output(self):
        s = self.s
        request = json.loads((BASE / "requests.json").read_bytes())["authorship"]["X"]
        evidence = json.loads(request.strip().splitlines()[-1])
        self.assertEqual(s["fields"], evidence["fields"])
        self.assertEqual(s["ages"], evidence["age"])
        self.assertEqual(evidence["target_2024_single_pct"], s["singles"])
        self.assertEqual(evidence["previous_2023_single_then_any_pct"], s["inputs"])
        self.assertEqual(s["seeds"], [161401,161403,161407])
        q = cardiac.reconstruct()
        np.testing.assert_allclose(q, s["programs"]["1X"]["law"], atol=1e-11, rtol=0)
        self.assertAlmostEqual(100*q[0,2,X.sum(1)>=2].sum(), 51.93, delta=.005)
        self.assertAlmostEqual(s["ref"][2][15], 52.02, delta=.005)

    def test_population_and_pair(self):
        self.assertEqual(self.pred.shape, (720,))
        i, j = (self.s["fields"].index(k) for k in ("coronary heart disease", "heart attack"))
        pair = list(combinations(range(6), 2)).index((i,j))
        self.assertAlmostEqual(self.ref, self.s["ref"][2][pair])
        np.testing.assert_allclose([self.pred[0], self.pred.mean(), self.ref,
                                    self.pred.min(), self.pred.max()],
                                   [5.10, 2.85, 6.06, 2.18, 5.17], rtol=0, atol=.005)

    def test_gain_from_archived_pair_scores(self):
        with (BASE / "pair_detail.csv").open(encoding="utf-8",newline="") as f:
            rows = [r for r in csv.DictReader(f) if r["program"][-1] in "PCXYZ"]
        self.assertEqual(len(rows),450)
        expected = []
        for name in sorted(set(r["program"] for r in rows)):
            diffs = {r["pair"]:float(r["gaussian"])-float(r["original"])
                     for r in rows if r["program"]==name}
            self.assertEqual(len(diffs),15)
            full = sum(diffs.values())/15
            del diffs["coronary heart disease + heart attack"]
            expected.append((full,sum(diffs.values())/14))
        np.testing.assert_allclose(self.gain, np.array(expected).T, rtol=0, atol=1e-9)
        self.assertEqual((self.gain>1e-10).sum(axis=1).tolist(),[25,11])
        np.testing.assert_allclose(self.gain.mean(1),[.055,-.028],rtol=0,atol=.0005)
