"""Checks for experiments/cat_call_approach.py on synthetic tables only."""

import random
import tempfile
import unittest
from pathlib import Path

from experiments import cat_call_approach as m

try:
    import numpy as np
    import sklearn  # noqa: F401
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy", "sklearn"}:
        raise
    np = None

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


@unittest.skipIf(np is None, "needs experiments/c01_requirements.txt")
class HeldOutHomes(unittest.TestCase):
    def arrays(self, seed=3, **kwargs):
        trials = m.synthetic(random.Random(seed), **kwargs)
        y, homes, calls, orders = (np.array([t[k] for t in trials]) for k in ("y", "home", "call", "order"))
        # last column: a day that only home 0 has, so it is empty when home 0 is left out
        X = np.hstack([m.one_hot(orders, (1, 2, 3, 4)), (homes == 0)[:, None], m.one_hot(calls, m.CALLS)])
        return trials, X.astype(float), y, homes

    def test_newton_matches_scikit_learn_to_1e_6_in_every_fold(self):
        for seed, base in ((1, 0.0), (2, -1.4), (3, -1.4), (4, 1.0)):
            _, X, y, homes = self.arrays(seed, base=base)
            exact = m.held_out(X, y, homes, lambda *a: m.sklearn_proba(*a, tol=1e-10, max_iter=10_000))
            batched = m.held_out(np.stack([X, X[:, ::-1]]), y, homes, m.newton_proba)
            self.assertLess(np.abs(batched - exact).max(), 1e-6)
            default = m.held_out(X, y, homes, m.sklearn_proba)  # stops at tol 1e-4
            self.assertLess(np.abs(default - exact).max(), 1e-3)

    def test_a_left_out_home_never_reaches_its_own_model(self):
        _, X, y, homes = self.arrays()
        flipped = np.where(homes == 5, 1 - y, y)
        for proba, design in ((m.sklearn_proba, X), (m.newton_proba, X[None])):
            before, after = (m.held_out(design, v, homes, proba) for v in (y, flipped))
            self.assertTrue(np.array_equal(before[..., homes == 5], after[..., homes == 5]))
            self.assertFalse(np.allclose(before[..., homes != 5], after[..., homes != 5]))

    def test_shuffles_stay_within_cats(self):
        trials, *_ = self.arrays()
        cats, calls = (np.array([t[k] for t in trials]) for k in ("cat", "call"))
        draws = m.shuffle_within_cats(calls, cats, 50, np.random.default_rng(1))
        for cat in np.unique(cats):
            self.assertTrue((np.sort(draws[:, cats == cat], axis=1) == np.sort(calls[cats == cat])).all())
        self.assertGreater(len({tuple(d) for d in draws}), 40)

    def test_household_interval_redraws_whole_homes(self):
        ci = m.household_ci(np.array([1.0, 0, 0, 0]), np.array([7, 9, 9, 9]), np.random.default_rng(1), 999)
        self.assertEqual(ci, [0.0, 1.0])  # both draws from home 9, or both from home 7
        self.assertEqual(m.household_ci(np.full(4, 0.5), np.array([7, 9, 9, 9]), np.random.default_rng(1), 99),
                         [0.5, 0.5])

    def test_losses_and_verdict(self):
        self.assertTrue(np.allclose(m.log_loss(np.array([0.25, 0.25]), np.array([1.0, 0.0])),
                                    -np.log([0.25, 0.75])))
        self.assertEqual(m.verdict([0.01, 0.2], 0.01), "supported within scope")
        for ci, p in (([-0.01, 0.2], 0.01), ([0.0, 0.2], 0.01), ([0.01, 0.2], 0.05)):
            self.assertEqual(m.verdict(ci, p), "not supported")

    def test_planted_call_effect_is_found_and_a_cat_effect_is_not(self):
        planted = m.synthetic(random.Random(1), effect={"hiss": -4, "yowl": -4, "trill": 4, "purr": 4})
        out = m.score_held_out(planted, n_perm=199, n_boot=500, chunk=100)
        self.assertEqual(out["verdict"], "supported within scope")
        self.assertEqual(out["primary_call_type_log_loss"]["p"], 1 / 200)
        self.assertGreater(out["secondary_valence_log_loss"]["gain"], out["primary_call_type_log_loss"]["gain"])
        self.assertGreater(out["secondary_call_type_brier"]["gain"], 0)
        self.assertLess(out["largest_probability_gap_between_solvers"], 1e-3)
        for t in planted:  # approach now depends on the cat alone
            t["y"] = float(t["cat"].endswith("0"))
        out = m.score_held_out(planted, n_perm=199, n_boot=500)
        self.assertEqual(out["verdict"], "not supported")
        self.assertLess(out["primary_call_type_log_loss"]["gain"], 0)


if __name__ == "__main__":
    unittest.main()
