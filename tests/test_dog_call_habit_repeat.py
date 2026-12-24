import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import dog_call_habit_repeat as t


def world(habit=0.0, same_day=0.0, dogs=46, seed=0):
    """A video copies the dog's own kind with chance `habit`, the kind of that dog's day with `same_day`, else chance."""
    rng = np.random.default_rng(seed)
    draw = lambda *size: (rng.uniform(size=size) < 0.45).astype(float)
    own, day, u = draw(dogs, 1), draw(dogs, 7)[:, t.DAY], rng.uniform(size=(dogs, t.VIDEOS))
    kind = np.where(u < habit, own, np.where(u < habit + same_day, day, draw(dogs, t.VIDEOS)))
    return np.where(rng.uniform(size=kind.shape) < 0.25, kind, np.nan)


class HabitRepeatTest(unittest.TestCase):
    def test_verdicts_and_scale(self):
        self.assertTrue(t.verdict(t.summary(t.pairs(world(habit=0.8)))).startswith("dogs differ consistently"))
        self.assertAlmostEqual(t.habit(t.pairs(world(habit=1, dogs=80)))[0], 1)
        self.assertLess(abs(np.mean([t.habit(t.pairs(world(seed=s)))[0] for s in range(12)])), 0.05)
        self.assertTrue(t.verdict(t.summary(t.pairs(world(dogs=600)))).startswith("not repeated"))

    def test_videos_of_one_day_are_never_paired(self):
        means = [t.habit(t.pairs(world(same_day=0.9, seed=s)))[0] for s in range(12)]
        self.assertLess(abs(np.mean(means)), 0.05)

    def test_by_hand(self):
        kind = np.full((3, t.VIDEOS), np.nan)
        kind[0, [1, 2, 5]] = [1, 0, 1]  # webcam, days 0, 0 and 1: pairs (1, 5) agree and (2, 5) do not
        kind[0, 4] = 0                  # filmed by a person: alone in its set
        kind[1, [1, 9]] = [1, 1]
        kind[2, 3] = 0
        a, c, n = (x[0] for x in t.rows(t.pairs(kind)))  # the others' whining share by webcam: 1/2; (2/3 + 0) / 2
        np.testing.assert_allclose([a[:2], c[:2], n[:2]], [[1 / 2, 1], [1 / 2, 1 / 3], [2, 1]])
        self.assertTrue(np.isnan(a[2]))
        self.assertEqual(t.rows(t.pairs(kind, near=2))[2].sum(), 1)

    def test_the_other_dogs_come_from_the_resample(self):
        kind = np.full((3, t.VIDEOS), np.nan)
        kind[0, [1, 5]], kind[1, 1], kind[2, 1] = [1, 1], 1, 0
        chance = lambda k: t.rows(t.pairs(kind), None, np.array([k], float))[1][0, 0]
        self.assertAlmostEqual(chance([1, 1, 1]), 1 / 2)
        self.assertAlmostEqual(chance([2, 3, 1]), 3 / 4)  # copies of dog 0 are not other dogs
        self.assertAlmostEqual(chance([1, 0, 1]), 0)
        self.assertTrue(np.isnan(chance([3, 0, 0])))

    def test_undefined_results_say_so(self):
        same = np.ones((8, t.VIDEOS))  # every label the same: chance agreement is already complete
        r = t.summary(t.pairs(same))
        self.assertEqual((r["habit"], r["ci"]), (None, None))
        self.assertEqual(t.verdict(r), "insufficient")
        self.assertEqual(t.verdict(t.summary(t.pairs(world(dogs=3)))), "insufficient")

    def test_unknown_proximity_is_its_own_group(self):
        d = {"near": np.array([[0.0, 0], [np.nan, np.nan], [0, 3], [0, np.nan], [3, np.nan]]), "touch": np.zeros((5, 2)),
             "bark": np.zeros((5, 2))}
        np.testing.assert_array_equal(t.housing(d), [0, -1, 1, -1, -1])  # a positive value does not make up for a missing one

    def test_housing_alone_is_not_taken_for_a_dogs_own_tendency(self):
        rng, plain, matched = np.random.default_rng(5), [], []
        for _ in range(12):
            group = np.arange(60) % 2
            kind = (rng.uniform(size=(60, t.VIDEOS)) < np.where(group == 1, 0.8, 0.2)[:, None]).astype(float)
            kind[rng.uniform(size=kind.shape) > 0.25] = np.nan
            plain.append(t.habit(t.pairs(kind))[0])
            matched.append(t.habit(t.pairs(kind), group)[0])
        self.assertGreater(np.mean(plain), 0.2)
        self.assertLess(abs(np.mean(matched)), 0.05)

    def test_chance_from_the_same_group_by_hand(self):
        kind = np.full((4, t.VIDEOS), np.nan)
        kind[0, [1, 5]] = [1, 1]
        kind[1, 1], kind[2, 1], kind[3, 1] = 1, 0, 0
        a, c, _ = t.rows(t.pairs(kind), np.array([0, 0, 0, 1]))
        self.assertEqual((a[0, 0], c[0, 0]), (1, 1 / 2))  # dogs 1 and 2 only; with dog 3 it would be 1/3
        self.assertTrue(np.isnan(t.rows(t.pairs(kind), np.array([0, 1, 1, 1]))[0][0, 0]))  # nobody to compare with

    def test_few_dogs_give_no_result(self):
        self.assertIsNone(t.summary(t.pairs(world(dogs=3)))["habit"])


if __name__ == "__main__":
    unittest.main()
