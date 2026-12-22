"""Synthetic checks for the C01 room positive control. The power table in the run record comes from

    python -m experiments.c01_handles_room_control WAV_DIR --simulate 2000
"""

import tempfile
import unittest

from experiments import c01_handles_room_control as study

np = study.np


class LayoutTest(unittest.TestCase):
    def test_verdict(self):
        self.assertEqual(study.verdict(.01, (.6, .9)), "handles see place")
        self.assertEqual(study.verdict(.01, (.45, .9)), "inconclusive")
        self.assertEqual(study.verdict(.3, (.3, .7)), "handles insensitive to place")
        self.assertEqual(study.verdict(.3, (.3, .8)), "inconclusive")

    def test_any_input_but_the_pinned_release_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "440"):
                study.run(folder)


def synthetic(rng, homes=6, room=0.0, sizes=(1, 9)):
    """Two cats per home, sessions 1-3, every situation; clip counts per block drawn from `sizes`."""
    cat, home, session, situation = [], [], [], []
    for h in range(homes):
        for c in (2 * h, 2 * h + 1):
            for s in (1, 2, 3):
                for sit in "BFI":
                    n = rng.integers(*sizes)
                    cat += [c] * n
                    home += [h] * n
                    session += [s] * n
                    situation += [sit] * n
    cat, home, session, situation = map(np.array, (cat, home, session, situation))
    x = (rng.normal(size=(cat.max() + 1, 8))[cat] + rng.normal(size=(len(cat), 8))
         + room * rng.normal(size=(homes, 8))[home] * (situation == "I")[:, None])
    return x, cat, home, session, situation


@unittest.skipIf(np is None, "needs experiments/c01_requirements.txt")
class SyntheticTest(unittest.TestCase):
    def test_triplets_never_compare_within_a_session(self):
        keys = np.array([1, 3, 11, 12])  # cat 0: home s1, home s3, I s1, I s2
        trip = study.triplets(keys)
        self.assertEqual(sorted(map(tuple, keys[trip].tolist())), [(3, 11, 1), (12, 11, 1)])
        unit, count = study.units(keys)
        self.assertEqual((unit.tolist(), count), ([0, 1, 0, 1], 1))

    def test_shuffled_labelings_equal_relabelled_data(self):
        rng = np.random.default_rng(5)
        x, cat, home, session, situation = synthetic(rng)
        full = study.evaluate(x, cat, home, session, situation, labelings=40, seed=9)
        key = study.blocks(cat, session, situation)
        keys = np.unique(key)
        unit, count = study.units(keys)
        flip = np.random.default_rng(9).integers(0, 2, (40, count + 1)).astype(bool)
        for row in (3, 17, 31):
            swap = np.isin(key, keys[(unit < count) & flip[row][unit]])  # whole cat x session units
            relabelled = np.where(swap, np.where(situation == "I", "B", "I"), situation)
            again = study.evaluate(x, cat, home, session, relabelled, labelings=2)
            self.assertAlmostEqual(again["estimate"], full["null"][row], places=12)

    def test_planted_room_is_found_and_absent_room_is_not_claimed(self):
        rng = np.random.default_rng(2)
        found = study.evaluate(*synthetic(rng, room=1.5), labelings=2000)
        self.assertGreater(found["estimate"], .9)
        self.assertEqual(study.verdict(found["p"], found["ci95"]), "handles see place")
        self.assertEqual((found["homes"], found["cats"]), (6, 12))
        null = [study.evaluate(*synthetic(rng), labelings=500) for _ in range(30)]
        self.assertLess(np.mean([r["p"] <= .05 for r in null]), .2)
        self.assertAlmostEqual(np.mean([r["estimate"] for r in null]), .5, delta=.06)

    def test_food_only_check_drops_brushing(self):
        rng = np.random.default_rng(3)
        x, cat, home, session, situation = synthetic(rng)
        both, food = (study.evaluate(x, cat, home, session, situation, check=c, labelings=10)
                      for c in (("B", "F"), ("F",)))
        self.assertEqual(both["triplets"], food["triplets"])  # same blocks exist with F alone
        self.assertLess(food["clips"], both["clips"])

    def test_simulation_runs_on_a_structure(self):
        rng = np.random.default_rng(4)
        struct = synthetic(rng)[1:]
        row = study.simulated(0, struct, .9, labelings=200)
        self.assertEqual(len(row), 8)
        self.assertGreater(row[0], .7)


if __name__ == "__main__":
    unittest.main()
