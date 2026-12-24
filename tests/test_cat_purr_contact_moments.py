import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import cat_purr_contact_moments as t


def world(pull, greeting=0.0, cats=8, seed=0, n=60):
    """Contact comes in bouts. `pull` ties purrs to them; `greeting` puts both at the start of a block for every cat."""
    rng, out = np.random.default_rng(seed), {}
    early = np.exp(-np.arange(n) / 10)
    for c in range(cats):
        for phase in t.HOME:
            contact = np.zeros(n)
            for _ in range(3):
                a = rng.integers(n)
                contact[a:a + rng.integers(3, 9)] = 1
            contact = np.maximum(contact, rng.uniform(size=n) < greeting * early)
            purr = rng.uniform(size=n) < np.clip(0.08 + pull * contact + greeting * early, 0, 1)
            contact[rng.uniform(size=n) < 0.1] = np.nan
            out[c, 30, phase] = (contact, purr.astype(float), np.zeros(n))
    return out


class PurrMomentsTest(unittest.TestCase):
    def setUp(self):
        t.SHIFTS = 400

    def test_finds_purrs_inside_contact_and_outside(self):
        self.assertEqual(t.verdict(t.test(world(0.5), 1)), "supported in these cats")
        self.assertEqual(t.verdict(t.test(world(-0.08, cats=20), 1)), "contradicted in these cats")

    def test_shared_greeting_is_removed(self):
        real = [t.pooled(b, t.expected(b), 1) for b in (world(0, greeting=0.8, seed=s) for s in range(20))]
        plain = [t.pooled(b, {k: x[0] - np.nanmean(x[0]) for k, x in b.items()}, 1)
                 for b in (world(0, greeting=0.8, seed=s) for s in range(20))]
        self.assertGreater(np.mean(plain), 0.08)
        self.assertLess(abs(np.mean(real)), 0.03)

    def test_false_alarms_are_rare(self):
        p = [t.test(world(0, seed=s), 1)["p"] for s in range(40)]
        self.assertLess(np.mean(np.array(p) < 0.05), 0.16)

    def test_unseen_samples_do_not_count(self):
        contact = np.array([1.0, np.nan, 0, 0])
        blocks = {("a", 4, 1): (contact, np.array([1.0, 1, 0, 0]), np.zeros(4)),
                  ("b", 4, 1): (np.zeros(4), np.zeros(4), np.zeros(4))}
        got = t.test(blocks, 1)
        self.assertEqual((got["cats_calling"], got["call_samples"], got["calls_in_contact"]), (1, 1, 1))
        self.assertAlmostEqual(got["excess"], 1 - 1 / 3)
        self.assertAlmostEqual(got["contact_share_of_these_cats"], 1 / 3)


if __name__ == "__main__":
    unittest.main()
