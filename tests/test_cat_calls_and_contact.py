import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import cat_calls_and_contact as t


def world(purr, meow, shared=0.0, cats=60, seed=2):
    """`purr` and `meow` tie each call type to the cat's own contact; `shared` gives both the same course."""
    rng = np.random.default_rng(seed)
    course = np.linspace(shared, -shared, 5)
    contact = np.clip(0.4 + 0.2 * course + rng.normal(0, 0.2, (cats, 5)), 0, 1)
    rate = lambda k: np.exp(k * (contact - contact.mean(1, keepdims=True)) + course)
    return contact, rng.poisson(rate(purr)).astype(float), rng.poisson(rate(meow)).astype(float)


class CallsAndContactTest(unittest.TestCase):
    def run_world(self, *a, **k):
        contact, purr, meow = world(*a, **k)
        return t.one_type(contact, purr)["matched"], t.one_type(contact, meow)["matched"]

    def test_finds_opposite_ties(self):
        self.assertEqual(t.verdict(*self.run_world(4, -4)), "supported for both")
        self.assertEqual(t.verdict(*self.run_world(4, 0)), "supported for purrs only")
        self.assertTrue(t.verdict(*self.run_world(-4, 0)).startswith("contradicted"))

    def test_shared_course_over_episodes_is_removed(self):
        got = np.array([[t.one_type(c, p)[k]["mean"] for k in ("raw", "matched")]
                        for s in range(15) for c, p, _ in [world(0, 0, shared=1.0, seed=s)]]).mean(0)
        self.assertGreater(got[0], 0.05)
        self.assertLess(abs(got[1]), 0.01)

    def test_score_by_hand(self):
        contact = np.array([[1.0, 0, 0, 0, 0], [0, 0, 0, 0, 1.0], [0, 0, 0, 0, 0]])
        calls = np.array([[3.0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 2]])
        keep = t.usable(contact, calls)
        self.assertEqual(keep.tolist(), [True, False, False])
        own, matched = t.scores(contact, t.share(calls), keep)
        self.assertAlmostEqual(own[0], 0.8)
        self.assertAlmostEqual(matched[0], 0.8 - (-0.2 + 0) / 2)

    def test_even_calls_count_as_zero(self):
        contact, _, _ = world(0, 0)
        got = t.one_type(contact, np.full(contact.shape, 3.0))["matched"]
        self.assertEqual((got["above_zero"], got["below_zero"]), (0, 0))

    def test_holm(self):
        v = lambda p, a, q, b: t.verdict({"p": p, "mean": a}, {"p": q, "mean": b})
        self.assertEqual(v(.01, 1, .04, -1), "supported for both")
        self.assertEqual(v(.03, 1, .04, -1), "inconclusive")
        self.assertEqual(v(.5, 1, .01, -1), "supported for meows only")


if __name__ == "__main__":
    unittest.main()
