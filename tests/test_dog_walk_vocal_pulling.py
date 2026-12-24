import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import dog_walk_vocal_pulling as t


def world(pull=0.0, trait=0.0, drift=0.0, dogs=60, seed=0):
    """`pull` adds pulls on vocal walks; `trait` makes vocal dogs pull more on every walk; `drift` lets both fall."""
    rng, out = np.random.default_rng(seed), {}
    for d in range(dogs):
        n, loud = rng.integers(4, 14), rng.uniform()
        fall = drift * np.linspace(1, -1, n)
        vocal = (rng.uniform(size=n) < np.clip(0.15 + 0.5 * loud + 0.3 * fall, 0, 1)).astype(float)
        pulls = rng.poisson(np.exp(1.5 + trait * loud + pull * vocal + 0.5 * fall)).astype(float)
        out[d, "a"] = {"vocal": vocal, "pulls": pulls}
    return out


class WalkTest(unittest.TestCase):
    def test_finds_a_real_link_in_both_directions(self):
        self.assertTrue(t.verdict(t.summary(t.per_dog(world(0.6), "pulls"))).startswith("supported"))
        self.assertTrue(t.verdict(t.summary(t.per_dog(world(-0.6), "pulls"))).startswith("contradicted"))

    def test_differences_between_dogs_do_not_count(self):
        self.assertLess(abs(np.mean([t.per_dog(world(trait=2, seed=s), "pulls").mean() for s in range(15)])), 0.02)

    def test_neighbours_remove_a_drift(self):
        plain = np.mean([t.per_dog(world(drift=1, seed=s), "pulls").mean() for s in range(15)])
        near = np.mean([t.neighbours(world(drift=1, seed=s), "pulls").mean() for s in range(15)])
        self.assertGreater(plain, 0.04)
        self.assertLess(abs(near), 0.2)  # pulls, against a mean of about five

    def test_by_hand(self):
        s = {("d", "a"): {"vocal": np.array([0, 1, 0, 0.0]), "pulls": np.array([1, 3, 5, 3.0])},
             ("d", "b"): {"vocal": np.array([1, 1.0]), "pulls": np.array([9, 0.0])},
             ("e", "a"): {"vocal": np.array([1, 0.0]), "pulls": np.array([2, 2.0])}}
        np.testing.assert_allclose(t.per_dog(s, "pulls"), [(1 + 0 + 0.5) / 3 - 0.5])
        np.testing.assert_allclose(t.neighbours(s, "pulls"), [0])


if __name__ == "__main__":
    unittest.main()
