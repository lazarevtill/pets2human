import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import dog_call_kind_two_weeks as t


def world(own=0.0, passing=0.0, dogs=27, seed=0):
    """A session copies the dog's own kind with chance `own`, or the kind of the session before with `passing`."""
    rng = np.random.default_rng(seed)
    draw = lambda *size: (rng.uniform(size=size) < 0.5).astype(float)
    mine, kind = draw(dogs), draw(dogs, 6)
    for s in range(6):
        u = rng.uniform(size=dogs)
        before = kind[:, s - 1] if s else kind[:, s]
        kind[:, s] = np.where(u < own, mine, np.where(u < own + passing, before, kind[:, s]))
    return np.where(rng.uniform(size=kind.shape) < 0.6, kind, np.nan)


class TwoWeeksTest(unittest.TestCase):
    def test_scale_and_verdicts(self):
        self.assertAlmostEqual(t.number(t.pairs(world(own=1, dogs=80)))[0], 1)
        self.assertLess(abs(np.mean([t.number(t.pairs(world(seed=s)))[0] for s in range(20)])), 0.06)
        self.assertTrue(t.verdict(t.summary(t.pairs(world(own=0.85)))).startswith("dogs differ"))
        self.assertTrue(t.verdict(t.summary(t.pairs(world(dogs=900)))).startswith("not found"))
        self.assertEqual(t.verdict(t.summary(t.pairs(world(dogs=3)))), "insufficient")
        self.assertEqual(t.verdict(t.summary(t.pairs(np.ones((9, 6))))), "insufficient")

    def test_a_passing_state_fades_with_distance(self):
        q = world(passing=0.8, dogs=900)
        self.assertGreater(t.number(t.pairs(q, far=1))[0], t.number(t.pairs(q, near=3))[0] + 0.2)

    def test_by_hand(self):
        x = np.nan
        q = t.pairs(np.array([[1, 0, x, x, x, 1], [1, x, x, x, x, x], [0, x, x, x, x, x]]))
        a, c = t.rows(q)  # dog 0: one of three pairs agrees; the others whine in half of their sessions
        np.testing.assert_allclose([a[0, 0], c[0, 0]], [1 / 3, 1 / 2])
        self.assertTrue(np.isnan(a[0, 1]))
        self.assertAlmostEqual(t.rows(q, np.array([[2.0, 3, 1]]))[1][0, 0], (2 * 0.75 + 1 * 0.25) / 3)
        self.assertEqual(t.pairs(np.array([[1, 0, x, x, x, 1]]), near=4)["pairs"][0], 2)

    def test_table_checks(self):
        head = ["", "ID"] + [f"Kennel{s}.{c}" for c in ("Barking", "Whining") for s in t.SESSIONS]
        line = lambda dog, v: ["1", dog] + [v] * 12
        bark, whine = t.table([head, line("a", "0.5"), line("a", "0.5"), line("b", "NA")])
        self.assertEqual(bark.shape, (2, 6))
        self.assertTrue(np.isnan(whine[1]).all())
        for bad in ([line("a", "0.5"), line("a", "0.4")], [line("a", "1.5")]):
            with self.assertRaises(SystemExit):
                t.table([head] + bad)


if __name__ == "__main__":
    unittest.main()
