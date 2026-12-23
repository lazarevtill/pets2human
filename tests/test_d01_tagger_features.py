"""Synthetic tests only. No animal recording is used."""

import importlib.util
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

NEEDED = ("numpy", "scipy", "sklearn", "soundfile")
READY = all(importlib.util.find_spec(m) for m in NEEDED)
if READY:
    import numpy as np

    from experiments import d01_tagger_features as tf
    from experiments.d01.inputs import FRAME


def interval(mean, lo, hi):
    return dict(mean=mean, ci95=[lo, hi])


def fake_rows(signal, seed=0, n=300):
    """12 dogs on 6 dates; feature 0 of each set follows the pant label with the given strength."""
    rng, rows = np.random.default_rng(seed), []
    for dog in range(12):
        pant, voiced = np.arange(n) // 20 % 2 == 1, rng.random(n) < 0.2   # half a session is 3.75 cycles
        x = {k: rng.normal(size=(n, 3)).astype(np.float32) for k in ("tagger", "logmel", "short")}
        for k in x:
            x[k][:, 0] += signal[k] * pant
            x[k][:, 1] += 3 * voiced
        rows.append(dict(x, dog=dog, day=f"d{dog // 2}", pant=pant, voiced=voiced, growl=voiced & ~pant,
                         first=pant ^ (rng.random(n) < 0.1), away=np.arange(n) > 40, reserved=dog > 3,
                         events=dict(pants=6, voiced=12, growls=4)))
    return rows


class FakeTagger:
    def raw(self, x, name):
        return x[:, 0] if name == "Pant" else x[:, 1]


