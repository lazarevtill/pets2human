import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import kitten_voice_across_ages as t

t.DRAWS = 400


def world(voice=0.0, litter=0.0, session=0.0, seed=0, litters=11, size=3):
    """`voice` stays with the kitten from one age to the next, `litter` is shared by littermates, `session` belongs to
    one recording only."""
    rng, data, m = np.random.default_rng(seed), {}, len(t.MEASURES)
    for g in range(litters):
        shared = litter * rng.normal(size=m)
        for k in range(size):
            own = voice * rng.normal(size=m)
            for w in (3, 6):
                centre = shared + own + session * rng.normal(size=m) + (w == 6) * 3
                data[f"{g}_{k}", w] = (str(g), "ab"[k % 2], centre + rng.normal(size=(30, m)), False)
    return data


def run(data, a=3, b=6, **k):
    _, litters, _, x, y = t.table(data, age3=a, age6=b, **k)
    same = litters[:, None] == litters
    return t.compare(x, y, litters, same & ~np.eye(len(litters), dtype=bool), litters)


class VoiceTest(unittest.TestCase):
    def test_a_lasting_voice_is_found(self):
        self.assertTrue(t.verdict(run(world(voice=1, session=0.5))).startswith("supported"))

    def test_litter_and_recording_do_not_count_as_voice(self):
        shares = [run(world(litter=2, session=1, seed=s))["share"] for s in range(12)]
        self.assertLess(abs(np.mean(shares) - 0.5), 0.05)

    def test_one_recording_alone_looks_like_a_voice(self):
        d = world(session=1)
        self.assertGreater(run(d, 3, 3, pick3=slice(0, None, 2), pick6=slice(1, None, 2))["share"], 0.9)

    def test_other_scalings_find_the_same_voice(self):
        for how in ("one spread", "ranks"):
            self.assertGreater(run(world(voice=1, session=0.5), scaling=how)["share"], 0.7)
        np.testing.assert_array_equal(t.ranks(np.array([[3.0], [1], [2]])), [[2], [0], [1]])

    def test_by_hand(self):
        dist = np.array([[1.0, 2, 9], [0.5, 3, 9], [9, 9, 9]])
        rivals = np.array([[0, 1, 0], [1, 0, 0], [0, 0, 0]], bool)
        got = t.picked(dist, rivals)  # kitten 0: 1 < 2 yes, 1 < 0.5 no; kitten 1: 3 < 0.5 no, 3 < 2 no
        np.testing.assert_allclose(got[:2], [0.5, 0])
        self.assertTrue(np.isnan(got[2]))

    def test_shuffle_stays_inside_groups(self):
        g = np.array([0, 0, 1, 1, 1])
        np.testing.assert_array_equal(g[t.shuffle(np.random.default_rng(1), g)], g)


if __name__ == "__main__":
    unittest.main()
