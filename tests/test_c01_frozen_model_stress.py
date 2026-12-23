"""Counterexamples to overinterpreting C01's frozen vocal-minus-background contrast.

All predictions and recordings are invented. The tests preserve the frozen rule and
demonstrate why a positive comparison alone cannot establish H1.
"""

import csv
import math
import tempfile
import unittest
import wave
from pathlib import Path
from unittest.mock import patch

try:
    import numpy as np
    from experiments import c01_frozen_model as c
except ModuleNotFoundError as error:
    if error.name not in {"numpy", "scipy", "sklearn"}:
        raise
    c = None


@unittest.skipIf(c is None, "needs experiments/c01_requirements.txt")
class FrozenStressTest(unittest.TestCase):
    def test_constant_guesses_win_on_prevalence_alone(self):
        home = np.repeat(np.arange(16), 10)
        vocal = np.zeros(len(home), dtype=int)
        background = np.ones(len(home), dtype=int)
        # B/F/I counts alternate between 8/1/1 and 7/2/1. Both arms ignore all clips.
        y = np.tile([0] * 8 + [1, 2] + [0] * 7 + [1, 1, 2], 8)
        result = c.evaluate(vocal, background, y, home)
        self.assertEqual(result["verdict"], "supported within scope")
        self.assertEqual(result["mean_advantage"], 0.6)
        self.assertEqual(result["mean_advantage_ci95"], [0.545, 0.655])
        tied = np.tile([0] * 4 + [1] * 4 + [2, 2], 16)
        self.assertEqual(c.evaluate(vocal, background, tied, home)["verdict"], "inconclusive")
        self.assertEqual(c.evaluate(vocal, vocal, y, home)["verdict"], "inconclusive")

    def test_a_skewed_zero_mean_can_give_a_degenerate_interval(self):
        # Independent homes have d = +0.1 with probability 0.9, else -0.9.
        # Enumerate the exact binomial weights for every possible number of losses.
        home = np.repeat(np.arange(16), 10)
        y = np.tile([0] * 8 + [1, 2], 16)
        positive = negative = 0.0
        for losses in range(17):
            vocal = (y + 1) % 3
            background = vocal.copy()
            for i in range(16):
                start = 10 * i
                if i < losses:
                    background[start:start + 9] = y[start:start + 9]
                else:
                    vocal[start] = y[start]
            result = c.evaluate(vocal, background, y, home)
            probability = math.comb(16, losses) * 0.1 ** losses * 0.9 ** (16 - losses)
            if result["verdict"] == "supported within scope":
                positive += probability
            elif result["verdict"] == "contradicted":
                negative += probability
            if losses == 0:
                self.assertEqual(result["mean_advantage_ci95"], [0.1, 0.1])
        self.assertAlmostEqual(positive, 0.9 ** 16)
        self.assertAlmostEqual(negative, 0.0032967514406683023)

    def test_padding_predicts_the_label_with_an_identical_tone(self):
        # Both collections use the same label-dependent cutting rule. Every signal
        # is 150 ms of 500 Hz tone. Only the surrounding noise duration varies by label.
        rng = np.random.default_rng(20261222)
        tone = 6000 * np.sin(2 * np.pi * 500 * np.arange(1200) / 8000)
        train, new = [], []
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            for split in ("train", "new"):
                (root / split).mkdir()
                for h in range(16):
                    owner, cat = f"{split}_h{h}", f"{split}_c{h}"
                    for i in range(12):
                        label, size = "BFI"[i % 3], (2000, 4000, 8000)[i % 3]
                        name = f"c{h}-{i}.wav"
                        samples = rng.normal(0, 300, 8000 + size)
                        start = 4000 + size // 2 - len(tone) // 2
                        samples[start:start + len(tone)] += tone
                        with wave.open(str(root / split / name), "wb") as stream:
                            stream.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
                            stream.writeframes(samples.astype("<i2").tobytes())
                        if split == "train":
                            train.append((name, label, owner, (cat, label, "1")))
                        else:
                            new.append((name, owner, cat, label))
            path = root / "manifest.csv"
            with path.open("w", newline="") as stream:
                csv.writer(stream).writerows([c.COLUMNS, *new])
            # Only replace the pinned CatMeows admission step with synthetic training rows.
            with patch.object(c, "admit", return_value=(train, 0)):
                result = c.run(root / "train", root / "new", path)
        for version in ("frozen_pipeline", "each_cats_mean_removed"):
            row = result[version]
            self.assertEqual(row["verdict"], "supported within scope")
            self.assertEqual(sum(h["vocal_correct"] for h in row["households"]), 192)
            self.assertGreater(row["mean_advantage"], 0.5)
