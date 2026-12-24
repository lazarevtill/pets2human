import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import kitten_call_order as t

t.DRAWS = 500


def world(change=0.0, own=0.0, loud=0.0, litters=13, seed=0):
    """`change`: log change of length from first to last call in every kitten; `own`: spread of each kitten's private
    change, the same at both ages; `loud`: loudness rises and takes length with it."""
    rng, out = np.random.default_rng(seed), []
    for g in range(litters):
        for k in range(3):
            private = own * rng.normal()
            for age in (3, 6):
                n = int(rng.integers(20, 60))
                x = np.linspace(-0.5, 0.5, n)
                loudness = 60 + 10 * loud * x + rng.normal(size=n)
                y = (change + private) * x + 0.05 * loud * (loudness - 60) + 0.25 * rng.normal(size=n)
                s = {"home": str(g), "cat": f"{g}_{k}", "age": age, "clean": True, "length": np.exp(y), "loudness": loudness}
                s["length_at_equal_loudness"] = t.without(y, loudness)
                out.append(s)
    return out


class OrderTest(unittest.TestCase):
    def test_verdicts(self):
        v = lambda **k: t.verdict(t.trend(world(**k), "length"))
        self.assertIn("longer", v(change=0.3))
        self.assertIn("shorter", v(change=-0.3))
        self.assertEqual(v(), "no shared change as large as T-8's margin")

    def test_loudness_can_be_taken_away(self):
        w = world(loud=1)
        self.assertGreater(t.trend(w, "length")["estimate"], 0.2)
        self.assertLess(abs(t.trend(w, "length_at_equal_loudness")["estimate"]), 0.06)

    def test_a_private_course_is_found_and_a_shared_one_is_not_taken_for_it(self):
        self.assertLess(t.own_course(world(own=0.8))["p"], 0.02)
        self.assertGreater(t.own_course(world(change=0.8, seed=2))["p"], 0.05)

    def test_missing_and_zero_values_leave_with_their_whole_call(self):
        length = np.array([1.0, np.nan, 0.0, 2.0, 3.0, 4.0])
        loudness = np.array([60.0, 61, 62, np.nan, 64, 65])
        s = t.measures({"length": length, "loudness": loudness, "pitch": np.array([1.0, 2, np.nan, 4, 5, 6])})
        np.testing.assert_array_equal(s["length"], [1, 2, 3, 4])
        np.testing.assert_array_equal(s["pitch"], [1, 2, 4, 5, 6])
        np.testing.assert_allclose(s["length_at_equal_loudness"], t.without(np.log([1.0, 3, 4]), np.array([60.0, 64, 65])))

    def test_own_course_says_when_it_cannot_be_computed(self):
        alone = [{"home": str(k), "cat": str(k), "age": a, "length": np.arange(1.0, 6)} for k in range(6) for a in (3, 6)]
        same = [{"home": "a", "cat": str(k), "age": a, "length": np.arange(1.0, 6)} for k in range(6) for a in (3, 6)]
        for sessions in (alone, same):  # no littermates; littermates without any difference
            r = t.own_course(sessions)
            self.assertIsNone(r["correlation"])
            self.assertIsNone(r["p"])

    def test_by_hand(self):
        s = [{"home": "a", "length": np.array([1.0, 2, 3])}, {"home": "a", "length": np.array([2.0, 1, 1])}]
        value, weight = t.unit_values(s, "length")["a"]
        self.assertAlmostEqual(value, (1 - 2 / 3) / 2)
        self.assertEqual(weight, 4)
        np.testing.assert_allclose(t.without(np.array([1.0, 2, 3]), np.array([5.0, 6, 7])), 0, atol=1e-12)
        self.assertAlmostEqual(t.percent([{"home": "a", "length": np.array([1.0, 1.5, 2.25])}], "length"), 125)


if __name__ == "__main__":
    unittest.main()
