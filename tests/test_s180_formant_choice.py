"""Synthetic checks for experiments/s180_formant_choice.py. No real data."""

import json
import unittest

import numpy as np

from experiments import s180_formant_choice as f

HEAD = ["ID", "start_side", "sound1", "sound2", "chosen_side", "name1", "trial1", "s_gender1", "name2", "trial2",
        "s_gender2", "test", "blt", "correct", "t_ch", "p_pref", "f_pref", "cl_1", "pitchm_1", "dF_1", "cl_2",
        "pitchm_2", "dF_2"]
AHEAD = ["sound", "pitchm", "dF", "cl", "dog", "w", "g", "t", "s", "g", "id"]
OTHER = {"left": "right", "right": "left"}


def sheets(q_low_df=0.8, q_heavy=0.8, dogs=8, listeners=40, seed=1):
    """Each dog has two growls per test; every listener hears all four cross-test pairs of every dog."""
    rng = np.random.default_rng(seed)
    acoust, growls = [AHEAD], {}
    for d in range(dogs):
        for t in (1, 2):
            for j in range(2):
                s = f"s{d}-{t}-{j}"
                growls[s] = {"dF": 900 + 400 * rng.random(), "pitchm": 200 + 100 * rng.random(),
                             "cl": 1 + rng.random(), "dog": f"dog{d}", "w": 10.0 + d, "t": float(t)}
                g = growls[s]
                acoust.append([s, g["pitchm"], g["dF"], g["cl"], g["dog"], g["w"], 1.0, g["t"], 1.0, 1.0, 1.0])
    data = [HEAD]

    def row(lis, s1, s2, chosen, test, blt=None):
        g1, g2 = growls[s1], growls[s2]
        start = rng.choice(["left", "right"])
        side = start if chosen == 1 else OTHER[start]
        gc, go = (g1, g2) if chosen == 1 else (g2, g1)
        same = test == "t"
        if blt is None and not same:
            blt = start if g1["w"] > g2["w"] else OTHER[start]
        sex = (1.0, 2.0) if g1["dog"] in ("dog0", "dog1", "dog2") else (1.0, 1.0)
        data.append([float(lis), start, s1, s2, side, g1["dog"], g1["t"], sex[0], g2["dog"], g2["t"], sex[1], test,
                     blt, None if same else float(side == blt), gc["t"] if same else None,
                     "lo" if gc["pitchm"] < go["pitchm"] else "hi", "lo" if gc["dF"] < go["dF"] else "hi",
                     g1["cl"], g1["pitchm"], g1["dF"], g2["cl"], g2["pitchm"], g2["dF"]])

    for lis in range(listeners):
        for d in range(dogs):
            for a in range(2):
                for c in range(2):
                    s1, s2 = f"s{d}-1-{a}", f"s{d}-2-{c}"
                    if rng.random() < 0.5:
                        s1, s2 = s2, s1
                    low = 1 if growls[s1]["dF"] < growls[s2]["dF"] else 2
                    row(lis, s1, s2, low if rng.random() < q_low_df else 3 - low, "t")
            e = (d + 1 + lis % (dogs - 1)) % dogs
            s1, s2 = f"s{d}-1-0", f"s{e}-2-0"
            heavy = 1 if growls[s1]["w"] > growls[s2]["w"] else 2
            row(lis, s1, s2, heavy if rng.random() < q_heavy else 3 - heavy, "b")
    return {"data": data, "acoust": acoust}


def run(s, **kw):
    return f.analyse(s, expect=None, draws=400, flips=2000, **kw)


class Synthetic(unittest.TestCase):
    def test_recovers_lower_dF_preference(self):
        out = run(sheets(0.8))
        p = out["primary_lower_dF_within_dog"]
        self.assertAlmostEqual(p["value"], 0.8, delta=0.05)
        self.assertEqual(p["verdict"], "supported")
        self.assertEqual((p["dogs"], p["answers"]), (8, 8 * 4 * 40))
        self.assertTrue(out["checks"]["control_a_heavier_dog"]["passes"])
        self.assertTrue(all(v == 0 for k, v in out["audit"].items() if not k.endswith("_empty")))
        self.assertEqual(len(out["per_dog"]["sorted_shares"]), 8)
        self.assertEqual(out["secondaries"]["f1_mixed_dogs"]["dogs"], 3)

    def test_reverse_preference_is_contradicted(self):
        p = run(sheets(0.2))["primary_lower_dF_within_dog"]
        self.assertLess(p["value"], 0.3)
        self.assertTrue(p["verdict"].startswith("contradicted") and "reverse" in p["verdict"])

    def test_wrong_f_pref_stops_before_any_share(self):
        s = sheets()
        i = s["data"][0].index("f_pref")
        s["data"][5][i] = "hi" if s["data"][5][i] == "lo" else "lo"
        with self.assertRaises(SystemExit) as e:
            run(s)
        msg = json.loads(str(e.exception.code))
        self.assertEqual(msg["audit"]["f_pref_disagree"], 1)
        self.assertNotIn("value", str(e.exception.code))

    def test_plan_counts_are_enforced(self):
        with self.assertRaises(SystemExit):
            f.analyse(sheets(), draws=10, flips=10)

    def test_verdict_rule(self):
        self.assertEqual(f.verdict([0.51, 0.6], 0.01), "supported")
        self.assertEqual(f.verdict([0.51, 0.6], 0.06), "inconclusive")
        self.assertEqual(f.verdict([0.47, 0.52], 0.5), "contradicted (interval inside 0.466 to 0.534)")
        self.assertIn("reverse", f.verdict([0.40, 0.49], 0.01))
        self.assertEqual(f.verdict([0.44, 0.52], 0.2), "inconclusive")

    def test_sign_flip_and_holm(self):
        self.assertLess(f.sign_flip([0.1] * 8, 0.0, draws=20000), 0.02)  # exact: 2 / 256
        self.assertGreater(f.sign_flip([0.1, -0.1] * 4, 0.0, draws=2000), 0.99)
        self.assertEqual(f.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])

    def test_dog_without_answers_is_dropped(self):
        N = np.array([[2.0, 0.0], [0.0, 4.0]])
        Y = np.array([[2.0, 0.0], [0.0, 1.0]])
        lw = np.array([[1.0, 0.0], [1.0, 1.0]])  # first draw loses dog 2's only listener
        np.testing.assert_allclose(f.level(lw, np.ones((2, 2)), [(N, Y)], "share"), [1.0, 0.625])

    def test_spearman_permutation(self):
        rho, p = f.spearman_perm(np.arange(12.0), np.arange(12.0), draws=2000)
        self.assertAlmostEqual(rho, 1.0)
        self.assertLess(p, 0.01)


if __name__ == "__main__":
    unittest.main()
