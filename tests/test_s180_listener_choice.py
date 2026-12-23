import itertools
import unittest

try:
    import numpy as np
    import scipy  # noqa: F401
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy", "scipy"}:
        raise
    raise unittest.SkipTest("needs numpy and scipy") from exc

from experiments import s180_listener_choice as s

HEAD = ["ID", "start_side", "sound1", "sound2", "chosen_side", "name1", "trial1", "s_size1", "s_gender1",
        "name2", "trial2", "s_size2", "s_gender2", "test", "blt", "correct", "t_ch", "s_ch", "g_ch"]


def row(listener, dog, g1, g2, t1, z1, z2, pick_first, start="left", dog2=None, w=None):
    """One answer. Growl 1 (sound1) is played first on `start`; the listener picks it if pick_first."""
    other = "right" if start == "left" else "left"
    side = start if pick_first else other
    c = 1 if pick_first else 2
    if dog2 is None:
        g, t, z = (g1, g2)[c - 1], (t1, 3 - t1)[c - 1], (z1, z2)[c - 1]
        return [listener, start, f"{dog}-{t1}", f"{dog}-{3 - t1}", side, dog, t1, z1, g1,  # as the authors:
                dog, 3 - t1, z2, g2, "t", None, None, t, z if g1 == g2 else None, g if g1 != g2 else None]
    heavier_first = w[0] > w[1]
    blt = start if heavier_first else other
    return [listener, start, f"{dog}-1", f"{dog2}-1", side, dog, 1, 1, 1, dog2, 1, 1, 1, "b", blt,
            float(side == blt), None, None, None]


WEIGHTS = {"s0-1": 10.0, "s1-1": 20.0}  # acoust weights of the two-dog sounds: s1 is the heavier dog


def sheets(rows, weights=WEIGHTS):
    # Explicit map: weights given in set order depended on PYTHONHASHSEED and could flip the heavier dog.
    weight = {k: weights.get(k, 15.0) for k in sorted({x for r in rows for x in (r[2], r[3])})}
    return {"data": [HEAD] + rows, "acoust": [["sound", "w"]] + [[k, v] for k, v in weight.items()],
            "subject final": [["#"]] + [[x] for x in sorted({r[0] for r in rows})][:-1]}


def mixed(choose_woman):
    """4 mixed dogs: d0, d1 met the woman in test 1; d2, d3 the man. 5 listeners, both playback orders."""
    out = []
    for d, woman_test in (("d0", 1), ("d1", 1), ("d2", 2), ("d3", 2)):
        for listener in range(5):
            woman_played_first = listener % 2 == 0
            t1 = woman_test if woman_played_first else 3 - woman_test
            g1, g2 = (2.0, 1.0) if woman_played_first else (1.0, 2.0)
            pick_woman = choose_woman(d, listener)
            out.append(row(float(listener), d, g1, g2, t1, 1.0, 1.0, pick_woman == woman_played_first,
                           start="left" if listener < 3 else "right"))
    for listener in range(5):  # same-sex dogs; larger stranger (size 1) in test 1 for s0, s2, in test 2 for s1, s3
        for d in ("s0", "s2"):  # listeners pick the larger stranger's growl
            out.append(row(float(listener), d, 2.0, 2.0, 1, 1.0, 2.0, True))
        for d in ("s1", "s3"):  # listeners pick the smaller stranger's growl
            out.append(row(float(listener), d, 1.0, 1.0, 1, 2.0, 1.0, True))
    for listener in range(5):
        out.append(row(float(listener), "s0", None, None, None, None, None, listener < 4, dog2="s1",
                       w=(WEIGHTS["s0-1"], WEIGHTS["s1-1"])))
    return out


EXPECT = {"rows": 20, "dogs": 4, "listeners": 5, "woman_first": 2, "man_first": 2}


class SignFlip(unittest.TestCase):
    def test_matches_brute_force(self):
        rng = np.random.default_rng(0)
        for n in (1, 2, 5, 8):
            x = rng.normal(0.1, 1, n)
            sums = [abs(sum(e * v for e, v in zip(signs, x))) for signs in itertools.product((1, -1), repeat=n)]
            brute = np.mean([v >= abs(x.sum()) - 1e-12 for v in sums])
            self.assertAlmostEqual(s.sign_flip_p(x), brute)

    def test_zero_sum_is_one(self):
        self.assertEqual(s.sign_flip_p([0.2, -0.2]), 1.0)


