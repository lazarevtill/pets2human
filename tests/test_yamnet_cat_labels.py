import unittest

try:
    import numpy as np
    from experiments import yamnet_cat_labels as y
except ModuleNotFoundError:
    np = None


@unittest.skipIf(np is None, "needs numpy")
class YamnetCatLabels(unittest.TestCase):
    def test_description_rule_takes_one_mapped_call_type(self):
        self.assertEqual(y.label("My cat MEOWING at the door"), "Meow")
        self.assertEqual(y.label("Purrrrr on my lap"), "Purr")
        self.assertEqual(y.label("hissed and spitting at the dog"), "Hiss")
        self.assertEqual(y.label("yowling at night"), "Caterwaul")
        self.assertIsNone(y.label("purring, then a meow"))  # two mapped types
        self.assertIsNone(y.label("meowing and growling"))  # an unmapped call type
        self.assertIsNone(y.label("his cat in the garden"))  # 'his' is not a hiss
        self.assertIsNone(y.label("purrfect"))
        self.assertIsNone(y.label(None))

    def test_windows_cover_the_clip(self):
        for n, expected in [(1000, 1), (15600, 1), (15601, 2), (15600 + 7680, 2), (15600 + 7681, 3)]:
            w = y.windows(np.ones(n))
            self.assertEqual(len(w), expected)
            self.assertEqual(w.shape[1], y.WIN)
        x = np.arange(15601, dtype=np.float32)
        w = y.windows(x)
        self.assertEqual(w[1][15600 - 7680], 15600)  # last sample lies in the second window
        self.assertEqual(w[1][-1], 0)  # padded with zeros

    def test_prediction_uses_qualifying_windows_only(self):
        s = np.zeros((4, 5))
        s[0, 0] = .5  # Meow in one window
        s[1:, 1] = .09  # Purr below the threshold in three
        s[:, 4] = .9  # generic Cat never decides
        self.assertEqual(y.predict(s), "Meow")
        self.assertEqual(y.predict(s, thr=.6), "none")
        s[1:, 1] = .3
        self.assertEqual(y.predict(s), "Purr")  # mean .225 against .125
        s[0, 0] = .99
        self.assertEqual(y.predict(s, rule="vote"), "Purr")  # three windows against one
        self.assertEqual(y.predict(s), "Meow")  # mean .2475 against .225

    def test_kappa_matches_hand_calculation(self):
        self.assertAlmostEqual(y.kappa("aabb", "abbb"), .5)  # po .75, pe .5
        self.assertAlmostEqual(y.kappa("ab", "ab"), 1)
        self.assertTrue(np.isnan(y.kappa("aa", "aa")))
        self.assertAlmostEqual(y.kappa(["Meow", "Purr"], ["none", "Purr"]), 1 / 3)

    def test_bootstrap_and_verdict(self):
        human = ["Meow"] * 15 + ["Purr"] * 10
        groups = list(range(25))
        lo_hi, undefined = y.bootstrap(groups, human, human, y.kappa, n=200)
        self.assertEqual((lo_hi, undefined), ([1.0, 1.0], 0))
        s = y.summary(human, ["Meow"] * 25, groups)
        self.assertEqual(s["kappa"], 0)
        self.assertEqual(s["majority_baseline"]["accuracy"], .6)
        self.assertEqual(s["confusion"]["Purr"]["Meow"], 10)
        self.assertEqual(y.verdict(s), "contradicted (falsifier met)")
        self.assertEqual(y.verdict(y.summary(human, human, groups)), "supported within scope")
        self.assertEqual(y.verdict(y.summary(human[:10], human[:10], groups[:10])),
                         "inconclusive: too few items or observers")
        self.assertEqual(y.bootstrap(groups, ["Meow"] * 25, ["Meow"] * 25, y.kappa, n=20), (None, 20))


if __name__ == "__main__":
    unittest.main()
