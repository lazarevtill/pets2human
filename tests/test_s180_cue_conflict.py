"""Synthetic checks for experiments/s180_cue_conflict.py. No real data."""

import unittest

try:
    import numpy as np
    import scipy  # noqa: F401
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy", "scipy"}:
        raise
    raise unittest.SkipTest("needs numpy and scipy") from exc

from experiments import s180_cue_conflict as f

try:
    import pandas  # noqa: F401

    from experiments import s180_cue_conflict_check as chk
except ModuleNotFoundError as exc:
    if exc.name != "pandas":
        raise
    chk = None

HEAD = ["ID", "test", "name1", "name2", "sound1", "sound2", "size1", "size2", "start_side", "chosen_side", "blt",
        "correct", "p_pref", "f_pref", "cl_1", "pitchm_1", "dF_1", "cl_2", "pitchm_2", "dF_2"]
AHEAD = ["sound", "pitchm", "dF", "cl", "dog", "w"]
OTHER = {"left": "right", "right": "left"}


def sheets(rule, dogs=10, listeners=30, trials=12, seed=3):
    """Two-dog trials; dF and pitch fall with weight plus noise, so some pairs conflict. rule(g1, g2) -> 1 or 2."""
    rng = np.random.default_rng(seed)
    acoust, growls = [AHEAD], {}
    for d in range(dogs):
        w = 10.0 + 3 * d if d != dogs - 1 else 10.0 + 3 * (d - 1)  # the last two dogs tie in weight
        for j in range(3):
            g = {"dF": 1400 - 12 * w + 60 * rng.normal(), "pitchm": 300 - 4 * w + 40 * rng.normal(),
                 "cl": 1 + rng.random(), "dog": f"dog{d}", "w": w}
            growls[f"s{d}-{j}"] = g
            acoust.append([f"s{d}-{j}", g["pitchm"], g["dF"], g["cl"], g["dog"], w])
    data = [HEAD]
    for lis in range(listeners):
        for _ in range(trials):
            a, c = rng.choice(dogs, 2, replace=False)
            s1, s2 = f"s{a}-{rng.integers(3)}", f"s{c}-{rng.integers(3)}"
            g1, g2 = growls[s1], growls[s2]
            start = str(rng.choice(["left", "right"]))
            pick = rule(g1, g2)
            side = start if pick == 1 else OTHER[start]
            blt = start if g1["w"] > g2["w"] else OTHER[start]
            gc, go = (g1, g2) if pick == 1 else (g2, g1)
            data.append([float(lis), "b", g1["dog"], g2["dog"], s1, s2, g1["w"], g2["w"], start, side, blt,
                         float(side == blt), "lo" if gc["pitchm"] < go["pitchm"] else "hi",
                         "lo" if gc["dF"] < go["dF"] else "hi", g1["cl"], g1["pitchm"], g1["dF"],
                         g2["cl"], g2["pitchm"], g2["dF"]])
    return {"data": data, "acoust": acoust}


def lower_of(c, q=0.9, seed=5):
    """Pick the growl with the lower c with probability q (some noise keeps pair shares unequal)."""
    rng = np.random.default_rng(seed)
    return lambda g1, g2: (1 if g1[c] < g2[c] else 2) if rng.random() < q else (2 if g1[c] < g2[c] else 1)


def run(s):
    return f.analyse(s, expect=None, pooled=None, draws=200)


class Synthetic(unittest.TestCase):
    def test_dF_follower(self):
        out = run(sheets(lower_of("dF")))
        self.assertGreater(out["primary_lower_dF_in_conflict"]["value"], 0.8)
        self.assertEqual(out["primary_lower_dF_in_conflict"]["verdict"], "dF outweighs pitch")
        self.assertTrue(out["positive_controls"]["a_heavier_dog"]["passes"])
        self.assertGreater(out["counts"]["tie_conflict"] + out["counts"]["tie_agree"], 0)

    def test_pitch_follower(self):
        out = run(sheets(lower_of("pitchm")))
        self.assertLess(out["primary_lower_dF_in_conflict"]["value"], 0.2)
        self.assertEqual(out["primary_lower_dF_in_conflict"]["verdict"], "pitch outweighs dF")
        # pitch only: the four cue-balanced cells are about 0.9, 0.9, 0.1, 0.1
        self.assertAlmostEqual(out["secondaries"]["s5_cue_balanced_lower_dF"]["value"], 0.5, delta=0.06)

    def test_audit_stops_before_shares(self):
        s = sheets(lower_of("dF"))
        i = HEAD.index("f_pref")
        s["data"][5][i] = "hi" if s["data"][5][i] == "lo" else "lo"
        with self.assertRaises(SystemExit) as cm:
            run(s)
        self.assertIn("choice mapping disagrees", str(cm.exception))
        self.assertNotIn("primary", str(cm.exception))

    def test_pairs_weigh_equally(self):
        D = f.Design(["a", "a", "a", "b"], ["c", "c", "c", "c"], [1, 2, 3, 1])
        y = np.array([1.0, 1.0, 1.0, 0.0])
        lw, dw = np.ones((5, D.n_lis)), np.ones((5, D.n_dogs))
        v, p, _, x = D.estimate(y, np.ones(4, bool), lw, dw)
        self.assertEqual(v, 0.5)  # pooled answers would give 0.75
        self.assertTrue(np.allclose(x, 0.5))
        rho, _, xr = D.spearman(y, np.ones(4, bool), np.array([3.0, 3.0, 3.0, 1.0]), lw, dw)
        self.assertTrue(np.allclose(xr, rho))

    @unittest.skipIf(chk is None, "needs pandas")
    def test_second_route_matches(self):
        s = sheets(lower_of("pitchm", q=0.7))
        a, b = run(s), chk.analyse(s, draws=200)
        self.assertEqual(a["primary_lower_dF_in_conflict"]["value"], b["primary"]["value"])
        self.assertEqual(a["secondaries"]["s1_heavier_when_its_pitch_higher"]["value"],
                         b["s1_heavier_when_its_pitch_higher"]["value"])
        self.assertEqual(a["checks"]["leave_one_dog_out"], b["leave_one_dog_out"])

    def test_rule_and_holm(self):
        self.assertEqual(f.verdict([0.51, 0.6]), "dF outweighs pitch")
        self.assertEqual(f.verdict([0.46, 0.49]), "pitch outweighs dF")
        self.assertEqual(f.verdict([0.46, 0.54]), "neither outweighs the other")
        self.assertEqual(f.verdict([0.44, 0.54]), "inconclusive")
        self.assertEqual(f.holm([0.01, 0.04, 0.03]), [0.03, 0.06, 0.06])


if __name__ == "__main__":
    unittest.main()
