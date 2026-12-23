"""Invented counts only; no network and no canineLexical data."""
import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("requires numpy for the canineLexical study") from exc

from experiments import lexical_frequent_words_heldout as t


def place(ws, we, cs, ce):
    b, a = t.algorithm1(*(np.array([x], float) for x in (ws, we, cs, ce)))
    return bool(b[0]), bool(a[0])


class AlgorithmOne(unittest.TestCase):
    def test_rules_in_the_authors_order(self):
        w = (10.0, 11.0)
        self.assertEqual(place(*w, 5, 9), (True, False))         # clip ends before the word
        self.assertEqual(place(*w, 8, 10), (True, False))        # ends exactly at the word start
        self.assertEqual(place(*w, 12, 15), (False, True))       # clip after the word
        self.assertEqual(place(*w, 10, 11), (False, False))      # inside: during only
        self.assertEqual(place(*w, 8, 10.5), (True, False))      # ends in word, 0.8 of it before
        self.assertEqual(place(*w, 9.8, 10.5), (False, False))   # ends in word, mostly during
        self.assertEqual(place(*w, 10.5, 14), (False, True))     # starts in word, 0.86 after
        self.assertEqual(place(*w, 5, 15), (True, True))         # covers: both sides >= 0.3
        self.assertEqual(place(*w, 6, 11.5), (True, False))      # covers: only the lead >= 0.3
        self.assertEqual(place(*w, 9, 11.2), (False, False))     # covers: word as long as the lead
        self.assertEqual(place(10, 10, 9, 11), (False, False))   # zero-length word matches no rule


class Parsing(unittest.TestCase):
    def test_group_keys(self):
        self.assertEqual(t.group_of("[chanA]_[vid1]_00004_00005"), ("channel:chanA", "chanA/vid1"))
        self.assertEqual(t.group_of("someDog_video134_00002_00000"), ("account:someDog", "someDog/video134"))
        self.assertEqual(t.group_of("abcdefghijk_00001_00002"), (None, "audioset:abcdefghijk"))
        self.assertEqual(t.group_of("not a sentence"), (None, None))

    def test_noise_rule_is_at_least_half(self):
        self.assertTrue(t.noisy("4-10"))
        self.assertTrue(t.noisy("4-5"))
        self.assertFalse(t.noisy("5-6-4"))

    def test_half_depends_on_salt_only_through_the_hash(self):
        keys = [f"channel:{i}" for i in range(200)]
        a = [t.half(k, 1) for k in keys]
        self.assertEqual(a, [t.half(k, 1) for k in keys])
        self.assertTrue(0 < sum(a) < 200)
        self.assertNotEqual(a, [t.half(k, 2) for k in keys])


class BestPair(unittest.TestCase):
    def test_ties_and_limits(self):
        cs = np.full((2, t.N_CLASSES), -0.1)
        cs[0, 3] = cs[1, 3] = cs[1, 5] = 0.2
        cs[0, 7] = np.nan
        self.assertEqual(t.best_pair(cs), (3, 0, 0.2))
        self.assertEqual(t.best_pair(cs, [5]), (5, 1, 0.2))
        self.assertIsNone(t.best_pair(np.full((2, t.N_CLASSES), np.nan)))


def toy():
    """Two E groups. Group 0 is all class 1, group 1 all class 0. Word 0 sits mostly in group 0."""
    occ_sent = np.array([0, 0, 0, 2, 1, 2, 3, 3])
    occ_word = np.array([0, 0, 0, 0, 1, 1, 1, 1])
    cls = np.array([1, 1, 1, 0, 1, 0, 0, 0])
    d = {"occ_sent": occ_sent, "occ_word": occ_word, "words": ["x", "y"],
         "sent_video": np.array([0, 0, 1, 1]), "n_videos": 2}
    pairs = (np.arange(8), cls, np.zeros(8, bool), np.ones(8, bool))
    sh, sg = np.ones(4, int), np.array([0, 0, 1, 1])
    return d, pairs, sh, sg


