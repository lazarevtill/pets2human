"""Synthetic checks of the iNaturalist background-recorder harness. No audio and no animal evidence."""

import unittest
from unittest import mock

from experiments import inat_background_recorder as study

np = study.np
# Dates per scored observer, counted from the manifest before the plan (no audio).
DATES = [2] * 20 + [3] * 4 + [4] * 3 + [5, 6, 6, 7, 7, 8, 9, 10, 18, 19]


def structure(rng, dates=DATES):
    keys = [(o, int(d)) for o, n in enumerate(dates) for d in np.sort(rng.choice(5000, n, replace=False))]
    return keys, study.matchings(keys)


@unittest.skipIf(np is None, "needs numpy and scipy")
@mock.patch.multiple(study, ORDERS=200, DRAWS=400)
class SwapTest(unittest.TestCase):
    def test_matchings_use_every_date_pair_earlier_first(self):
        keys = [(0, 1), (0, 2), (1, 1), (1, 5), (1, 9), (2, 3), (2, 4), (2, 6), (2, 8)]
        rows = study.matchings(keys)
        self.assertEqual(len(rows), 1 * 3 + 1 * 6 + 3 * 6)
        self.assertTrue((rows[:, 2] < rows[:, 3]).all() and (rows[:, 4] < rows[:, 5]).all())

    def test_null_is_near_chance_and_planted_signature_is_found(self):
        rng = np.random.default_rng(1)
        keys, rows = structure(rng)
        owner = np.array([o for o, _ in keys])
        null = rng.normal(size=(len(keys), 25))
        signed = null + 1.5 * rng.normal(size=(len(DATES), 25))[owner]
        order = study.shuffles(len(keys), rng)
        a, b = (study.swap_test(v, rows, order, rng) for v in (null, signed))
        self.assertLess(abs(a["estimate"] - .5), .08)
        self.assertGreater(a["p"], .01)
        self.assertGreater(b["estimate"], .8)
        self.assertLessEqual(b["p"], .01)
        self.assertGreater(b["ci95"][0], .5)
        self.assertEqual(study.verdict(b["ci95"], b["p"]), "supported within scope")

    def test_steady_drift_pushes_discordant_dates_below_chance(self):
        rng = np.random.default_rng(2)
        keys, rows = structure(rng)
        day = np.array([d for _, d in keys], float)
        drift = np.outer(day / 5000, np.ones(25)) + .05 * rng.normal(size=(len(keys), 25))
        order = study.shuffles(len(keys), rng)
        keep = study.discordant(keys, rows)
        self.assertLess(study.swap_test(drift, rows[keep], order, rng)["estimate"], .5)
        self.assertGreater(study.swap_test(drift, rows[~keep], order, rng)["estimate"], .5)

    def test_score_runs_end_to_end_and_hides_raw_draws(self):
        rng = np.random.default_rng(3)
        keys, _ = structure(rng, DATES[:12])
        records = [{"observer": o, "day": d, "fmt": ("aac", 44100 if o % 2 else 48000),
                    "background": rng.normal(size=25) + o, "vocal": rng.normal(size=25)} for o, d in keys]
        metric = [{"background": rng.normal(size=25), "vocal": rng.normal(size=25)} for _ in range(40)]
        out = study.score(records, metric)
        self.assertIn(out["verdict"], {"supported within scope", "contradicted", "inconclusive"})
        self.assertFalse(any(k.startswith("_") for k in out["primary_background"]))
        self.assertEqual(out["background_arm"]["observers"], 12)
        self.assertIn("vocal_minus_background", out["checks"]["vocal_vs_background_same_blocks"])

    def test_stop_rule(self):
        records = [{"observer": o, "day": d, "fmt": ("aac", 1), "background": np.ones(25) * o, "vocal": None}
                   for o in range(9) for d in (1, 2)]
        metric = [{"background": np.random.default_rng(4).normal(size=25), "vocal": None} for _ in range(5)]
        metric[0]["vocal"] = np.zeros(25)
        metric[1]["vocal"] = np.ones(25)
        self.assertTrue(study.score(records, metric)["verdict"].startswith("inconclusive (stop rule"))


@unittest.skipIf(np is None, "needs numpy and scipy")
class Frames(unittest.TestCase):
    def test_background_is_quiet_and_unflagged(self):
        x = np.r_[np.random.default_rng(5).normal(0, 10, 16000), np.random.default_rng(6).normal(0, 1000, 16000)]
        clean = np.zeros((21, 3))
        background, vocal = study.masks(x, clean)
        self.assertGreater(background.sum(), 50)
        self.assertTrue((np.flatnonzero(background) * 80 + 200 <= 16000 + 200).all())
        self.assertEqual(vocal.sum(), 0)
        cat = clean + [.5, .5, 0]
        background, vocal = study.masks(x, cat)
        self.assertEqual(background.sum(), 0)
        self.assertGreater(vocal.sum(), 50)
        self.assertEqual(study.masks(x, cat + [0, 0, .5])[1].sum(), 0)

    def test_features_need_enough_frames(self):
        x = np.random.default_rng(7).normal(0, 100, 8000)
        self.assertIsNone(study.cepstra(x, np.arange(98) < 10, 50))
        self.assertEqual(len(study.cepstra(x, np.arange(98) < 60, 50)), 25)

    def test_near_copy_similarity(self):
        y = np.random.default_rng(8).normal(size=8000)
        self.assertGreater(study.peak_similarity(y[3000:5000], y), .99)
        self.assertLess(study.peak_similarity(np.random.default_rng(9).normal(size=2000), y), .2)

    def test_near_copy_similarity_survives_quiet_float32_stretches(self):
        rng = np.random.default_rng(10)
        y = np.r_[rng.normal(size=400000), 1e-3 * rng.normal(size=20000), rng.normal(size=8000)].astype(np.float32)
        template = rng.normal(size=2000).astype(np.float32)
        self.assertLess(study.peak_similarity(template, y), .2)
        self.assertGreater(study.peak_similarity(y[-5000:-3000], y), .99)


if __name__ == "__main__":
    unittest.main()