class Estimator(unittest.TestCase):
    def test_strata_weigh_equally(self):
        N = np.ones((1, 4)) * 10
        Y = np.array([[10.0, 10.0, 0.0, 10.0]])
        stratum = np.array([1, 1, 0, 0])
        self.assertAlmostEqual(s.point(N, Y, stratum), 0.75)
        self.assertAlmostEqual(s.point(N, Y, stratum, drop=2), 1.0)
        self.assertAlmostEqual(s.point(N[:, 1:], Y[:, 1:], stratum[1:]), 0.75)  # a dog mean would give 2/3

    def test_decide(self):
        self.assertEqual(s.decide(0.01, [0.51, 0.56]), "supported")
        self.assertEqual(s.decide(0.01, [0.505, 0.53]), "supported, smaller than the published effect")
        self.assertEqual(s.decide(0.01, [0.44, 0.49]), "contradicted (reverse direction)")
        self.assertEqual(s.decide(0.4, [0.48, 0.52]), "contradicted")
        self.assertEqual(s.decide(0.4, [0.46, 0.56]), "inconclusive")


class EndToEnd(unittest.TestCase):
    def test_always_woman(self):
        out = s.analyse(sheets(mixed(lambda d, l: True)), expect=EXPECT)
        p = out["primary_woman_growl"]
        self.assertEqual(p["P"], 1.0)
        self.assertAlmostEqual(p["p_sign_flip_exact"], 2 / 16)
        self.assertEqual(p["verdict"], "inconclusive")
        self.assertEqual(p["ci_two_way"], [1.0, 1.0])
        self.assertEqual(out["control5_balance"]["woman_growl_played_first"], 0.6)
        self.assertEqual(out["control5_balance"]["chose_second_played"], 0.4)
        self.assertEqual(out["control1_heavier_dog"]["share"], 0.2)  # s1 heavier; listeners 0-3 pick s0
        c2 = out["control2_larger_stranger_growl"]
        self.assertEqual((c2["P"], c2["dogs"], c2["leave_one_dog_out_range"]), (0.5, 4, [0.5, 0.5]))
        self.assertEqual(c2["P_by_stratum"], {"recorded first": 1.0, "recorded second": 0.0})
        self.assertEqual(out["control6_subject_final_listeners"]["listeners"], 4)

    def test_strata_cancel_a_recording_order_preference(self):
        # every listener picks the growl recorded in test 1: woman for d0 and d1, man for d2 and d3
        out = s.analyse(sheets(mixed(lambda d, l: d in ("d0", "d1"))), expect=EXPECT)
        self.assertEqual(out["primary_woman_growl"]["P"], 0.5)
        self.assertEqual(out["primary_woman_growl"]["P_by_stratum"], {"recorded first": 1.0, "recorded second": 0.0})

    def test_mapping_mismatch_stops(self):
        rows = mixed(lambda d, l: True)
        rows[0][-1] = 3.0 - rows[0][-1]  # flip g_ch on one answer
        with self.assertRaises(ValueError):
            s.analyse(sheets(rows), expect=EXPECT)

    def test_empty_g_ch_on_a_mixed_row_stops(self):
        rows = mixed(lambda d, l: True)
        rows[0][-1] = None
        with self.assertRaises(ValueError):
            s.analyse(sheets(rows), expect=EXPECT)

    def test_heavier_side_mismatch_stops(self):
        reversed_weights = {"s0-1": WEIGHTS["s1-1"], "s1-1": WEIGHTS["s0-1"]}
        with self.assertRaises(ValueError):
            s.analyse(sheets(mixed(lambda d, l: True), weights=reversed_weights), expect=EXPECT)

    def test_eligible_set_is_frozen(self):
        with self.assertRaises(ValueError):
            s.analyse(sheets(mixed(lambda d, l: True)))


class SelfCheckRoute(unittest.TestCase):
    def test_brute_force_sign_flip_matches_meet_in_the_middle(self):
        try:
            from experiments import s180_listener_choice_check as c
        except ModuleNotFoundError as exc:
            self.skipTest(f"needs {exc.name}")
        x = np.random.default_rng(1).normal(0.05, 0.1, 13)
        self.assertAlmostEqual(c.brute_sign_flip(x), s.sign_flip_p(x))


if __name__ == "__main__":
    unittest.main()
