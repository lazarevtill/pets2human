"""Synthetic checks for pant profiles across two microphones. No recordings are used."""

import unittest

try:
    import numpy as np
    from experiments import s02_pant_identity_tracks as x
except ModuleNotFoundError:
    np = None


def made(seed, own, chain, dogs=8, events=12):
    """25 values per event and track: a dog's own pattern in both tracks, plus a pattern of that dog on that track only."""
    rng = np.random.default_rng(seed)
    dog = np.repeat(np.arange(dogs), 2 * events)
    first = np.tile(np.arange(2 * events) < events, dogs)
    voice, noise = own * rng.normal(size=(dogs, 25)), lambda: rng.normal(size=(len(dog), 25))
    vocal = {t: voice[dog] + chain * rng.normal(size=(dogs, 25))[dog] + noise() for t in x.TRACKS}
    return dict(vocal=vocal, background={t: noise() for t in x.TRACKS}), dog, first, [d // 2 for d in range(dogs)]


@unittest.skipIf(np is None, "needs experiments/d01/requirements.txt")
class PantIdentityTracks(unittest.TestCase):
    def test_a_pattern_of_the_dog_carries_over(self):
        out = x.scores(*made(0, own=1, chain=0), draws=500)
        self.assertEqual(out["verdict"], "supported")
        self.assertGreater(out["across"]["vocal"]["mean"], .9)
        self.assertEqual((out["pairs"], out["same_date_pairs"]), (28, 4))

    def test_a_pattern_of_the_recording_chain_does_not(self):
        out = x.scores(*made(1, own=0, chain=1), draws=500)
        self.assertGreater(out["within"]["vocal"]["mean"], .9)
        self.assertLess(out["across"]["vocal"]["mean"], .7)
        self.assertNotEqual(out["verdict"], "supported")
        self.assertGreater(out["within minus across"]["vocal"]["ci95"][0], 0)

    def test_eligibility_counts_first_and_later_sessions(self):
        rows = [(1, s, "a", False, None) for s in [2] * 5 + [3] * 4 + [4]] + [(2, 1, "a", False, None)] * 9
        dogs, kept, start, per = x.eligible(rows)
        self.assertEqual((dogs, len(kept), start[1], per), ([1], 10, 2, [[5, 5]]))

    def test_verdict(self):
        self.assertEqual([x.verdict([.01, .2], .04), x.verdict([.01, .2], .06), x.verdict([-.2, 0], .9)],
                         ["supported", "inconclusive", "contradicted"])


if __name__ == "__main__":
    unittest.main()
