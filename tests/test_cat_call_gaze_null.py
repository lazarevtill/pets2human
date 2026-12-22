"""Checks for experiments/cat_call_gaze_null.py on synthetic trials only."""

import hashlib
import random
import tempfile
import unittest
from pathlib import Path

try:
    import numpy  # noqa: F401
    import scipy  # noqa: F401
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy", "scipy"}:
        raise
    raise unittest.SkipTest("needs numpy and scipy") from exc

from experiments import cat_call_gaze_null as g

NEG, POS = {"hiss", "yowl"}, {"trill", "purr"}


def design(seed=1, ratio=1.0, homes=13, cats=24):
    """One trial per call type per cat; negative gaze = ratio * (positive gaze + 1) - 1."""
    rng = random.Random(seed)
    out = []
    for c in range(cats):
        base = rng.uniform(2, 30)
        for category in g.AUDITORY:
            gaze = ratio * (base + 1) - 1 if category in NEG else base
            out.append({"cat": f"c{c}", "home": f"h{c % homes}", "category": category,
                        "version": f"{category}{rng.randint(1, 3)}", "gaze": gaze})
    return out


class CatCallGazeNull(unittest.TestCase):
    def test_reader_keeps_only_listed_columns_and_reads_decimal_commas(self):
        text = "\ufeffSubject;Name;Household;Stim_valence;Stim_context;Stim_category;Stim_version;Time_att\n" \
               "1;Secret;7;neg;passive;Hiss;hiss2;12,5\n2;Other;7;pos;active;trill;trill1;\n;;;;;;;\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.csv"
            path.write_bytes(text.encode("utf-8"))
            rows = g.read_rows(path, hashlib.sha256(path.read_bytes()).hexdigest())
            with self.assertRaises(ValueError):
                g.read_rows(path, "0" * 64)
        self.assertEqual(len(rows), 2)
        self.assertNotIn("Name", rows[0])
        kept = g.trials(rows, g.AUDITORY)
        self.assertEqual([(t["category"], t["gaze"]) for t in kept], [("hiss", 12.5)])  # empty gaze is ineligible

    def test_label_disagreeing_with_the_article_stops(self):
        row = {"Subject": "1", "Household": "1", "Stim_valence": "pos", "Stim_context": "passive",
               "Stim_category": "hiss", "Stim_version": "hiss1", "Time_att": "3"}
        with self.assertRaises(ValueError):
            g.trials([row], g.AUDITORY)

    def test_planted_ratio_is_recovered_exactly(self):
        for ratio in (1.0, 2.0):
            rows = design(ratio=ratio)
            out = g.home_bootstrap(g.cat_ratios(rows, NEG, POS), draws=500)
            self.assertAlmostEqual(out["ratio"], ratio, places=4)
            self.assertAlmostEqual(out["ci95"][0], ratio, places=4)
            self.assertEqual((out["cats"], out["homes"]), (24, 13))
            two = g.two_way_bootstrap(rows, NEG, POS, draws=500)
            self.assertAlmostEqual(two["ci95"][1], ratio, places=4)
            self.assertEqual(two["draws_without_cats"], 0)
            self.assertEqual(g.leave_one_recording_out(rows, NEG, POS)["sets"], 81)

    def test_noise_widens_the_interval_and_homes_widen_it_more(self):
        rows = design(seed=3)
        rng = random.Random(4)
        shift = {f"h{h}": rng.gauss(0, 0.6) for h in range(13)}  # shared by cats of one home
        for t in rows:
            if t["category"] in NEG:
                t["gaze"] = (t["gaze"] + 1) * 2.7 ** (shift[t["home"]] + rng.gauss(0, 0.3)) - 1
        ratios = g.cat_ratios(rows, NEG, POS)
        homes, cats = g.home_bootstrap(ratios), g.cat_bootstrap(ratios)
        self.assertLess(homes["ci95"][0], homes["ratio"])
        self.assertGreater(homes["ci95"][1] - homes["ci95"][0], cats["ci95"][1] - cats["ci95"][0])
        self.assertEqual(g.home_t_interval(ratios)["homes"], 13)

    def test_exemplar_test_reaches_its_smallest_p_when_valence_separates_recordings(self):
        scores = {(c, f"{c}{i}"): (1.0 if c in NEG else -1.0) + i / 100 for c in g.AUDITORY for i in (1, 2, 3)}
        out = g.exemplar_test(scores, NEG, POS)
        self.assertEqual(out["splits"], 924)
        self.assertAlmostEqual(out["p_two_sided"], round(2 / 924, 4))
        self.assertEqual(g.exemplar_test(scores, {"hiss"}, {"purr"})["splits"], 20)
        flat = {k: 0.0 for k in scores}
        self.assertEqual(g.exemplar_test(flat, NEG, POS)["p_two_sided"], 1.0)

    def test_cat_centring_keeps_the_valence_ratio_and_removes_each_cat_level(self):
        out = g.exemplar_test(g.exemplar_scores(design(seed=5, ratio=2.0)), NEG, POS)
        self.assertAlmostEqual(out["ratio"], 2.0, places=4)  # cats differ in base gaze by up to 15 times

if __name__ == "__main__":
    unittest.main()
