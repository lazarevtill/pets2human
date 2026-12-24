import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import dog_vocal_showing_accuracy as t


def world(gain=0.0, skilled=0.0, dogs=20, seed=0):
    """Silent showings hit the target with chance 0.35, vocal ones with `gain` more. `skilled` lets dogs that vocalise
    more point better in every way."""
    rng, n = np.random.default_rng(seed), 16
    loud = rng.uniform(size=dogs)
    dog, target = np.repeat(np.arange(dogs), n), np.repeat(rng.integers(0, 4, dogs * n // 2), 2)
    vocal, silent = np.zeros((dogs * n, 4, 4)), np.zeros((dogs * n, 4, 4))
    for i, k in enumerate(dog):
        for made, hit, mean in ((vocal, 0.35 + gain, 1.5 * loud[k]), (silent, 0.35, 10)):
            p = np.full(4, (1 - hit - skilled * loud[k]) / 3)
            p[target[i]] = hit + skilled * loud[k]
            for w in range(4):
                made[i, w] = rng.multinomial(rng.poisson(mean), p)
    return {"dog": dog, "target": target, "choice": target, "vocal": vocal, "silent": silent}


class ShowingTest(unittest.TestCase):
    def test_finds_a_real_difference_in_both_directions(self):
        self.assertTrue(t.verdict(t.summary(t.per_dog(d := world(0.25), d["target"]))).startswith("supported"))
        self.assertTrue(t.verdict(t.summary(t.per_dog(d := world(-0.25), d["target"]))).startswith("contradicted"))

    def test_dogs_that_vocalise_and_point_well_do_not_count(self):
        runs = [t.per_dog(d := world(skilled=0.4, seed=s), d["target"]).mean() for s in range(15)]
        self.assertLess(abs(np.mean(runs)), 0.03)

    def test_by_hand(self):
        d = {"dog": np.array([1, 1, 2]), "trial": np.array([0, 1, 2]), "target": np.zeros(3, int), "vocal": np.zeros((3, 4, 4)), "silent": np.zeros((3, 4, 4))}
        d["vocal"][0, 0], d["silent"][0, 0] = [1, 1, 0, 0], [1, 0, 0, 3]   # 1/2 against 1/4, weight 2*4/6
        d["vocal"][1, 2], d["silent"][1, 2] = [0, 1, 0, 0], [0, 1, 0, 0]   # 0 against 0, weight 1/2
        d["vocal"][2, 1] = [1, 0, 0, 0]                                    # no silent showing: left out
        got = t.per_dog(d, np.array([0, 0, 0]))
        np.testing.assert_allclose(got, [0.25 * (8 / 6) / (8 / 6 + 1 / 2)])
        np.testing.assert_allclose(t.per_dog_by_trial(d, d["target"]), [(0.25 + 0) / 2])
        self.assertEqual(t.used(d), {"dogs": 1, "trials": 2, "cells": 2, "cells_per_dog": [2]})

    def test_a_fetched_trial_goes_out_with_both_phases(self):
        d = {"trial": np.array([4, 4, 5, 5]), "fetched": np.array([True, False, False, False])}
        np.testing.assert_array_equal(t.trials_without(d, "fetched"), [False, False, True, True])

    def test_owner_success_by_hand(self):
        d = {"dog": np.array([1] * 4), "setting": np.zeros(4, int), "target": np.zeros(4, int),
             "choice": np.array([0, 1, 0, 1]), "bouts": np.array([2.0, 0, 1, 0])}
        np.testing.assert_allclose(t.owner_success(d), [1])


if __name__ == "__main__":
    unittest.main()
