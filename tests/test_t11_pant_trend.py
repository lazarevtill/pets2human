import hashlib
import random
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

try:
    import numpy as np

    from experiments import t11_pant_trend as t
except ImportError:
    t = None

try:
    from scipy.stats import kendalltau
except ImportError:
    kendalltau = None


def session(day, dog, pant_shares, voiced_per_block=(), end=None):
    """Synthetic session with 30 s blocks after the first 60 s: pant from each block start."""
    events = [(0.0, 50.0, "Pant"), (5.0, 6.0, "Growl")]  # inside the dropped first minute
    for i, share in enumerate(pant_shares):
        a = 60 + 30 * i
        if share:
            events.append((a, a + 30 * share, "Pant"))
        for j in range(voiced_per_block[i] if voiced_per_block else 0):
            events.append((a + 1 + j, a + 1.5 + j, "Bark/yelp"))
    return {"day": day, "dog": dog, "cut": False, "events": events,
            "end": end or 60 + 30 * len(pant_shares)}


@unittest.skipIf(t is None, "needs experiments/t11_pant_trend_requirements.txt")
class PantTrend(unittest.TestCase):
    def test_blocks_skip_the_first_minute_and_keep_a_half_block(self):
        events = [(60, 75, "Pant"), (70, 80, "Pant"), (61, 62, "Whine"), (95, 96, "Growl"),
                  (100, 101, "Cough/woof"), (130, 136, "Human"), (150, 160, "Pant")]
        rows = t.blocks(events, 165.0)  # 60-90, 90-120, 120-150, 150-165 (15 s kept)
        self.assertEqual(len(rows), 4)
        self.assertAlmostEqual(rows[0][0], 20 / 30)  # overlapping pants counted once
        self.assertEqual([round(r[1] * 30, 6) for r in rows[:3]], [1, 1, 0])  # cough is not voiced
        self.assertAlmostEqual(rows[2][2], 6 / 30)
        self.assertAlmostEqual(rows[3][0], 10 / 15)
        self.assertEqual(len(t.blocks(events, 164.0)), 3)  # 14 s remainder dropped
        self.assertEqual(len(t.blocks(events, 155.0, 20.0)), 5)  # 15 s >= 10 s kept with 20 s blocks

    def test_session_end_rule(self):
        self.assertEqual(t.session_end(400.0, 258.0), (258.0, True))
        self.assertEqual(t.session_end(400.0, 341.0), (400.0, False))

    def test_tau_b_matches_scipy_and_constant_is_zero(self):
        self.assertEqual(t.tau_b([0, 0, 0, 0]), 0.0)
        self.assertEqual(t.tau_b([1, 2, 3]), 1.0)
        if kendalltau is None:
            self.skipTest("scipy not installed")
        rng = random.Random(1)
        for _ in range(200):
            y = [rng.choice([0, 0, 0.2, 0.5, 1]) for _ in range(rng.randint(3, 15))]
            if len(set(y)) > 1:
                self.assertAlmostEqual(t.tau_b(y), kendalltau(range(len(y)), y).statistic)

    def test_sign_flip_exact_and_drawn(self):
        self.assertEqual(t.sign_flip([1.0] * 5), 2 / 32)
        self.assertEqual(t.sign_flip([1.0, -1.0]), 1.0)
        p = t.sign_flip([1.0] * 17, draws=20_000)  # exact value 2 / 2**17
        self.assertLess(p, 0.001)
        self.assertGreater(t.sign_flip([1.0, -1.0] * 9, draws=2_000), 0.9)

    def test_rising_pants_with_flat_voiced_sounds_are_supported(self):
        rng = random.Random(2)
        sessions = []
        for dog in range(12):
            for k in range(2):
                shares = sorted(rng.uniform(0, 0.8) for _ in range(6))
                voiced = [rng.randint(0, 3) for _ in range(6)]
                sessions.append(session(f"d{dog % 6}", f"g{dog}", shares, voiced))
        result = t.analyse(sessions)
        self.assertEqual(result["counts"]["sessions"], 24)
        self.assertEqual(result["pant"]["mean"], 1.0)
        self.assertEqual(t.verdict(result)["verdict"], "supported within scope")
        self.assertFalse(t.verdict(result)["human_trend_live_rival"])  # no human sound at all

    def test_shared_rise_is_not_supported_and_flat_pants_fail(self):
        shared = [session(f"d{i % 6}", f"g{i}", [0.1, 0.2, 0.3, 0.4], [0, 1, 2, 3]) for i in range(10)]
        result = t.analyse(shared)
        self.assertEqual(result["difference"]["mean"], 0.0)
        self.assertEqual(t.verdict(result)["verdict"], "contradicted at this scale")
        rng = random.Random(3)
        flat = [session(f"d{i % 6}", f"g{i}", [rng.choice([0.2, 0.4]) for _ in range(5)]) for i in range(10)]
        self.assertNotEqual(t.verdict(t.analyse(flat))["verdict"], "supported within scope")

    def test_short_sessions_and_few_dogs_stop(self):
        short = [session(f"d{i}", f"g{i}", [0.1, 0.5]) for i in range(10)]  # two blocks only
        result = t.analyse(short)
        self.assertEqual(result["counts"]["sessions_dropped_under_3_blocks"], 10)
        self.assertIn("stopped", result)

    def test_loader_reads_both_layers_and_cuts_an_early_stop(self):
        meta = "Audio_file;ID_dog;Recording_date;Total_duration-s\n" + "".join(
            f"s{i}.wav;{i % 17};d{i % 11};400\n" for i in range(30))
        second = "tier\ttmin\ttmax\ttext\ndog\t60\t70\tPant\nnoise\t70\t71\tHuman\ndog\t{last}\t{end}\tSneeze\n"
        first = "Begin Time (s)\tEnd Time (s)\tAnnotation\n61\t62\tC\n390\t399\tL\n"
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "05").write_text(meta)
            with zipfile.ZipFile(root / "04", "w") as z:
                for i in range(30):
                    last = 200 if i == 0 else 380
                    z.writestr(f"a/SecondLayer/s{i}.Table", second.format(last=last, end=last + 1))
                    z.writestr(f"a/FirstLayer/s{i}.Table.1.selections.txt", first)
            digests = {name: hashlib.md5((root / name).read_bytes()).hexdigest() for name in ("04", "05")}
            with mock.patch.dict(t.b01.MD5, digests):
                reviewed, draft = t.load(root), t.load(root, "first")
        self.assertEqual([s["end"] for s in reviewed[:2]], [201.0, 400.0])
        self.assertEqual(sum(s["cut"] for s in reviewed), 1)
        self.assertEqual(reviewed[0]["events"][:2], [(60.0, 70.0, "Pant"), (70.0, 71.0, "Human")])
        self.assertEqual(draft[0]["events"], [(61.0, 62.0, "Bark/yelp"), (390.0, 399.0, "Human")])
        self.assertFalse(any(s["cut"] for s in draft))

    def test_reserved_dates_are_the_last_seven_shuffled(self):
        sessions = [session(f"2025-{i % 11 + 1:02d}-01", f"g{i}", [0.1] * 3) for i in range(22)]
        days = sorted({s["day"] for s in sessions})
        random.Random(t.SEED).shuffle(days)
        kept = {s["day"] for s in t.reserved(sessions)}
        self.assertEqual((len(days), len(kept)), (11, 7))  # the real release has 11 dates
        self.assertEqual(kept, set(days[4:]))


if __name__ == "__main__":
    unittest.main()
