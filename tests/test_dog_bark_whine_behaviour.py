import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import dog_bark_whine_behaviour as t


def world(link=0.0, trait=0.0, day=0.0, dogs=60, seed=0):
    """`link` ties behaviour 0 to whining; `trait` makes whining dogs show more of it in every video; `day` raises
    whining and the behaviour together in all dogs filmed on some days."""
    rng, n = np.random.default_rng(seed), dogs * 8
    dog, date = np.repeat(np.arange(dogs), 8), np.tile(np.arange(8), dogs)
    whiny, special = rng.uniform(-1, 1, dogs)[dog], np.isin(date, (1, 4, 6)) - 3 / 8
    whine = rng.uniform(size=n) < np.clip(0.5 + 0.3 * whiny + 0.6 * day * special, 0, 1)
    y = rng.uniform(size=(n, len(t.BEHAVIOURS)))
    y[:, 0] += link * whine + trait * whiny + day * special
    return {"dog": dog, "stratum": dog, "date": date, "front": np.full(n, True), "y": y,
            "bark": np.where(whine, 0, 0.5), "whine": np.where(whine, 0.5, 0)}


def run(d, y=None):
    return t.compare(d, d["front"], t.label(d["bark"], d["whine"]), y)


class CallTest(unittest.TestCase):
    def test_finds_the_planted_behaviour_only(self):
        self.assertEqual(t.verdict(run(world(link=0.25))), "supported: Pawing_at_door")
        self.assertAlmostEqual(run(world(link=0.25, dogs=400))["Pawing_at_door"]["difference"], 0.25, delta=0.05)

    def test_joint_intervals_cover_all_behaviours_at_once(self):
        r = [run(world(seed=s, dogs=30)) for s in range(40)]
        inside = lambda x, name: all(x[b][name][0] <= 0 <= x[b][name][1] for b in t.BEHAVIOURS)
        self.assertGreaterEqual(sum(inside(x, "ci_all_together") for x in r), 34)
        self.assertLess(sum(inside(x, "ci") for x in r), 34)

    def test_differences_between_dogs_do_not_count(self):
        self.assertEqual(t.verdict(run(world(trait=2))), "not shown")

    def test_a_shared_day_is_removed_by_the_other_dogs(self):
        d = world(day=1)
        self.assertGreater(run(d)["Pawing_at_door"]["difference"], 0.1)
        self.assertLess(abs(run(d, t.same_day(d))["Pawing_at_door"]["difference"]), 0.06)

    def test_a_day_without_other_dogs_is_left_out(self):
        d = world(dogs=20)
        d["date"][0] = 99  # the only dog filmed that day: nothing to compare it with
        self.assertTrue(np.isnan(t.same_day(d)[0]).all())
        self.assertTrue(np.isfinite(run(d, t.same_day(d))["Pawing_at_door"]["difference"]))

    def test_false_alarms_stay_near_five_percent(self):
        hits = sum(t.verdict(run(world(seed=s, dogs=30))) != "not shown" for s in range(60))
        self.assertLessEqual(hits, 8)

    def test_label_and_difference_by_hand(self):
        np.testing.assert_array_equal(t.label(np.array([0, .5, .25, 0]), np.array([0, .25, .5, 1 / 12])),
                                      [np.nan, 0, 1, 1])
        y = np.array([[1.0], [3], [5], [9], [2]])
        top, bottom = t.contributions(np.array([1, 1, 1, 2, 2]), np.array([0, 0, 0, 1, 1]),
                                      np.array([1.0, 0, 0, 1, 1]), y)
        self.assertAlmostEqual(top.sum() / bottom.sum(), 1 - 4)  # the dog without a second kind is left out
        self.assertEqual(len(top), 1)


if __name__ == "__main__":
    unittest.main()