class Measures(unittest.TestCase):
    def test_channel_composition_gives_pooled_but_not_within(self):
        d, pairs, sh, sg = toy()
        rows = (np.array([0]), np.array([1]), np.array([1]))  # word x, after, class 1
        r = t.score(t.e_cells(d, pairs, sh, sg, 2, rows), np.array([0.3]), boot=False)
        self.assertAlmostEqual(r["m_pooled_e"], 0.25)  # 3/4 against the half's 4/8
        self.assertAlmostEqual(r["m_within_e"], 0.0)
        self.assertEqual(r["evaluable"], 1)

    def test_video_strata_and_missing_direction(self):
        d, pairs, sh, sg = toy()
        rows = (np.array([0, 1]), np.array([1, 0]), np.array([1, 0]))  # y has no 'before' pairs
        n, a, b, ga, gt = t.e_cells(d, pairs, sh, sg, 2, rows, "video")
        self.assertEqual(n.sum(1).tolist(), [4.0, 0.0])
        r = t.score((n, a, b, ga, gt), np.array([0.3, 0.1]), boot=False)
        self.assertEqual(r["evaluable"], 1)
        self.assertAlmostEqual(r["m_within_e"], 0.0)

    def test_bootstrap_collapses_when_groups_are_identical(self):
        n = np.full((2, 6), 4.0); a = np.full((2, 6), 3.0); b = np.full((2, 6), 2.0)
        ga = np.full((2, 6), 10.0); gt = np.full((2, 6), 20.0)
        within, pooled, raw = t.bootstrap((n, a, b, ga, gt), draws=50)
        self.assertEqual(within, [0.25, 0.25])
        self.assertEqual(pooled, [0.25, 0.25])

    def test_permuted_context_is_reanchored(self):
        d = {"occ_sent": np.array([0]), "start": np.array([100.0, 200.0]),
             "ptr": np.array([0, 0, 1]), "clip_s": np.array([201.0]), "clip_e": np.array([202.0]),
             "clip_cls": np.array([4]), "occ_ws": np.array([102.5]), "occ_we": np.array([103.0])}
        po, cls, before, after = t.make_pairs(d, np.array([0]), np.array([1, 0]))
        self.assertEqual((po.tolist(), cls.tolist(), before.tolist(), after.tolist()), ([0], [4], [True], [False]))
        self.assertEqual(len(t.make_pairs(d, np.array([0]))[0]), 0)  # own sentence has no clips


class Decision(unittest.TestCase):
    @staticmethod
    def draws(m, lo, hi, k=21, evaluable=35):
        return [{"_m_within": m, "_ci_within": [lo, hi], "evaluable": evaluable,
                 "m_pooled_e": 0.01, "m_s": 0.05} for _ in range(k)]

    def test_frozen_rule(self):
        self.assertEqual(t.decide(self.draws(0.001, -0.01, 0.01))["verdict"], "contradicted within scope")
        self.assertEqual(t.decide(self.draws(0.03, 0.01, 0.05))["verdict"], "supported within scope")
        self.assertEqual(t.decide(self.draws(0.01, -0.005, 0.03))["verdict"], "inconclusive")
        mixed = self.draws(0.001, -0.01, 0.01, 10) + self.draws(0.03, 0.01, 0.05, 11)
        self.assertEqual(t.decide(mixed)["verdict"], "supported within scope")

    def test_short_draws_meet_neither_bound(self):
        r = t.decide(self.draws(0.001, -0.01, 0.01, evaluable=19))
        self.assertEqual((r["verdict"], r["draws_short_of_support"]), ("inconclusive", 21))


class FrozenLists(unittest.TestCase):
    def test_word_sets(self):
        self.assertEqual(len(t.W35), 35)
        self.assertEqual(len(set(t.W35)), 35)
        self.assertEqual(len(t.T7), 35)
        self.assertEqual(set(t.W35) & set(t.T7), {"136"})
        self.assertEqual(t.SALTS, [20261223] + list(range(1, 21)))
        self.assertEqual(set(t.PUBLISHED_86), set(t.SALTS))


class ExploratoryHelpers(unittest.TestCase):
    def test_largest_group_out_and_pick_order(self):
        from experiments import lexical_frequent_words_heldout_explore as x
        n = np.array([[1.0, 5.0, 2.0], [4.0, 0.0, 3.0]])
        out = x.drop_largest((n, n.copy(), n.copy(), n.copy(), n.copy()))
        self.assertEqual(out[0].tolist(), [[1.0, 0.0, 2.0], [0.0, 0.0, 3.0]])
        self.assertEqual(n[0, 1], 5.0)  # inputs are not changed
        self.assertEqual(x.swap_halves(np.array([0, 1, -1])).tolist(), [1, 0, -1])
        cs = np.full((4, 2, t.N_CLASSES), -0.01)
        cs[0, 1, 2], cs[1, 0, 5], cs[2, 0, 5], cs[3, 0, 1] = 0.2, 0.3, 0.3, 0.9
        rows, val = x.pick({"words": ["d", "c", "b", "a"]}, cs, [0, 1, 2])  # word 3 is not frequent
        self.assertEqual(rows[0].tolist(), [2, 1, 0])  # CS first, then word string
        self.assertEqual((rows[1].tolist(), rows[2].tolist()), ([0, 0, 1], [5, 5, 2]))


if __name__ == "__main__":
    unittest.main()
