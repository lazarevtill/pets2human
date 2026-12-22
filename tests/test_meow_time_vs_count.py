"""Checks for experiments/meow_time_vs_count.py on synthetic data only."""

import csv
import tempfile
import unittest
from pathlib import Path

from experiments import meow_time_vs_count as m

np = m.np


class Filters(unittest.TestCase):
    def test_wild_rows(self):
        rows = [("Cat meowing for food", "F", "CC0", "my cat wants food"),
                ("Meow imitation", "human", "CC0", "a person saying meow"),
                ("Purring", "purr", "CC BY", "purring"),
                ("Old meow", "meow", "GFDL", "a cat meowing"),
                ("Two cats", "yowl", "CC BY-SA 4.0", "yowls between two house cats"),
                ("Hungry Cats", "F", "CC BY-NC", "begging"),
                ("Kitten", "I", "CC BY-SA 4.0", "a kitten alone"),
                ("Door", "out", "Public domain", "wants out")]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wild.csv"
            with open(path, "w", newline="") as f:
                w = csv.writer(f)
                w.writerow(["title", "label", "clarity", "evidence", "license", "artist", "page", "url"])
                for title, label, licence, evidence in rows:
                    w.writerow([title, label, "clear", evidence, licence, "a", "https://freesound.org/x",
                                "https://cdn.freesound.org/x.mp3"])
            self.assertEqual([n for n, _ in m.wild_rows(path)], [0, 6, 7])

    def test_outcome_and_verdict(self):
        fit = lambda c, t: {"count": sum(c) / 2, "count_ci95": c, "time": sum(t) / 2, "time_ci95": t}
        self.assertEqual(m.outcome(fit([-0.1, 0.1], [-0.2, 0.2])), "neither")
        self.assertEqual(m.outcome(fit([0.3, 0.5], [-0.4, 0.4])), "count")
        self.assertEqual(m.outcome(fit([-0.5, 0.5], [-0.6, -0.3])), "time")
        self.assertEqual(m.outcome(fit([-0.5, 0.5], [-0.1, 0.1])), "inconclusive")
        good, flat = fit([0.3, 0.5], [-0.4, 0.4]), fit([-0.1, 0.2], [-0.1, 0.1])
        self.assertTrue(m.verdict(good, fit([0.1, 0.4], [-1, 1])).startswith("supported"))
        self.assertTrue(m.verdict(good, flat).endswith("not excluded"))
        self.assertTrue(m.verdict(flat, flat).startswith("contradicted"))


@unittest.skipIf(np is None, "needs experiments/meow_time_vs_count_requirements.txt")
class Detector(unittest.TestCase):
    def test_calls(self):
        rng = np.random.default_rng(0)
        x = rng.normal(0, 1e-3, 8 * m.SR)
        tone = lambda s, d: np.sin(2 * np.pi * 600 * np.arange(int(d * m.SR)) / m.SR) * 0.3
        for start, length in [(0.0, 0.5), (1.0, 0.6), (2.5, 0.8), (4.0, 0.4), (5.0, 0.1), (6.0, 0.3), (6.35, 0.3)]:
            x[int(start * m.SR):int(start * m.SR) + int(length * m.SR)] += tone(start, length)
        rows = m.calls(m.frames_db(x))
        self.assertEqual([r["cut"] for r in rows], [True, False, False, False, False])
        for row, (start, length) in zip(rows[1:], [(1.0, 0.6), (2.5, 0.8), (4.0, 0.4), (6.0, 0.65)]):
            self.assertAlmostEqual(row["onset"], start, delta=0.03)
            self.assertAlmostEqual(row["duration"], length, delta=0.04)
        s = m.series(rows)
        self.assertEqual(s["index"].tolist(), [1, 2, 3, 4])
        self.assertAlmostEqual(s["time"][0], 1.0, delta=0.03)


@unittest.skipIf(np is None, "needs experiments/meow_time_vs_count_requirements.txt")
class Fit(unittest.TestCase):
    def data(self, world, rng):
        recs = []
        for u in range(30):
            for _ in range(1 + u % 2):
                n = int(rng.integers(5, 12))
                onsets = np.cumsum(rng.uniform(0.2, 2, n) * rng.uniform(0.3, 3))
                index, t = np.arange(n, dtype=float), onsets - onsets[0]
                y = rng.normal(0, 0.05, n) + {"none": 0, "count": 0.05 * index, "time": 0.03 * t}[world]
                recs.append({"uploader": u, "source": "x", "index": index, "time": t, "duration": np.exp(y)})
        return recs

    def test_rank_partial_is_undefined(self):
        recs = self.data("none", np.random.default_rng(1))
        self.assertTrue(all(m.tau_a(r["time"]) == 1 for r in recs))  # same ranks as the index

    def test_planted_effects(self):
        rng = np.random.default_rng(2)
        for world in ("none", "count", "time"):
            recs = self.data(world, rng)
            k, t = m.scales(recs)
            fit = m.partial(m.sums(recs, "duration"), (k, t), 300, rng)
            want = {"none": (0, 0), "count": (0.05 * k, 0), "time": (0, 0.03 * t)}[world]
            self.assertAlmostEqual(fit["count"], want[0], delta=0.05)
            self.assertAlmostEqual(fit["time"], want[1], delta=0.05)
        self.assertIn(m.outcome(m.partial(m.sums(self.data("count", rng), "duration"), (8, 4), 300, rng)),
                      ("count", "inconclusive"))

    def test_calibration_by_planted_size(self):
        from experiments.meow_time_vs_count_check.self_check import calibrate_sizes
        rng = np.random.default_rng(3)
        recs = self.data("none", rng)
        table = calibrate_sizes(recs, m.scales(recs), (4,), rng, worlds=3, resamples=200)
        self.assertEqual(table, {"4x margin along count": {"count": 1.0}, "4x margin along time": {"time": 1.0}})


if __name__ == "__main__":
    unittest.main()
