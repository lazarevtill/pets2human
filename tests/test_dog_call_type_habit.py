import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import dog_call_type_habit as t


def world(habit=0.0, breed=0.0, mood=0.0, dogs=120, seed=0):
    """Each video copies the dog's own kind with chance `habit`, its breed group's with `breed`, the kind of its
    current ten-day period with `mood`, and is otherwise drawn at random."""
    rng, n = np.random.default_rng(seed), 6
    dog, day = np.repeat(np.arange(dogs), n), np.tile(np.array([1, 4, 8, 21, 24, 28]), dogs)
    group, two = dog % 6, np.tile([0, 1, 0, 1, 0, 1], dogs)
    draw = lambda size: (rng.uniform(size=size) < 0.4).astype(float)
    own, of_group, period = draw(dogs)[dog], (group % 2).astype(float), draw((dogs, 2))[dog, (day > 14).astype(int)]
    u, kind = rng.uniform(size=dogs * n), draw(dogs * n)
    kind = np.where(u < habit, own, np.where(u < habit + breed, of_group, np.where(u < habit + breed + mood, period, kind)))
    return {"dog": dog, "two": two, "day": day, "group": group, "kind": kind, "front": np.full(dogs * n, True),
            "called": np.ones(dogs * n)}


def habit(d, **k):
    return t.kappa(t.pairs(d, d["kind"], **k))


class HabitTest(unittest.TestCase):
    def test_ends_of_the_scale(self):
        self.assertLess(abs(np.mean([habit(world(seed=s)) for s in range(8)])), 0.04)
        self.assertAlmostEqual(habit(world(habit=1)), 1)

    def test_verdicts(self):
        self.assertEqual(t.verdict(t.summary(t.pairs(d := world(), d["kind"]))), "not shown that the dog matters")
        self.assertIn("more than", t.verdict(t.summary(t.pairs(d := world(habit=0.95), d["kind"]))))
        self.assertIn("less than", t.verdict(t.summary(t.pairs(d := world(habit=0.55), d["kind"]))))

    def test_breed_group_is_removed(self):
        d = world(breed=0.9)
        self.assertGreater(habit(d), 0.6)
        self.assertLess(abs(habit(d, same_group=True)), 0.15)

    def test_a_passing_mood_shows_in_close_days_only(self):
        d = world(mood=0.8)
        self.assertGreater(t.close_against_far(d)["ci"][0], 0)
        self.assertLess(abs(habit(d, near=t.FAR)), 0.15)

    def test_by_hand(self):
        d = {"dog": np.array([1, 1, 1, 2, 3]), "two": np.zeros(5, int), "day": np.array([1, 2, 30, 1, 1]),
             "group": np.array([1, 1, 1, 1, 2]), "kind": np.array([1.0, 1, 0, 1, 0])}
        row = t.pairs(d, d["kind"])[0]  # the other dogs' share of whining is 1/2
        np.testing.assert_allclose(row, [1 / 3, 1 / 2, 3, 1])
        np.testing.assert_allclose(t.pairs(d, d["kind"], same_group=True)[0][:2], [1 / 3, (1 + .5 + .5) / 3])
        np.testing.assert_allclose(t.pairs(d, d["kind"], far=t.NEAR)[0][:3], [1, 1 / 2, 1])


if __name__ == "__main__":
    unittest.main()
