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
        self.assertAlmostEqual(t.habit(t.pairs(world(habit=1, dogs=80))), 1)
        self.assertLess(abs(np.mean([t.habit(t.pairs(world(seed=s))) for s in range(12)])), 0.05)
        self.assertTrue(t.verdict(t.summary(t.pairs(world(dogs=600)))).startswith("not repeated"))

    def test_videos_of_one_day_are_never_paired(self):
        means = [t.habit(t.pairs(world(same_day=0.9, seed=s))) for s in range(12)]
        self.assertLess(abs(np.mean(means)), 0.05)

    def test_by_hand(self):
        kind = np.full((3, t.VIDEOS), np.nan)
        kind[0, [1, 2, 5]] = [1, 0, 1]  # webcam, days 0, 0 and 1: pairs (1, 5) agree and (2, 5) do not
        kind[0, 4] = 0                  # filmed by a person: alone in its set
        kind[1, [1, 9]] = [1, 1]
        kind[2, 3] = 0
        rows = t.pairs(kind)            # the others' whining share by webcam: 1/2 for dog 0; (2/3 + 0) / 2 for dog 1
        np.testing.assert_allclose(rows, [[1 / 2, 1 / 2, 2], [1, 1 / 3, 1]])
        self.assertEqual(len(t.pairs(kind, near=2)), 1)

    def test_housing_alone_is_not_taken_for_a_dogs_own_tendency(self):
        rng, plain, matched = np.random.default_rng(5), [], []
        for _ in range(12):
            group = np.arange(60) % 2
            kind = (rng.uniform(size=(60, t.VIDEOS)) < np.where(group == 1, 0.8, 0.2)[:, None]).astype(float)
            kind[rng.uniform(size=kind.shape) > 0.25] = np.nan
            plain.append(t.habit(t.pairs(kind)))
            matched.append(t.habit(t.pairs(kind, group=group)))
        self.assertGreater(np.mean(plain), 0.2)
        self.assertLess(abs(np.mean(matched)), 0.05)

    def test_chance_from_the_same_group_by_hand(self):
        kind = np.full((4, t.VIDEOS), np.nan)
        kind[0, [1, 5]] = [1, 1]
        kind[1, 1], kind[2, 1], kind[3, 1] = 1, 0, 0
        rows = t.pairs(kind, group=np.array([0, 0, 0, 1]))
        np.testing.assert_allclose(rows, [[1, 1 / 2, 1]])  # dogs 1 and 2 only; with dog 3 it would be 1/3
        self.assertEqual(len(t.pairs(kind, group=np.array([0, 1, 1, 1]))), 0)  # nobody to compare with

    def test_few_dogs_give_no_result(self):
        self.assertIsNone(t.summary(t.pairs(world(dogs=3)))["habit"])


if __name__ == "__main__":
    unittest.main()
