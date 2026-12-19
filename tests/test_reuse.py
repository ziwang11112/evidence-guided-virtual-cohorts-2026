"""Check policy weights, selection direction and accounting in the 2024 replay."""

import unittest

import numpy as np

from studies.reuse import replay


class Reuse(unittest.TestCase):
    def test_policy_equal_weight_and_swap(self):
        errors = {"A": (1, 4, 3, 5), "B": (3, 2, 2, 2)}
        np.testing.assert_equal(replay.assign(errors, "A", "B"), [1, 2, 1.5, 2, 2])
        np.testing.assert_equal(replay.assign(errors, "B", "A"), [3, 4, 3.5, 3, 5])

    def test_four_or_more_wins_and_mean_gain(self):
        studies = replay.read("studies")
        cases = [
            ("BRFSS", 11, "swapped", (6, 0, 0), True),
            ("NSCH", 7, "swapped", (4, 1, 1), True),
            ("NHIS", 7, "direct", (2, 0, 4), False),
        ]
        for name, switches, baseline, record, expected in cases:
            with self.subTest(survey=name):
                summary = replay.evaluate(name, studies[name])
                self.assertEqual(summary["switches"], switches)
                result = replay.outcomes(summary, "matched", baseline)
                self.assertEqual(result, record)
                gain = summary["mean"][baseline][2] - summary["mean"]["matched"][2]
                self.assertEqual(gain > 0 and result[0] >= 4, expected)
                if name == "NHIS":
                    self.assertEqual(replay.outcomes(summary, "reuse_first", "direct"), (3, 0, 3))
                    for policy, score in [("direct", .376), ("reuse_first", .355),
                                          ("rule", .330), ("matched", .385)]:
                        self.assertEqual(round(summary["mean"][policy][2], 3), score)

    def test_inconsistent_choice_rejected(self):
        study = replay.read("studies")["NHIS"]
        study["picks"]["11_count"]["program"] = "1P"
        with self.assertRaisesRegex(ValueError, "Invalid label"):
            replay.evaluate("NHIS", study, exact=True)

    def test_half_weight_for_decisions_in_one_task(self):
        jobs = replay.read("jobs")
        stats = replay.times(jobs)
        for i, panel in enumerate(stats["panels"], start=1):
            for pos, unit in enumerate(("seconds", "usd", "calls")):
                selects = [job[unit] for key, job in jobs.items()
                           if key.startswith(str(i)) and "_" in key]
                self.assertEqual(len(selects), 6)
                pool = sum(jobs[f"{i}{model}"][unit] for model in "XYZ")
                self.assertAlmostEqual(panel["selection"][pos], sum(selects) / 6)
                self.assertAlmostEqual(panel["matched"][pos], pool + sum(selects) / 3)
        means = stats["mean"]
        for pos, savings in enumerate((48.2, 48.4)):
            reduction = 1 - means["reuse_first"][pos] / means["direct"][pos]
            self.assertEqual(round(reduction * 100, 1), savings)
        self.assertEqual(round(stats["total_usd"], 2), 1.57)

    def test_incomplete_ledger_rejected(self):
        jobs = replay.read("jobs")
        del jobs["23_pairs"]
        with self.assertRaisesRegex(ValueError, "decision jobs"):
            replay.times(jobs)


if __name__ == "__main__":
    unittest.main()
