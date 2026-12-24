import unittest

try:
    import numpy as np
    from experiments import yamnet_inat_dog_specificity as y
except ModuleNotFoundError:
    np = None


def row(sound, obs, sha, who):
    return {"sound_id": str(sound), "observation_id": str(obs), "sha256": sha, "observer_login": who}


@unittest.skipIf(np is None, "needs numpy")
class YamnetInatDogSpecificity(unittest.TestCase):
    def test_dedup_keeps_lowest_observation_and_drops_cross_species(self):
        kept, counts = y.dedup({
            "dog": [row(5, 20, "a", "u1"), row(6, 10, "a", "u2"), row(7, 30, "b", "u1"), row(8, 40, "x", "u3")],
            "cat": [row(9, 50, "x", "u4"), row(10, 60, "c", "u4")]})
        self.assertEqual([(r["sound_id"], r["observer_login"]) for r in kept["dog"]], [("6", "u2"), ("7", "u1")])
        self.assertEqual([r["sound_id"] for r in kept["cat"]], ["10"])
        self.assertEqual(counts["dog"]["repeated_files_dropped"], 1)
        self.assertEqual(counts["dog"]["in_both_species_dropped"], 1)
        self.assertEqual(counts["dog"]["eligible_accounts"], 2)

    def test_draw_caps_each_account_and_is_seeded(self):
        rows = [row(i, i, str(i), "a") for i in range(7)] + [row(10 + i, 10 + i, f"b{i}", "b") for i in range(2)]
        got = y.draw(rows)
        self.assertEqual(len(got), 7)
        self.assertEqual(sum(int(i) >= 10 for i in got), 2)
        self.assertEqual(got, y.draw(rows))

    def test_rate_is_observer_weighted_and_pooled(self):
        r = y.rate(["a", "a", "b", "b", "b"], [1, 0, 0, 0, 1], n=200)
        self.assertAlmostEqual(r["observer_weighted"], round((1 / 2 + 1 / 3) / 2, 4))
        self.assertAlmostEqual(r["pooled"], 0.4)
        self.assertEqual((r["accounts"], r["files"], r["hits"]), (2, 5, 2))
        self.assertTrue(0 <= r["ci95"][0] <= r["ci95"][1] <= 1)
        w = y.rate(["a", "b"], [1, 3], [4, 4], n=50)  # window rate: 1 of 4 and 3 of 4
        self.assertEqual((w["observer_weighted"], w["pooled"], w["trials"]), (0.5, 0.5, 8))

    def test_joint_auroc_and_difference(self):
        r = y.joint(["a", "b"], [0, 0], [.1, .5], ["b", "c"], [1, 1], [.5, .9], n=100)
        self.assertAlmostEqual(r["auroc_cat_vs_dog"], (0.5 + 1 + 1 + 1) / 4)  # one tie counts one half
        self.assertEqual((r["accounts_in_union"], r["accounts_with_both"], r["cat_minus_dog"]), (3, 1, 1.0))
        self.assertTrue(r["auroc_ci95"][0] <= r["auroc_ci95"][1] <= 1)

    def test_features_and_verdict(self):
        s = np.zeros((4, len(y.ROWS)))
        s[0, 0] = .3  # one Meow window
        s[1, 2] = .2  # one Hiss window: mean Meow .15 beats Hiss .1
        s[2, 10] = .4  # Whimper (dog)
        f = y.features(s)
        self.assertEqual((f["name"], f["hit"], f["window_hits"], f["windows"]), ("Meow", True, 1, 4))
        self.assertEqual((f["dog_heard"], f["dog_classes"][-1], f["cat_generic"]), (True, True, False))
        self.assertEqual(y.features(np.zeros((2, len(y.ROWS))))["name"], "none")
        self.assertEqual(y.verdict({"accounts": 150, "ci95": [.02, .1]}), "specific within scope")
        self.assertEqual(y.verdict({"accounts": 150, "ci95": [.1, .2]}), "not specific (falsifier met)")
        self.assertEqual(y.verdict({"accounts": 150, "ci95": [.05, .11]}), "inconclusive")
        self.assertEqual(y.verdict({"accounts": 99, "ci95": [0, .01]}), "inconclusive: too few accounts")

    def test_likelihood_ratio(self):
        r = y.lr(.8, {"pooled": .1, "pooled_ci95": [0, .2]})
        self.assertEqual((r["lr_plus"], r["lr_plus_ci95"]), (8.0, [4.0, None]))


if __name__ == "__main__":
    unittest.main()
