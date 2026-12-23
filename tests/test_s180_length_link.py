"""Synthetic checks for the link between growl length and listeners' choices. No released data are used."""

import unittest

try:
    import numpy as np
    from experiments import s180_length_link as x
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy", "scipy"}:
        raise
    raise unittest.SkipTest("needs numpy and scipy") from exc

FAST = dict(draws=200, shuffles=999)


def answer(dog, woman_test, woman_first, pick_woman, w="w", m="m"):
    """One answer; the woman-directed growl is sound1 if it is played first."""
    one = dict(sound1=dog + w, sound2=dog + m, s_gender1=2.0, s_gender2=1.0, trial1=woman_test, trial2=3 - woman_test)
    if not woman_first:
        one = {k[:-1] + ("2" if k[-1] == "1" else "1"): v for k, v in one.items()}
    return dict(name1=dog, start_side="left", chosen_side="left" if pick_woman == woman_first else "right", **one)


class LengthLink(unittest.TestCase):
    def test_dog_table(self):
        sound = {"aw": dict(cl=2.0, pitchm=100, dF=900), "am": dict(cl=1.0, pitchm=200, dF=900)}
        rows = [answer("a", 1, k % 2 == 0, k < 3) for k in range(4)]
        d, = x.dogs(rows, sound, "s_gender", x.WOMAN)
        self.assertAlmostEqual(d["share"], .75)
        self.assertAlmostEqual(d["cl"], np.log(2))
        self.assertAlmostEqual(d["pitchm"], -np.log(2))
        self.assertEqual((d["dF"], d["first"], len(d["pairs"])), (0, 1, 1))
        with self.assertRaises(ValueError):
            x.dogs(rows + [answer("a", 2, True, True)], sound, "s_gender", x.WOMAN)

    def test_a_link_is_found_and_an_order_effect_alone_is_not(self):
        rng = np.random.default_rng(0)
        stratum = np.repeat([0, 1], 12)
        cue = rng.normal(size=24)
        found = x.link(.5 + .1 * cue + .01 * rng.normal(size=24), cue, stratum, **FAST)
        self.assertGreater(found["rho"], .9)
        self.assertEqual(x.verdict(found), "supported")
        order_only = x.link(stratum + .01 * rng.normal(size=24), stratum + .01 * rng.normal(size=24), stratum, **FAST)
        self.assertGreater(order_only["p"], .05)

    def test_a_reversed_link_is_contradicted(self):
        cue = np.arange(24.)
        out = x.link(-cue, cue, np.repeat([0, 1], 12), **FAST)
        self.assertEqual(x.verdict(out), "contradicted")
        self.assertEqual(x.verdict(dict(rho=.2, p=.4, ci95=[-.2, .5])), "inconclusive")

    def test_within_dogs_compares_the_longer_pairs(self):
        dog = dict(pairs=[(.1, .4), (.9, .8), (.5, .6), (-.3, .2)])
        out = x.within_dogs([dog, dog, dict(pairs=[(0, 1), (1, 0)])])
        self.assertEqual(out["dogs"], 2)
        self.assertAlmostEqual(out["mean"], .4)

    def test_holm(self):
        self.assertEqual(x.holm(dict(a=.01, b=.04, c=.03)), dict(a=.03, c=.06, b=.06))


if __name__ == "__main__":
    unittest.main()
