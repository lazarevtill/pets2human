"""Checks for experiments/cat_call_approach.py on synthetic tables only."""

import random
import tempfile
import unittest
from pathlib import Path

from experiments import cat_call_approach as m

HEADER = "Subject;Name;Household;Stim_valence;Stim_category;Stim_order;Test_day;Appr_lat;Time_oos"


def table(rows):
    path = Path(tempfile.mkdtemp()) / "t.csv"
    path.write_text("\ufeff" + "\n".join([HEADER] + rows) + "\n", encoding="utf-8")
    return path


class CatCallApproach(unittest.TestCase):
    def test_reads_semicolons_decimal_commas_and_never_names(self):
        rows = m.read(table(["1;Secret;1;neg;hiss;1;1;120;0", "1;Secret;1;pos;Trill;2;1;35,5;12,5",
                             "2;Other;1;neg;yowl;1;2;;0", "2;Other;1;pos;purr;5;2;10;0"]))
        self.assertTrue(all("Name" not in r and "Secret" not in r.values() for r in rows))
        trials, excluded = m.admit(rows)
        self.assertEqual(excluded, 2)  # missing latency, order 5
        self.assertEqual([t["y"] for t in trials], [0.0, 1.0])
        self.assertEqual(trials[1]["call"], "trill")
        self.assertEqual(trials[1]["oos"], 12.5)

    def test_residuals_remove_order_and_day_cell_means(self):
        trials = [{"order": 1, "day": "1", "y": 1.0}, {"order": 1, "day": "1", "y": 0.0},
                  {"order": 2, "day": "1", "y": 1.0}]
        self.assertEqual(m.residuals(trials), [0.5, -0.5, 0.0])

    def trials(self, approach):
        out = []
        for cat in range(12):
            for order, call in enumerate(m.CALLS, start=1):
                out.append({"cat": cat, "home": cat // 2, "call": call, "order": order, "day": "1",
                            "y": approach(cat, call), "valence": "pos" if call in m.POSITIVE else "neg"})
        return out

    def test_within_cat_test_finds_a_planted_call_effect_and_not_a_cat_effect(self):
        rng = random.Random(1)
        planted = self.trials(lambda cat, call: 0.0 if call == "hiss" else 1.0)
        # order and call are tied here, so use the unadjusted residual for the planted effect
        mean = sum(t["y"] for t in planted) / len(planted)
        _, p = m.within_cat_test(planted, [t["y"] - mean for t in planted], 999, rng)
        self.assertLess(p, 0.01)
        by_cat = self.trials(lambda cat, call: float(cat % 2))
        _, p = m.within_cat_test(by_cat, m.residuals(by_cat), 999, rng)
        self.assertEqual(p, 1.0)

    def test_valence_by_home_and_exact_sign_flip(self):
        trials = self.trials(lambda cat, call: 1.0 if call in m.POSITIVE else 0.0)
        mean = sum(t["y"] for t in trials) / len(trials)
        homes = m.valence_by_home(trials, [t["y"] - mean for t in trials])
        self.assertEqual(homes, [1.0] * 6)
        self.assertAlmostEqual(m.signflip_p(homes), 2 / 64)
        self.assertEqual(m.signflip_p([1.0, -1.0]), 1.0)

    def test_holm_and_table_agreement(self):
        self.assertEqual(m.holm([0.01, 0.04]), [0.02, 0.04])
        self.assertEqual(m.holm([0.04, 0.03]), [0.06, 0.06])
        rows = m.read(table(["1;A;1;neg;hiss;1;1;120;0", "1;A;1;pos;trill;2;1;30;0"]))
        raw = m.read(table(["1;A;1;neg;hiss;1;1;120;0", "1;A;1;pos;trill;2;1;31;0"]))
        self.assertEqual(m.compare(rows, raw), {"unmatched": 0, "differ": 1})

    def test_null_simulation_runs(self):
        out = m.simulate_one("no effect, about half approach", n_sets=3, n_perm=50)
        self.assertEqual(out["data_sets"], 3)


if __name__ == "__main__":
    unittest.main()
