import unittest

try:
    import numpy as np
    from experiments import s180_growl_avoidance as a
except ModuleNotFoundError as exc:
    if exc.name not in ("numpy", "scipy"):
        raise
    raise unittest.SkipTest("requires numpy and scipy for the growl avoidance study") from exc

GROUPS = np.array(["m"] * 15 + ["f"] * 18 + ["g"] * 23)


def fake_sheets():
    """Two mixed-pairing dogs. Dog A: 2 growls toward a man, then 1 toward a woman; dog B the reverse order."""
    growls = [  # sound, dF, dog, name, encounter, stranger sex, avoid
        ("a1", 1000.0, "A", "Rex", 1.0, 1.0, -0.5), ("a2", 1100.0, "A", "Rex", 1.0, 1.0, -0.5),
        ("a3", 1300.0, "A", "Rex", 2.0, 2.0, 0.7),
        ("b1", 1200.0, "B", "Ace", 1.0, 2.0, 0.1),
        ("b2", 900.0, "B", "Ace", 2.0, 1.0, 1.2), ("b3", 1000.0, "B", "Ace", 2.0, 1.0, 1.2)]
    acoust = [list(a.HEADER)] + [[s, 100.0, f, 1.0, d, 20.0, "g", t, 1.0, x, 1.0] for s, f, d, _, t, x, _ in growls]
    head = a.DATA_COLS + ["test"]
    data = [head]
    for (s1, _, _, n1, t1, x1, v1), (s2, _, _, n2, t2, x2, v2) in zip(growls, growls[1:] + growls[:1]):
        row = dict(sound1=s1, name1=n1, trial1=t1, s_gender1=x1, sound2=s2, name2=n2, trial2=t2, s_gender2=x2, test="b")
        for b in a.BEH:
            row[f"{b}_1"], row[f"{b}_2"] = (v1, v2) if b == "avoid" else (0.0, 0.0)
        data.append([row[c] for c in head])
    return {"acoust": acoust, "data": data}


def load_fake(sheets):
    return a.load(sheets, growls=6, dogs=2, groups={"g": 2})


class Estimator(unittest.TestCase):
    def test_planted_link_is_recovered_with_its_sign(self):
        rng = np.random.default_rng(1)
        x = rng.normal(size=56)
        for sign in (1, -1):
            y = sign * x + 0.8 * rng.normal(size=56)
            r = a.test(x, y, GROUPS, draws=2000, boot=1000)
            self.assertEqual(a.verdict(r["p_perm"], r["ci95"]), "link")
            self.assertEqual(np.sign(r["rho"]), sign)

    def test_planned_strength_of_about_0_6_is_recovered_with_its_sign(self):
        # Added after the independent check: the frozen plan named about 0.6; the test above plants about 0.78.
        rng = np.random.default_rng(5)
        x = rng.normal(size=56)
        for sign in (1, -1):
            y = sign * x + (4 / 3) * rng.normal(size=56)  # population correlation 0.6
            r = a.test(x, y, GROUPS, draws=2000, boot=1000)
            self.assertEqual(a.verdict(r["p_perm"], r["ci95"]), "link")
            self.assertEqual(np.sign(r["rho"]), sign)

    def test_independent_values_on_many_dogs_bound_the_link(self):
        rng = np.random.default_rng(2)
        groups = np.repeat(["m", "f", "g"], 500)
        r = a.test(rng.normal(size=1500), rng.normal(size=1500), groups, draws=500, boot=500)
        self.assertEqual(a.verdict(r["p_perm"], r["ci95"]), "no link of |rho| >= 0.4")

    def test_rho_matches_pearson_of_ranks_and_handles_ties(self):
        x, y = np.array([1.0, 2.0, 2.0, 5.0]), np.array([3.0, 1.0, 4.0, 4.0])
        rx, ry = np.array([1, 2.5, 2.5, 4]), np.array([2, 1, 3.5, 3.5])
        self.assertAlmostEqual(float(a.rho(x, y)), float(np.corrcoef(rx, ry)[0, 1]))

    def test_within_group_stat_equals_pooled_for_one_group(self):
        rng = np.random.default_rng(3)
        x, y, g = rng.normal(size=20), rng.normal(size=20), np.array(["g"] * 20)
        self.assertAlmostEqual(float(a.within(x, y, g)), float(a.pooled(x, y, g)))

    def test_resampling_keeps_each_column_in_its_group(self):
        idx = a.resample(GROUPS, np.random.default_rng(4), 50, True)
        self.assertTrue(np.all(GROUPS[idx] == GROUPS))
        perm = a.resample(GROUPS, np.random.default_rng(4), 50, False)
        self.assertTrue(np.all(np.sort(perm, axis=1) == np.arange(56)))

    def test_pearson_matches_numpy(self):
        rng = np.random.default_rng(6)
        x, y = rng.normal(size=30), rng.normal(size=30)
        self.assertAlmostEqual(float(a.pearson(x, y, None)), float(np.corrcoef(x, y)[0, 1]))

    def test_holm(self):
        self.assertEqual(a.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])


class Loader(unittest.TestCase):
    def test_fake_workbook_gives_encounter_two_minus_one(self):
        dogs = load_fake(fake_sheets())
        d = a.diffs(dogs)
        self.assertEqual(sorted(d["avoid"].round(6).tolist()), [1.1, 1.2])
        self.assertEqual(sorted(d["dF"].tolist()), [-250.0, 250.0])

    def test_stops_when_a_score_varies_within_an_encounter(self):
        s = fake_sheets()
        s["data"][2][s["data"][0].index("avoid_1")] = 9.0  # a2's score, encounter 1 of dog A
        s["data"][1][s["data"][0].index("avoid_2")] = 9.0  # the same growl in its other row
        with self.assertRaisesRegex(ValueError, "scores or stranger vary"):
            load_fake(s)

    def test_stops_when_a_growl_has_two_scores(self):
        s = fake_sheets()
        s["data"][1][s["data"][0].index("avoid_2")] = 9.0
        with self.assertRaisesRegex(ValueError, "differs between data rows"):
            load_fake(s)

    def test_stops_when_trial_disagrees_with_acoust(self):
        s = fake_sheets()
        for r in s["data"][1:]:
            for k in "12":
                if r[s["data"][0].index(f"sound{k}")] == "a3":
                    r[s["data"][0].index(f"trial{k}")] = 1.0
        with self.assertRaisesRegex(ValueError, "trial or stranger sex"):
            load_fake(s)


class EncounterSignal(unittest.TestCase):
    def test_ratio_is_near_one_without_an_encounter_effect(self):
        rng = np.random.default_rng(5)
        dogs = [{"group": "g", 1: {"dF": list(rng.normal(size=2))}, 2: {"dF": list(rng.normal(size=2))}}
                for _ in range(3000)]
        r = a.variance_ratio(dogs, "dF")
        self.assertLess(abs(r["ratio"] - 1), 0.1)
        self.assertLess(r["ci95"][0], 1)


if __name__ == "__main__":
    unittest.main()
