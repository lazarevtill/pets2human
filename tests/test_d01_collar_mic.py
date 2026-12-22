"""Synthetic checks for the D01 collar-microphone comparison. No recordings are used."""

import hashlib
import io
import random
import struct
import tempfile
import unittest
import zipfile
from pathlib import Path

try:
    import numpy as np
    from experiments import d01_collar_mic as cm
    from experiments.d01.inputs import RATE, SEED, Session
except ModuleNotFoundError:
    np = None


@unittest.skipIf(np is None, "needs experiments/d01/requirements.txt")
class CollarMic(unittest.TestCase):
    def test_reserved_dates_come_first(self):
        rows = [{"ID_dog": str(d), "Recording_date": f"2026-01-{d % 11 + 1:02d}"} for d in range(1, 18)]
        days = sorted({r["Recording_date"] for r in rows})
        random.Random(SEED).shuffle(days)
        order = cm.dog_order(rows)
        self.assertEqual(sorted(order), list(range(1, 18)))
        first = {r["Recording_date"] for r in rows if int(r["ID_dog"]) == order[0]}
        self.assertEqual(first, {days[4]})
        self.assertEqual({rows[d - 1]["Recording_date"] for d in order[-3:]} <= set(days[:4]), True)
        self.assertEqual(cm.list_digest([1, 12]), hashlib.sha256(b"P-01,P-12").hexdigest())

    def test_member_crc_is_checked_and_bad_copies_removed(self):
        payload = bytes(range(256)) * 400
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("a/P-01/Audios/P-01-M1.WAV", payload)
        info = zipfile.ZipFile(buffer).infolist()[0]
        raw = buffer.getvalue()
        start = info.header_offset + 30 + sum(struct.unpack("<HH", raw[info.header_offset + 26:info.header_offset + 30]))
        data = raw[start:start + info.compress_size]
        self.assertEqual(list(cm.collar_members([info])), [1])
        with tempfile.TemporaryDirectory() as tmp:
            good = Path(tmp) / "good.wav"
            cm.write_member([data[:100], data[100:]], info, good)
            self.assertEqual(good.read_bytes(), payload)
            cm.verified(info, good)
            bad = Path(tmp) / "bad.wav"
            info.CRC ^= 1
            with self.assertRaises(ValueError):
                cm.verified(info, good)
            with self.assertRaises(ValueError):
                cm.write_member([data], info, bad)
            self.assertFalse(bad.exists())

    def test_alignment_finds_the_cut_and_rejects_unrelated_audio(self):
        rng = np.random.default_rng(0)
        collar = rng.exponential(size=3000) ** 3
        room = collar[700:1900] + 0.3 * rng.exponential(size=1200)
        lag, ratio, ok = cm.align(collar, room)
        self.assertEqual((lag, ok), (700, True))
        self.assertGreater(ratio, 2)
        lag, ratio, ok = cm.align(rng.exponential(size=3000), rng.exponential(size=1200))
        self.assertFalse(ok)

    def test_onset_envelope_keeps_only_rises(self):
        np.testing.assert_allclose(cm.onset(np.array([1.0, 10.0, 1.0, 100.0])), [0, 1, 0, 2], atol=1e-5)

    def test_chance_corrected_score(self):
        self.assertEqual(cm.chance_score(np.array([[5, 0, 0], [1, 4, 4]])), 1.0)
        self.assertEqual(cm.chance_score(np.array([[1, 4, 4], [1, 4, 4]])), 0.0)
        self.assertEqual(cm.chance_score(np.array([[5, 0, 0], [5, 0, 0]])), 0.0)
        self.assertLess(cm.chance_score(np.array([[0, 5, 5], [2, 3, 3]])), 0)

    def test_periodicity_finds_breaths_and_ignores_trends(self):
        t = np.arange(cm.WIN) / 100
        windows = np.stack([1 + np.sin(2 * np.pi * 5 * t), np.ones(cm.WIN), t, np.cos(2 * np.pi * 0.2 * t)])
        value, lag = cm.periodicity(windows)
        self.assertEqual(lag[0], 20)
        self.assertGreater(value[0], 0.8)
        self.assertEqual(value[1:].tolist(), [-1.0, -1.0, -1.0])

    def test_windows_inside_pants_and_away_from_any_label(self):
        s = 1_000_000
        pant, free, span = cm.window_starts([(0, 3_200_000)], [(0, 3_200_000)], 0, 9 * s)
        self.assertEqual(span, 1_500_000)
        self.assertEqual(pant, [0, 1_500_000])
        self.assertEqual(free, [4_500_000, 6_000_000, 7_500_000])

    def test_verdicts(self):
        self.assertEqual(cm.primary_verdict(0.2, [0.05, 0.3], 13, 8), "supported")
        self.assertEqual(cm.primary_verdict(0.05, [0.01, 0.09], 13, 8), "contradicted")
        self.assertEqual(cm.primary_verdict(0.05, [-0.1, 0.2], 13, 8), "inconclusive")
        self.assertEqual(cm.primary_verdict(0.3, [0.2, 0.4], 5, 8), "inconclusive (too few aligned dogs)")
        diff = {"mean": 0.3, "ci95": [0.1, 0.5]}
        self.assertEqual(cm.breath_verdict([0.6, 0.7, 0.2], diff, [0.3, 0.7]), "recoverable")
        self.assertEqual(cm.breath_verdict([0.1, 0.1], {"mean": 0, "ci95": [-1, 1]}, [0, 0.2]), "not recoverable")
        np.testing.assert_allclose(cm.date_interval([0.4, 0.4, 0.4], ["a", "b", "b"]), [0.4, 0.4])

    def test_session_on_synthetic_audio(self):
        rng = np.random.default_rng(1)
        seconds, offset = 60, 3
        pants = [(5_000_000, 8_000_000), (20_000_000, 23_000_000), (40_000_000, 44_000_000)]
        t = np.arange((seconds + 2 * offset) * RATE) / RATE
        breaths = (1 + 0.9 * np.sin(2 * np.pi * 4 * t)) * rng.normal(size=len(t))
        burst = np.zeros(len(t), bool)
        for a, b in pants:
            burst[(t >= offset + a / 1e6) & (t < offset + b / 1e6)] = True
        knocks = np.zeros(len(t))  # short sounds both microphones hear, as in real play
        for at in rng.uniform(0, seconds + 2 * offset - 1, 40):
            knocks[int(at * RATE):int((at + 0.05) * RATE)] = 3
        knocks *= rng.normal(size=len(t))
        collar = 0.05 * rng.normal(size=len(t)) + burst * breaths + knocks
        room = (0.05 * rng.normal(size=len(t)) + 0.005 * burst * breaths + knocks)[offset * RATE:(offset + seconds) * RATE]
        session = Session("d", 1, "x.wav", pants, [(30_000_000, 31_000_000)])
        info, part = cm.session_parts(room, collar.astype(np.float32), session, pants)
        self.assertTrue(info["aligned"])
        self.assertEqual(info["cover"], 1.0)
        dog = cm.merge([part, part])
        self.assertEqual(dog["collar"]["frames"].shape, (2, 2, 3))
        self.assertGreater(cm.chance_score(dog["collar"]["frames"][0]), cm.chance_score(dog["room"]["frames"][0]) + 0.2)
        self.assertEqual(int(dog["is_pant"].sum()), 2 * (2 + 2 + 2))
        result = cm.breath_summary([dog], ["d"], False)
        self.assertEqual(result["dogs"], 1)
        self.assertGreater(result["collar"]["mean_share"], 0.5)
        self.assertAlmostEqual(result["collar"]["median_rate_hz"], 4, delta=0.3)


if __name__ == "__main__":
    unittest.main()
