"""Small independent checks of dependency removal, endpoint meanings and failure handling."""

import csv
import itertools
import json
from pathlib import Path
import unittest

import numpy as np
import pandas as pd
from studies.nhanes.scoring import screen
from studies.nhis import endpoints
from studies.nhis.score import encode, read_rows

ROOT = Path(__file__).resolve().parents[1]


class Controls(unittest.TestCase):
    def test_pair_controls_by_enumeration(self):
        # Explicit Cartesian products of the blocks for three artificial people.
        f = np.array([[1, 0, 1, 1], [0, 1, 1, 0], [0, 0, 0, 1]])
        estimates = screen(f)
        for name, partition in [
            ("n3", [(0, 1, 2, 3)]),
            ("p3", [(0,), (1,), (2,), (3,)]),
            ("bridge", [(0, 3), (1,), (2,)]),
            ("blocks", [(0, 3), (1, 2)]),
        ]:
            counts = [
                sum(f[i, list(block)].sum() for i, block in zip(indices, partition))
                for indices in itertools.product(range(len(f)), repeat=len(partition))
            ]
            self.assertAlmostEqual(estimates[name], 100 * np.mean(np.array(counts) >= 3))

    def test_cost_control_keeps_cost_items_together(self):
        # Three of four people have neither item. The fourth reports both.
        frame = []
        for sex, age in itertools.product((1, 2), (21, 56, 65)):
            for i in range(4):
                row = dict.fromkeys(endpoints.names, 0)
                row.update(AGEP_A=age, SEX_A=sex, PHSTAT_A=1, BMICAT_A=1)
                for flag in endpoints.D[:2]:
                    row[flag] = int(i < 2)
                for flag in endpoints.COST:
                    row[flag] = int(i == 0)
                frame.append(row)
        panel = pd.DataFrame(frame)
        rates = endpoints.metrics(panel)
        for group in endpoints.cells:
            self.assertEqual(rates[group + "_A"], 50)
            self.assertEqual(rates[group + "_iA"], 25)
            self.assertEqual(rates[group + "_B"], 50)
            self.assertEqual(rates[group + "_iB"], 25)
        panel[endpoints.D] = 0
        with self.assertRaisesRegex(ValueError, "empty chronic group"):
            endpoints.metrics(panel)

    def test_repeated_draw_not_counted_twice(self):
        rows = read_rows("draws.csv")
        with self.assertRaises(ValueError):
            encode(rows + [rows[0]], [])

    def test_worked_example_matches_archived_code(self):
        example = (ROOT / "examples/vs12.py").read_text(encoding="utf-8")
        listing = (ROOT / "studies/nhanes/programs/VS12.txt").read_text(encoding="utf-8")
        self.assertEqual(example.strip(), listing.strip())

    def test_design_figure_candidates(self):
        chart = json.loads((ROOT / "figures/inputs/agent_design.json").read_bytes())
        data = ROOT / "studies/adaptation/data"
        with (data / "selection.csv").open(encoding="utf-8-sig") as stream:
            runs = [r for r in csv.DictReader(stream) if int(r["draft"]) == chart["draft"]]
        with (data / "reference.csv").open(encoding="utf-8-sig") as stream:
            ref = {v["endpoint"]: float(v["value"]) for v in csv.DictReader(stream)}
        self.assertEqual(len(ref), 30)
        for code, values in chart["mae"].items():
            draws = [r for r in runs if r["program"] == code]
            self.assertEqual(len(draws), 3)
            for key, n in (("A", 6), ("B", 24)):
                errors = [
                    abs(np.mean([float(r[col]) for r in draws]) - ref[col])
                    for col in ref
                    if col.startswith("b_") == (key == "B")
                ]
                self.assertEqual(len(errors), n)
                self.assertAlmostEqual(np.mean(errors), values[key])
        with (data / "choices.csv").open(encoding="utf-8-sig") as stream:
            picks = [r["selected_program"] for r in csv.DictReader(stream) if int(r["draft"]) == chart["draft"]]
        self.assertEqual(picks, [chart["selected"]] * chart["selections"])


if __name__ == "__main__":
    unittest.main()
