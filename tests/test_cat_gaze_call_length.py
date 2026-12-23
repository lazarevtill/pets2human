"""Checks for experiments/cat_gaze_call_length.py on synthetic data only."""

import random
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    import numpy as np
    import scipy  # noqa: F401
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy", "scipy"}:
        raise
    raise unittest.SkipTest("needs numpy and scipy") from exc

from experiments import cat_gaze_call_length as m

VERSIONS = sorted(c + d for c in m.AUDITORY for d in "123")


def synthetic_trials(seed=3, homes=13, cats=24):
    """One trial per call type per cat, recordings drawn at random within type."""
    rng = random.Random(seed)
    return [{"cat": f"c{c}", "home": f"h{c % homes}", "category": cat, "version": f"{cat}{rng.randint(1, 3)}",
             "gaze": rng.uniform(0, 20)} for c in range(cats) for cat in m.AUDITORY]


class Statistics(unittest.TestCase):
    def test_stratified_rho_is_the_mean_of_within_stratum_rhos(self):
        rng = np.random.default_rng(0)
        x, y = rng.normal(size=12), rng.normal(size=12)
        strata = [0] * 6 + [1] * 6
        want = np.mean([m.stats.spearmanr(x[:6], y[:6])[0], m.stats.spearmanr(x[6:], y[6:])[0]])
        self.assertAlmostEqual(m.strat_rho(x, y, strata), want, places=12)

    def test_exact_test_counts_and_extremes(self):
        x = np.arange(12.0)
        strata = [0] * 6 + [1] * 6
        out = m.exact_test(x, x, strata)
        self.assertEqual(out["permutations"], 720 * 720)
        self.assertEqual(out["rho"], 1.0)
        self.assertAlmostEqual(out["p_two_sided"], 2 / 518_400, places=4)
        types = [0, 0, 0, 1, 1, 1, 2, 2, 2, 3, 3, 3]
        self.assertEqual(m.exact_test(x, -x, types)["permutations"], 1296)
        self.assertEqual(m.exact_test(x, -x, types)["rho"], -1.0)

    def test_null_is_centred_and_a_weak_link_is_not_significant(self):
        x = np.array([1, 2, 3, 4, 5, 6] * 2, float)
        y = np.array([3, 1, 5, 2, 6, 4] * 2, float)
        null = m.null_values(x, y, [0] * 6 + [1] * 6)
        self.assertAlmostEqual(float(null.mean()), 0.0, places=12)
        self.assertGreater(m.exact_test(x, y, [0] * 6 + [1] * 6)["p_two_sided"], 0.05)


class AudioMeasures(unittest.TestCase):
    def test_tone_in_silence(self):
        rate = 16_000
        t = np.arange(int(0.5 * rate)) / rate
        sound = np.concatenate([np.zeros(rate // 2), 0.5 * np.sin(2 * np.pi * 440 * t), np.zeros(rate)])
        sound += np.random.default_rng(1).normal(scale=1e-5, size=sound.size)
        out = m.measures(sound, rate)
        self.assertAlmostEqual(out["file_s"], 2.0)
        self.assertAlmostEqual(out["active_s_30"], 0.5, delta=0.011)
        self.assertAlmostEqual(out["level_db"], 20 * np.log10(0.5 / np.sqrt(2)), delta=0.1)
        self.assertLessEqual(out["active_s_20"], out["active_s_30"])
        self.assertLessEqual(out["active_s_30"], out["active_s_40"])
        stereo = np.stack([sound, sound], axis=1)
        self.assertAlmostEqual(m.measures(stereo, rate)["active_s_30"], out["active_s_30"])

    def test_file_names_map_to_versions(self):
        self.assertEqual(m.version_of("Hiss 2.wav"), "hiss2")
        self.assertEqual(m.version_of("stimuli/Purr3.mp3"), "purr3")
        self.assertIsNone(m.version_of("purr_10.wav"))
        self.assertIsNone(m.version_of("trill1_v3.wav"))
        self.assertIsNone(m.version_of("meow1.wav"))


class Ratings(unittest.TestCase):
    def test_rating_ids_map_or_refuse(self):
        lines = ["ID;rater;category;valence;intensity;;"]
        for v in VERSIONS:
            for r in range(6):
                lines.append(f"{v[0].upper()}{v[-1]};rater{r};{v[:-1]};4;{r % 7 + 1},5;;")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "v.csv"
            path.write_text("\n".join(lines + [";;;;;;"]), encoding="utf-8")
            out, reason = m.intensity_by_version(path, VERSIONS)
            self.assertIsNone(reason)
            self.assertEqual(out["hiss2"], (np.mean([1.5, 2.5, 3.5, 4.5, 5.5, 6.5]), 6))
            path.write_text("\n".join(lines[:-6]), encoding="utf-8")
            self.assertIsNone(m.intensity_by_version(path, VERSIONS)[0])


class Digests(unittest.TestCase):
    def test_blocked_study_does_not_open_tables_or_audio(self):
        with self.assertRaisesRegex(SystemExit, "S79 supplement 12"):
            m.run(None, None)
        with self.assertRaisesRegex(SystemExit, "S79 supplement 12"):
            m.audio_table(None)

    @mock.patch.object(m, "require_audio_basis", return_value=None)
    def test_run_stops_on_a_ratings_or_audio_digest_mismatch(self, _basis):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "validation_auditory.csv").write_text("not the pinned file")
            with self.assertRaisesRegex(ValueError, "validation_auditory.csv is not the pinned input"):
                m.run(tmp, tmp)
        rows = synthetic_trials()
        audio = {v: {"sha256": "0" * 64} for v in VERSIONS}
        with tempfile.TemporaryDirectory() as tmp, \
                mock.patch.object(m, "scores_and_trials", return_value=(rows, m.version_scores(rows))), \
                mock.patch.object(m, "audio_table", return_value=audio):
            with self.assertRaisesRegex(ValueError, "audio file set is not the pinned input"):
                m.run(tmp, tmp)


class Outcome(unittest.TestCase):
    def test_home_bootstrap_and_leave_one_out_run(self):
        rows = synthetic_trials()
        scores = m.version_scores(rows)
        self.assertEqual(set(scores), set(VERSIONS))
        x = {v: float(i) for i, v in enumerate(VERSIONS)}
        boot = m.home_bootstrap(rows, x, draws=300)
        self.assertLessEqual(boot["ci95"][0], boot["ci95"][1])
        self.assertEqual(m.leave_one_home_out(rows, x)["sets"] <= 13, True)

    def test_planted_length_effect_is_found(self):
        rows = synthetic_trials(seed=5, cats=240, homes=40)
        length = {v: float(i) for i, v in enumerate(VERSIONS)}
        for t in rows:  # gaze rises steeply with length, within every call type
            t["gaze"] = np.exp(0.5 * length[t["version"]]) - 1
        scores = m.version_scores(rows)
        valence = [m.VALENCE[v[:-1]] for v in VERSIONS]
        out = m.exact_test([length[v] for v in VERSIONS], [scores[v] for v in VERSIONS], valence)
        self.assertEqual(out["rho"], 1.0)
        self.assertEqual(m.verdict(out), "supported: length is a plausible explanation")


if __name__ == "__main__":
    unittest.main()
