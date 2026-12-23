import unittest
from unittest import mock

try:
    import numpy as np
    from experiments import yamnet_wild_list as w
except ModuleNotFoundError:
    np = None


def item(cls, group, call, label=None, windows=3):
    """One synthetic clip whose windows score `call` (a column of Meow, Purr, Hiss, Caterwaul, Cat) at 0.5."""
    s = np.zeros((windows, 5))
    if call is not None:
        s[:, call] = .5
    s[:, 4] = .3
    return {"row": 0, "group": group, "label": label or cls, "cls": cls, "clear": True, "platform": "freesound",
            "scores": s.tolist(), "scores_30s": s.tolist(), "scores_afconvert": s.tolist()}


@unittest.skipIf(np is None, "needs numpy")
class YamnetWildList(unittest.TestCase):
    def test_every_s11_label_has_one_use(self):
        labels = {"F", "purr", "yowl", "hiss", "human", "out", "wants_attention", "meow", "I", "heat", "greet", "B", "chirp"}
        self.assertEqual(set(w.MAPPED) | set(w.SIDE), labels)
        self.assertFalse(set(w.MAPPED) & set(w.SIDE))
        self.assertEqual({w.MAPPED[k] for k in ("hiss", "yowl", "purr", "greet")}, {"Hiss", "Caterwaul", "Purr", "Meow"})

    def test_platform(self):
        self.assertEqual(w.platform({"page": "https://commons.wikimedia.org/wiki/File:x"}), "commons")
        self.assertEqual(w.platform({"page": "https://freesound.org/people/x/sounds/1/"}), "freesound")

    def test_gates_need_recall_and_precision(self):
        human = ["Meow"] * 6 + ["Purr"] * 4 + ["Hiss"] * 3
        pred = ["Meow"] * 6 + ["Purr"] * 4 + ["none"] * 3
        g = w.gates(human, pred, list(range(13)), bar=6 / 13)
        self.assertTrue(g["Meow"]["usable"] and g["Purr"]["usable"])
        self.assertFalse(g["Hiss"]["usable"])  # never named: no precision at all
        self.assertIsNone(g["Hiss"]["precision_ci95"])
        self.assertEqual(g["Hiss"]["recall"], 0)
        self.assertFalse(g["Caterwaul"]["usable"])
        g = w.gates(human, ["Purr"] * 13, list(range(13)), bar=6 / 13)
        self.assertEqual(g["Purr"]["recall"], 1)
        self.assertFalse(g["Purr"]["usable"])  # fires on everything: precision equals its share

    def test_analysis_on_synthetic_scores(self):
        rows = ([item("Meow", f"m{i}", 0) for i in range(12)] + [item("Purr", f"p{i}", 1) for i in range(8)]
                + [item("Hiss", f"h{i}", None) for i in range(4)] + [item("Caterwaul", "c", 3) for _ in range(3)]
                + [item(None, "x", 0, label="human"), item(None, "y", None, label="heat")])
        fast = w.t76.bootstrap
        with mock.patch.object(w.t76, "bootstrap", lambda *a, **k: fast(*a, **{**k, "n": 100})):
            r = w.analyse({"counts": {}, "items": rows})
        self.assertEqual(r["primary"]["items"], 27)
        self.assertEqual(r["primary"]["observers"], 25)
        self.assertEqual(r["primary"]["confusion"]["Hiss"]["none"], 4)
        self.assertAlmostEqual(r["primary"]["kappa"], (23 / 27 - 217 / 729) / (1 - 217 / 729), places=4)
        self.assertEqual(r["verdict"], "supported within scope")
        self.assertEqual(r["robustness"]["one_per_uploader"]["items"], 25)
        self.assertEqual(r["robustness"]["largest_uploader_left_out"]["left_out_items"], 3)
        self.assertEqual(r["robustness"]["covered_items_only"]["items"], 23)
        self.assertEqual(r["robustness"]["decoder_afconvert"]["same_prediction"], 27)
        self.assertEqual(r["robustness"]["meow_and_purr_only"]["kappa"], 1)
        self.assertIsNone(r["robustness"]["platform_commons"])
        self.assertEqual(r["side_arms"]["human"]["predictions"], {"Meow": 1})
        self.assertEqual(r["side_arms"]["heat"]["predictions"], {"none": 1})
        self.assertEqual(r["generic_cat_class_over_threshold"]["items"], 27)
        self.assertEqual(r["items_decided_by_a_tie"], 0)

    def test_auroc_counts_ties_half(self):
        labels = np.array(["Hiss", "Hiss", "Meow", "Meow"])
        self.assertEqual(w.auroc(labels, "Hiss", np.array([.9, .5, .5, .1])), .875)
        self.assertTrue(np.isnan(w.auroc(labels, "Purr", np.arange(4.))))

    def test_ties_are_counted(self):
        s = np.zeros((2, 5))
        s[:, 0] = s[:, 3] = .4
        self.assertTrue(w.ties(s))
        s[0, 3] = .2
        self.assertFalse(w.ties(s))
        self.assertFalse(w.ties(np.zeros((2, 5))))


if __name__ == "__main__":
    unittest.main()
