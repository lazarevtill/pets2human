import unittest

try:
    import numpy as np
    import scipy  # noqa: F401
    import soundfile  # noqa: F401
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name not in {"numpy", "scipy", "soundfile"}:
        raise
    raise unittest.SkipTest("needs numpy, scipy and soundfile") from exc

from experiments import s02_pant_identity as t40
from experiments import s02_pant_loudness_control as t


def world(pant, other, dogs=8, seed=5):
    """Rows as `events` returns them; `pant` and `other` scale a feature pattern of its own per dog."""
    rng = np.random.default_rng(seed)
    who = rng.normal(size=(dogs, 25))
    x = lambda d, k: who[d] * k + rng.normal(size=25)
    return [(str(d), first, str(d // 2), "a", False, 0.0, (d, i), x(d, pant), x(d, other), rng.normal(size=25))
            for d in range(dogs) for first in (True, False) for i in range(20)], [str(d) for d in range(dogs)]


class LoudnessControlTest(unittest.TestCase):
    def test_free_windows_keep_their_distance(self):
        g = t.free_starts([(1.0, 1.2)], 3.0, 0.2)
        self.assertTrue(all(s + 0.5 <= 0.8 + 1e-9 or s >= 1.4 - 1e-9 for s in g))
        self.assertIn(0.3, np.round(g, 2))
        self.assertIn(1.4, np.round(g, 2))
        self.assertAlmostEqual(g.max(), 2.5)

    def test_match_takes_the_closest_level_at_the_pants_length(self):
        rng = np.random.default_rng(1)
        x = np.r_[rng.normal(size=8000) * 10, rng.normal(size=8000) * 100, rng.normal(size=8000) * 200]
        start, gap = t.matched(x, 0.55, 0.85, np.array([0.0, 1.0]))  # 20 dB quieter, 6 dB louder
        self.assertEqual(start, 1.0)
        self.assertAlmostEqual(gap, 6, delta=0.5)
        self.assertEqual(t.matched(x, 0.55, 0.85, np.array([])), (None, np.inf))
        self.assertAlmostEqual(t.matched(x, 0.55, 0.85, np.array([0.55]))[1], 0)

    def test_a_dog_specific_pant_is_supported_and_a_session_sound_is_not(self):
        self.assertEqual(t.verdict(t.compare(*world(1, 0), 8, 500)), "supported")
        r = t.compare(*world(1, 1), 8, 500)
        self.assertGreater(r["control"]["pairwise_accuracy"], 0.9)
        self.assertEqual(t.verdict(r), "contradicted")

    def test_verdict_rules(self):
        r = lambda lo, hi, p: {"pant minus control": {"ci95": [lo, hi], "p_one_sided": p}}
        self.assertEqual(t.verdict(r(0.01, 0.2, 0.01)), "supported")
        self.assertEqual(t.verdict(r(0.01, 0.2, 0.2)), "inconclusive")
        self.assertEqual(t.verdict(r(-0.05, 0.109, 0.2)), "contradicted")
        self.assertEqual(t.verdict(r(-0.05, 0.111, 0.2)), "inconclusive")

    def test_each_date_is_left_out_once(self):
        rows, dogs = world(1, 0)
        r = t.without_each_date(rows, dogs, 8)
        self.assertEqual([v["dogs_left"] for v in r], [6] * 4)
        self.assertEqual(sorted(v["pant minus control"] for v in r), [v["pant minus control"] for v in r])


if __name__ == "__main__":
    unittest.main()
