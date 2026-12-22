"""Synthetic checks for experiments/d01_blind_replay.py; no animal data."""

import importlib.util
import io
import random
import tempfile
import unittest
import wave
import zipfile
from pathlib import Path
from unittest import mock

try:
    import numpy as np
    from experiments import d01_blind_replay as r
except ImportError:
    np = None


@unittest.skipIf(np is None, "needs experiments/d01_blind_replay_requirements.txt")
class BlindReplay(unittest.TestCase):
    def test_allocation_is_two_two_rest_and_repeatable(self):
        dates = [f"2025-01-{d:02d}" for d in range(1, 12)] * 2
        a = r.allocate(dates)
        self.assertEqual(a, r.allocate(reversed(dates)))
        self.assertEqual(sorted(list(a.values()).count(k) for k in ("development", "validation", "test")), [2, 2, 7])

    def test_top_fifth_rounds_up_and_prefers_earlier_ties(self):
        m = r.select(np.array([1.0, 5, 5, 5, 0, 0, 0, 0, 0, 0, 0]))  # ceil(2.2) = 3
        self.assertEqual(np.flatnonzero(m).tolist(), [1, 2, 3])
        m = r.select(np.array([2.0, 2, 2, 2, 2, 2, 2, 2, 2, 2]))
        self.assertEqual(np.flatnonzero(m).tolist(), [0, 1])

    def test_bridging_then_minimum_length(self):
        mask = np.array([1, 1, 0, 0, 1, 0, 0, 0, 1, 1, 1, 0, 1, 0, 0, 0, 0, 1, 1], bool)
        # 0-1 + gap 2 + 4 -> 0..4; gap 3 stays; 8-10 + gap 1 + 12 -> 8..12; 17-18 too short
        self.assertEqual(r.segments(mask, 0.02), [(0.0, 5 * 0.02), (8 * 0.02, 13 * 0.02)])
        self.assertEqual(r.segments(np.zeros(5, bool), 0.02), [])

    def test_band_energy_tracks_frequency(self):
        sr = 48000
        t = np.arange(sr) / sr
        e_hi, _, n = r.energies(np.sin(2 * np.pi * 4000 * t), sr)
        e_lo, _, _ = r.energies(np.sin(2 * np.pi * 500 * t), sr)
        self.assertEqual((n, len(e_hi["band"])), (960, 50))
        self.assertGreater(e_hi["band"].sum() / e_hi["broadband"].sum(), 0.99)
        self.assertLess(e_lo["band"].sum() / e_lo["broadband"].sum(), 1e-3)

    def test_matching_needs_both_edges_and_is_maximal(self):
        refs = [(1.0, 2.0), (1.05, 2.05)]
        props = [(1.0, 2.0), (0.92, 1.92)]  # first-fit pairs 0 with ref 0 and strands 1
        self.assertEqual(r.match_hk(props, refs), 2)
        self.assertEqual(r.match_kuhn(props, refs), 2)
        self.assertEqual(r.match_hk([(1.0, 2.11)], refs[:1]), 0)  # offset off by 110 ms
        self.assertEqual(r.match_hk([(1.1, 2.1)], refs[:1]), 1)  # exactly 100 ms is inclusive

    def test_two_matchers_agree_on_random_intervals(self):
        rng = random.Random(3)
        for _ in range(200):
            refs = [(a, a + rng.uniform(0.05, 0.5)) for a in (rng.uniform(0, 5) for _ in range(rng.randint(0, 15)))]
            props = [(a, a + rng.uniform(0.05, 0.5)) for a in (rng.uniform(0, 5) for _ in range(rng.randint(0, 15)))]
            self.assertEqual(r.match_hk(props, refs), r.match_kuhn(props, refs))

    def test_human_padding_is_closed(self):
        humans = [(5.0, 6.0)]
        self.assertEqual(r.clear_of([(4.0, 4.9), (6.1, 7.0), (4.0, 4.89), (6.11, 7.0)], humans), [(4.0, 4.89), (6.11, 7.0)])

    def test_date_interval_and_decision(self):
        lo, hi = r.date_interval([[0.1, 0.1], [0.1]])
        self.assertAlmostEqual(lo, 0.1)
        self.assertAlmostEqual(hi, 0.1)
        lo, hi = r.date_interval([[-0.2], [0.0, 0.0], [0.3]])
        self.assertLess(lo, 0)
        self.assertGreater(hi, 0)
        self.assertEqual(r.decide(0.01, 0.2, 0.1, [0.1, 0.1], 0.3, 0.1), "gain")
        self.assertEqual(r.decide(0.01, 0.2, 0.1, [0.1, -0.1], 0.3, 0.1), "inconclusive")
        self.assertEqual(r.decide(-0.3, -0.01, 0.1, [0.1, 0.1], 0.3, 0.1), "contradicted")
        self.assertEqual(r.decide(-0.1, 0.1, 0.1, [0.1, 0.1], 0.3, 0.1), "inconclusive")

    def test_agreement_rule(self):
        alloc = dict(r.EXPECTED_ALLOC)
        self.assertEqual(r.agreement(alloc, {"band": 19, "broadband": 10}, -0.01, 0.02, "inconclusive"), "reproduced")
        self.assertEqual(r.agreement(alloc, {"band": 20, "broadband": 12}, -0.01, 0.02, "inconclusive"), "not reproduced")
        self.assertEqual(r.agreement(alloc, {"band": 17, "broadband": 12}, 0.001, 0.02, "gain"), "not reproduced")
        other = {**alloc, "test": (12, 856)}
        self.assertEqual(r.agreement(other, {"band": 17, "broadband": 12}, -0.01, 0.02, "inconclusive"), "not reproduced")

    def test_reuse_screen_flags_copies_across_sessions_only(self):
        g = np.random.default_rng(0)
        a, b = g.random(600), g.random(600)
        b[200:500] = a[100:400]  # copied stretch, offset by two windows' steps
        self.assertGreater(r.reuse_flags([a, b])["flagged_window_pairs"], 0)
        self.assertEqual(r.reuse_flags([np.concatenate([a, a])])["flagged_window_pairs"], 0)  # same session
        self.assertEqual(r.reuse_flags([g.random(600), g.random(600)])["flagged_window_pairs"], 0)


    @unittest.skipIf(importlib.util.find_spec("soundfile") is None, "needs soundfile")
    def test_whole_run_on_synthetic_archives(self):
        """Eleven one-dog days, loud 2-8 kHz bursts annotated as pants, then the full pipeline."""
        sr, g = 48000, np.random.default_rng(1)
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            meta = ["Audio_file;ID_dog;Recording_date;Microphone"]
            with zipfile.ZipFile(tmp / "03", "w") as za, zipfile.ZipFile(tmp / "04", "w") as zt:
                for k in range(11):
                    stem = f"P-{k:02d}-S-P_1"
                    meta.append(f"{stem}.wav;{k:02d};2025-01-{k + 1:02d};mic")
                    x = 0.01 * g.standard_normal(6 * sr)
                    rows = ["tmin\ttier\ttext\ttmax", "0.100000\tnoise\tHuman\t0.300000"]
                    for a in (0.6 + 0.07 * k, 2.2 + 0.09 * k, 5.4 - 0.08 * k):  # apart, distinct envelopes
                        t = np.arange(int(0.4 * sr)) / sr
                        x[int(a * sr):int(a * sr) + len(t)] += 0.5 * np.sin(2 * np.pi * 4000 * t)
                        rows.append(f"{a:.6f}\tcalls\tPant\t{a + 0.4:.6f}")
                    buf = io.BytesIO()
                    with wave.open(buf, "wb") as w:
                        w.setnchannels(1), w.setsampwidth(2), w.setframerate(sr)
                        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())
                    za.writestr(f"03 Play session recordings/P-{k:02d}/{stem}.wav", buf.getvalue())
                    zt.writestr(f"04 Annotations/SecondLayer/{stem}.Table", "\r\n".join(rows) + "\r\n")
                    zt.writestr(f"04 Annotations/FirstLayer/{stem}.Table.1.selections.txt", "x")
            (tmp / "05").write_text("\n".join(meta) + "\n")
            (tmp / "07").write_text("readme")
            files = [str(tmp / n) for n in ("03", "04", "05", "07")]
            digests = dict(zip(("audio", "annotations", "metadata", "readme"), map(r.md5, files)))
            with mock.patch.object(r, "MD5", digests):
                out = r.run(*files)
        self.assertEqual(out["admission"]["reuse_screen"]["flagged_window_pairs"], 0)
        test = out["splits"]["test"]
        self.assertEqual((test["dogs"], test["pants"], test["dates"]), (7, 21, 7))
        self.assertTrue(all(s["recount_agrees"] for s in out["splits"].values()))
        self.assertEqual(test["pooled"]["band/primary"]["tp"], 21)  # the bursts are the loudest band frames
        self.assertEqual(out["replay"]["agreement"], "not reproduced")  # synthetic allocation differs
        self.assertNotIn("2025", str(out))  # no dates leak into the output


if __name__ == "__main__":
    unittest.main()
