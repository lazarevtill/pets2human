import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import lexical_frequent_words_heldout as h
from experiments import lexical_noise_units as t
from experiments import lexical_noise_units_explore as x


def world(dog_follows, noise_follows, groups=80, sentences=24, seed=3):
    """Every sentence shows one of two activities before and after its units. A unit that follows the activity
    comes in two versions, one per activity; one that does not is drawn at random."""
    rng = np.random.default_rng(seed)
    words = ["1", "2", "4", "10"]  # two dog units, two noise units
    n = groups * sentences
    act = rng.integers(0, 2, n)
    occ_word, occ_sent, ws = [], [], []
    for s in range(n):
        for base, follows in ((0, dog_follows), (2, noise_follows)):
            occ_word.append(base + (act[s] if rng.random() < follows else rng.integers(0, 2)))
            occ_sent.append(s)
            ws.append(5.0)
    ws = np.array(ws)
    return {"n_sent": n, "start": np.zeros(n), "labels": {0: "a", 1: "b"}, "ptr": np.arange(n + 1) * 2,
            "clip_s": np.tile([0.0, 8.0], n), "clip_e": np.tile([3.0, 11.0], n), "clip_cls": np.repeat(act, 2),
            "words": words, "occ_word": np.array(occ_word), "occ_sent": np.array(occ_sent), "occ_ws": ws, "occ_we": ws + .05,
            "keys": [f"channel:{g}" for g in range(groups)], "sent_key": np.repeat(np.arange(groups), sentences),
            "sent_video": np.repeat(np.arange(groups), sentences), "n_videos": groups}


def run(d):
    pairs = h.make_pairs(d, np.arange(len(d["occ_word"])))
    chosen = {"dog": t.picks(d, pairs, np.array([0, 1]), t.SEED), "noise": t.picks(d, pairs, np.array([2, 3]), t.SEED)}
    c = {k: t.cells(d, pairs, v, t.SEED) for k, v in chosen.items()}
    return t.compare(c["dog"], c["noise"], 500), c, chosen


class NoiseUnitTest(unittest.TestCase):
    def test_noise_means_every_phone(self):
        self.assertTrue(t.all_noise("4") and t.all_noise("39-4"))
        self.assertFalse(t.all_noise("4-113") or t.all_noise("113"))

    def test_matching_takes_the_closest_count_once(self):
        words = ["4", "10", "1", "2", "3"]
        self.assertEqual(t.match([0, 1], [2, 3, 4], np.array([50, 49, 48, 45, 10]), words), [2, 3])

    def test_every_group_is_scored_once_and_never_picks_for_itself(self):
        d = world(0, 0)
        scored = np.zeros(80, int)
        for sh, sg, n_s, n_e in t.folds(d, t.SEED):
            for g in range(80):
                side = set(sh[d["sent_key"] == g])
                self.assertEqual(len(side), 1)
                scored[g] += side == {1}
            self.assertEqual((n_s + n_e, sg[sh == 1].max() + 1, sg[sh == 0].max() + 1), (80, n_e, n_s))
        self.assertTrue((scored == 1).all())

    def test_a_link_of_dog_units_only_is_supported(self):
        r, c, _ = run(world(0.3, 0))
        self.assertEqual(t.verdict(r), "supported")
        self.assertGreater(r["dog"]["link"], 0.1)
        self.assertLess(abs(r["noise"]["link"]), 0.03)
        self.assertEqual(c["dog"][0].sum(), 80 * 24)  # one dog unit per sentence, one clip in the picked direction

    def test_a_scene_that_moves_both_is_contradicted(self):
        r, _, _ = run(world(1, 1))
        self.assertGreater(r["noise"]["ci95"][0], 0)
        self.assertEqual(t.verdict(r), "contradicted")

    def test_verdict_uses_unrounded_intervals(self):
        def cells(*excess):
            n = np.full((1, len(excess)), 250_000)
            expected = n // 2
            return n, expected + np.array([excess]), expected

        noise = cells(2500, 2500)
        # A gap of 0.000004 is positive even though it displays as 0.00000.
        positive = t.compare(cells(2501, 2501), noise, draws=200)
        self.assertEqual(t.verdict(positive), "supported")
        self.assertEqual(t.reported(positive)["dog minus noise"]["ci95"], [0.0, 0.0])
        # The interval crosses zero but ends at 0.004996, strictly below 0.005.
        below = t.compare(cells(2250, 3749), noise, draws=200)
        self.assertLess(below["dog minus noise"]["ci95"][0], 0)
        self.assertEqual(t.verdict(below), "contradicted")
        # The noise interval also uses a strict comparison against zero.
        small_noise = t.compare(cells(0, 0), cells(1, 1), draws=200)
        self.assertEqual(t.verdict(small_noise), "contradicted")

    def test_verdict_rules(self):
        r = lambda lo, hi, noise: {"dog minus noise": {"ci95": [lo, hi]}, "noise": {"ci95": [noise, 1]}}
        self.assertEqual(t.verdict(r(0.001, 0.004, 0.01)), "supported")
        self.assertEqual(t.verdict(r(-0.001, 0.004, 0.01)), "contradicted")
        self.assertEqual(t.verdict(r(-0.001, 0.004, -0.01)), "inconclusive")
        self.assertEqual(t.verdict(r(-0.001, 0.006, 0.01)), "inconclusive")

    def test_shuffling_sentences_inside_channels_removes_the_link(self):
        d = world(0.5, 0)
        r, c, chosen = run(d)
        null = t.shuffled(d, chosen, {k: float(t.link(c[k])) for k in chosen}, 19)
        self.assertLess(abs(null["dog"]["null_mean"]), 0.02)
        self.assertEqual(null["dog"]["p_one_sided"], 0.05)

    def test_name_shuffle_keeps_every_sentence_and_its_units(self):
        d = world(0.5, 0)
        m = x.shuffle_names(d, np.random.default_rng(0))
        count = lambda e: np.bincount(e["occ_sent"] * 4 + e["occ_word"])
        self.assertEqual(count(d).tolist(), count(m).tolist())
        self.assertGreater((d["occ_word"] != m["occ_word"]).mean(), 0.3)


if __name__ == "__main__":
    unittest.main()
