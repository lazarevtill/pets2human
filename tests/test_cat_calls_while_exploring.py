import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import cat_calls_while_exploring as t


def room(pull, clock, cats=24, length=300, seed=4):
    """Cats explore less as time passes. `pull` raises calling while exploring, `clock` raises it early on."""
    rng, out = np.random.default_rng(seed), {}
    for k in range(cats):
        bouts, at = [], 0.0
        while at < length:
            on, off = rng.uniform(10, 40), rng.uniform(10, 40) * (0.4 + 2 * at / length)
            bouts.append((at, min(length, at + on)))
            at += on + off
        s = np.arange(length) + rng.uniform(0, 1, length)
        rate = 0.15 * (1 + pull * t.inside(s, bouts)) * (1 + clock * (1 - s / length))
        out[k] = {"span": (7.0, 7.0 + length), t.EXPLORE: bouts,
                  t.CALL: [(c, c) for c in s[rng.uniform(size=length) < rate]]}
    return out


class CallsWhileExploringTest(unittest.TestCase):
    def test_finds_a_real_pull_and_its_sign(self):
        for pull, word in ((2.0, "supported"), (-0.8, "contradicted")):
            raw, matched = t.per_cat(room(pull, 0), t.EXPLORE)
            self.assertTrue(t.verdict(t.summary(matched)).startswith(word))

    def test_shared_clock_is_removed(self):
        means = [[x.mean() for x in t.per_cat(room(0, 4, seed=s), t.EXPLORE)] for s in range(12)]
        raw, matched = np.mean(means, 0)
        self.assertGreater(raw, 0.04)
        self.assertLess(abs(matched), 0.02)

    def test_random_shift_removes_the_pull(self):
        rng = np.random.default_rng(1)
        m = np.mean([t.per_cat(room(2.0, 0), t.EXPLORE, rng)[1].mean() for _ in range(20)])
        self.assertLess(abs(m), 0.03)

    def test_only_joins_the_kept_seconds(self):
        rec = {"span": (0, 100), t.EXPLORE: [(10, 20)], t.SIT: [(50, 80)], t.CALL: [(5, 5), (15, 15), (60, 60)]}
        got = t.only({"a": rec}, t.EXPLORE, t.SIT)["a"]
        self.assertEqual(got["span"], (0.0, 40))
        self.assertEqual(sorted(c for c, _ in got[t.CALL]), [5, 20])

    def test_only_keeps_a_call_at_the_first_instant_of_a_bout(self):
        rec = {"span": (0, 9), t.SIT: [(0, 0.1), (1.3, 1.5)], t.EXPLORE: [(0.7, 0.9)], t.CALL: [(0.7, 0.7)]}
        got = t.only({"a": rec}, t.EXPLORE, t.SIT)["a"]
        self.assertTrue(t.inside([got[t.CALL][0][0]], got[t.EXPLORE])[0])

    def test_eligibility_and_edges(self):
        rec = lambda n, stop: {"span": (0, 100), t.EXPLORE: [(0, stop)], t.CALL: [(i, i) for i in range(n)]}
        self.assertEqual(list(t.eligible({1: rec(5, 50), 2: rec(4, 50), 3: rec(9, 95), 4: rec(9, 5)}, t.EXPLORE)), [1])
        self.assertEqual(t.inside([0, 10, 20], [(10, 20)]).tolist(), [False, True, False])

    def test_verdict_bands(self):
        v = lambda lo, hi: t.verdict({"ci": [lo, hi]})
        self.assertEqual(v(-.04, .04), "no link larger than the margin")
        self.assertEqual(v(-.04, .12), "inconclusive")

    def test_identical_coders_agree(self):
        r = room(1, 0, cats=3)
        got = t.coders(r, r)
        self.assertAlmostEqual(got["kappa"], 1)
        self.assertEqual(got["calls"][0], got["first_coder_calls_matched_within_1s"])


if __name__ == "__main__":
    unittest.main()
