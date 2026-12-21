"""Offline checks for D01. Only synthetic inputs are used here."""

import unittest

import numpy as np

from .inputs import FRAME, RATE, events, windows
from .score import counts, exclude_human, intervals, masks, metrics, summarize


class SegmentationTest(unittest.TestCase):
    def test_band_and_gain(self):
        time = np.arange(FRAME) / RATE
        samples = np.concatenate([3 * np.sin(2 * np.pi * 500 * time),
                                  np.sin(2 * np.pi * 4000 * time),
                                  np.zeros(3 * FRAME + 9)])
        for gain in (1.0, 0.001):
            full, high = masks(gain * samples)
            self.assertEqual(full.tolist(), [True, False, False, False, False])
            self.assertEqual(high.tolist(), [False, True, False, False, False])

    def test_ties_bridge_and_duration(self):
        full, _ = masks(np.zeros(6 * FRAME))
        self.assertEqual(full.tolist(), [True, True, False, False, False, False])
        mask = np.array([1, 0, 0, 1, 0, 0, 0, 1, 1, 0, 0, 0, 1, 1, 1], bool)
        self.assertEqual(intervals(mask), [(0, 80_000), (240_000, 300_000)])
        self.assertEqual(intervals(np.zeros(10, bool)), [])

    def test_both_boundaries_inclusive_one_to_one(self):
        refs = [(100_000, 160_000), (160_000, 220_000)]
        self.assertEqual(counts(refs, [(60_000, 120_000)]), (1, 0, 1))
        self.assertEqual(counts(refs, [(0, 260_000)]), (1, 0, 1))
        self.assertEqual(counts(refs, [(0, 260_001)]), (0, 1, 2))
        self.assertEqual(counts(refs, [(100_000, 160_000), (160_000, 220_000)]), (2, 0, 0))
        self.assertEqual(counts([], []), (0, 0, 0))
        self.assertEqual(counts(refs, []), (0, 0, 2))
        self.assertEqual(counts([], refs), (0, 2, 0))
        self.assertEqual(metrics([0, 0, 0])["f1"], 0)

    def test_scan_agrees_with_graph_on_disjoint_intervals(self):
        rng = np.random.default_rng(1)
        for _ in range(100):
            left, right = [np.sort(rng.choice(1000, 40, replace=False) * 1000)
                           .reshape(-1, 2).tolist() for _ in range(2)]
            counts(left, right)

    def test_human_padding(self):
        events = [(0, 100_000), (100_000, 130_000), (400_000, 500_000)]
        self.assertEqual(exclude_human(events, [(200_000, 300_000)]),
                         [events[0], events[2]])

    def test_source_checks(self):
        table = b"tmin\ttier\ttext\ttmax\n"
        pant = b"0.100001\tcalls\tPant\t0.300000\n"
        self.assertEqual(events(table + pant, RATE), ([(100001, 300000)], []))
        for bad, length in [(pant + pant, RATE), (pant, 2000)]:
            with self.assertRaises(ValueError):
                events(table + bad, length)
        audio = np.arange(RATE * 6, dtype=float)
        v = windows(audio)
        self.assertEqual(len(v), 2)
        np.testing.assert_allclose((v @ windows(audio * 2).T).diagonal(), 1.0)

    def test_dogs_weighted_equally_dates_resampled_together(self):
        days = np.array(["a", "b", "b"])
        primary = np.array([[[2, 0, 0], [0, 0, 2]], [[0, 0, 1], [1, 0, 0]],
                            [[0, 0, 3], [3, 0, 0]]])
        report = summarize(days, np.repeat(primary[:, None], 3, axis=1))
        self.assertEqual(report["paired_95_interval"], [-1, 1])
        self.assertAlmostEqual(report["primary"]["mean_paired_gain"], 1 / 3)
        self.assertEqual(report["omit_largest_date"], [-1])
        self.assertEqual(report["omit_largest_dog"], [0])


if __name__ == "__main__":
    unittest.main()