@unittest.skipUnless(READY, "needs the packages of d01_learned_frames_requirements.txt")
class Features(unittest.TestCase):
    def test_every_window_fits_and_the_next_would_not(self):
        for samples in (48_000 * 3, 48_000 * 3 + 959, 50_000, 46_799, 47_000):
            n = tf.moments(samples)
            fits = [k for k in range(100) if (5 * k + 48) * FRAME <= samples and 1600 * k + 15_600 <= samples // 3]
            self.assertEqual(n, len(fits))

    def test_window_statistics(self):
        mel = np.random.default_rng(1).normal(size=(120, 40))
        x = tf.window_features(mel, 3)
        part = mel[10:58]                       # moment 2 starts at frame 10
        expected = [part.mean(0), part.std(0), np.abs(np.diff(part, axis=0)).mean(0), part[19:30].mean(0)]
        np.testing.assert_allclose(x[2], np.hstack(expected))
        self.assertEqual(x.shape, (3, 160))

    def test_label_time_is_the_middle_frame(self):
        k = np.arange(7)
        np.testing.assert_array_equal(k * tf.HOP * 20_000 + tf.LABEL_AT, (k * tf.HOP + tf.WIDTH // 2) * 20_000 + 10_000)

    def test_short_context_equals_pr44(self):
        samples = np.random.default_rng(2).normal(size=FRAME * 60)
        expected = tf.lf.features(tf.lf.spectra(samples), tf.lf.mel_filters())
        np.testing.assert_allclose(tf.short_context(tf.logmel(samples)), expected)

    def test_scaling_ignores_the_recording_level(self):
        x = np.random.default_rng(3).normal(size=50_000)
        np.testing.assert_allclose(tf.scaled(x), tf.scaled(0.001 * x))
        self.assertLessEqual(np.abs(tf.scaled(x)).max(), 1)

    @unittest.skipUnless(os.environ.get("YAMNET_DIR"), "set YAMNET_DIR to the folder with yamnet.tflite")
    def test_raw_scores_match_the_released_output(self):
        tagger = tf.Tagger(Path(os.environ["YAMNET_DIR"]))
        rng, out = np.random.default_rng(4), tagger.model.get_output_details()[0]["index"]
        for level in (0.001, 0.05, 0.3):
            tone = np.sin(np.arange(15_600) * rng.uniform(0.05, 0.5))
            e = tagger.embed(np.clip(level * (tone + rng.normal(size=15_600)), -1, 1))
            released = tagger.model.get_tensor(out)[0]
            raw = e @ tagger.weights.T + tagger.biases
            inside = np.abs(raw) < 4            # the file's own rounding step is 0.35 in raw units
            self.assertLess(np.abs(1 / (1 + np.exp(-raw[inside])) - released[inside]).max(), 0.06)
        self.assertEqual(tagger.names[40], "Pant")


@unittest.skipUnless(READY, "needs the packages of d01_learned_frames_requirements.txt")
class Scoring(unittest.TestCase):
    def test_verdict_table(self):
        d, null = interval(0.08, 0.02, 0.12), interval(0.00, -0.03, 0.03)
        self.assertEqual(tf.verdict(d, null, True), "supported")
        self.assertEqual(tf.verdict(d, null, False), "inconclusive")
        self.assertEqual(tf.verdict(interval(0.04, 0.01, 0.06), null, True), "inconclusive")
        self.assertEqual(tf.verdict(null, null, True), "contradicted")
        self.assertEqual(tf.verdict(null, d, True), "inconclusive")
        self.assertEqual(tf.verdict(null, null, False), "inconclusive")

    def test_no_date_is_scored_by_a_model_that_heard_it(self):
        rows, seen = fake_rows(dict(tagger=1, logmel=1, short=1)), []

        def spy(train):
            days = {t["day"] for t in train}
            seen.append(days)
            return lambda x: np.zeros(len(x)), {}

        tf.held_out(rows, "pant", ("tagger",), spy)
        every = {r["day"] for r in rows}
        self.assertEqual([every - s for s in seen], [{d} for d in sorted(every)])

    def test_saved_steps_are_reused_only_for_the_same_data_and_settings(self):
        rows, calls = fake_rows(dict(tagger=1, logmel=1, short=1)), []

        def mean_model(train):
            calls.append(1)
            level = float(np.mean([t["x"].mean() for t in train]))
            return lambda x: x[:, 0] + level, {"convergence_warnings": 1}

        with tempfile.TemporaryDirectory() as folder:
            run = lambda r=rows: tf.held_out(r, "pant", ("tagger",), mean_model, Path(folder), "arm")
            first, again = run(), run()
            self.assertEqual((len(calls), first[1], again[1]), (6, 6, 6))
            for a, b in zip(first[0], again[0]):
                np.testing.assert_array_equal(a, b)
            changed = [dict(r) for r in rows]
            changed[5] = dict(rows[5], pant=~rows[5]["pant"])
            with self.assertRaisesRegex(ValueError, "other data, code or settings"):
                run(changed)
            with mock.patch.object(tf, "ROUNDS", 7), self.assertRaisesRegex(ValueError, "other data, code or settings"):
                run()

    def run_all(self, signal):
        rows = fake_rows(signal)
        with mock.patch.object(tf, "ROUNDS", 10):       # the scored run uses 200
            p, _ = tf.predictions(rows, FakeTagger())
        return tf.summarize(rows, p)

    def test_planted_gain_is_supported_and_no_gain_is_not(self):
        out = self.run_all(dict(tagger=2.5, logmel=0.8, short=0.3))
        self.assertEqual(out["verdict"], "supported")
        self.assertTrue(out["voiced_control"]["passed"] and out["controls"]["shifted_labels"]["passed"])
        self.assertGreater(out["secondary"]["window_minus_short_context"]["mean"], 0.05)
        self.assertGreater(out["secondary"]["growl_class_growls_against_pants"]["mean"], 0.8)  # 0.89 expected: a fifth of pants are voiced
        self.assertEqual(out["secondary"]["reserved_dogs"]["difference"]["dogs"], 8)
        same = self.run_all(dict(tagger=1.5, logmel=1.5, short=1.5))
        self.assertEqual(same["verdict"], "contradicted")


if __name__ == "__main__":
    unittest.main()
