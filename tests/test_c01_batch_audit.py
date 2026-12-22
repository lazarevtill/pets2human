import struct
import tempfile
import unittest
import zipfile
from datetime import date, datetime
from pathlib import Path

from experiments import c01_batch_audit as audit


def riff(*chunks, tail=b""):
    body = b"WAVE" + b"".join(cid + struct.pack("<I", size) + data for cid, size, data in chunks)
    return b"RIFF" + struct.pack("<I", len(body)) + body + tail


class FormatTest(unittest.TestCase):
    def test_chunk_layout_with_pad_byte_truncation_and_tail(self):
        fmt = (b"fmt ", 3, b"abc\0")  # odd size is followed by a pad byte
        self.assertEqual(audit.layout(riff(fmt, (b"data", 2, b"xy"))), ("fmt ", "data"))
        self.assertEqual(audit.layout(riff(fmt, (b"data", 100, b"xy"))), ("fmt ", "data", "TRUNC"))
        self.assertEqual(audit.layout(riff(fmt, (b"data", 2, b"xy"), tail=b"ab")), ("fmt ", "data", "TAIL"))
        with self.assertRaisesRegex(ValueError, "RIFF"):
            audit.layout(b"RIFX" + bytes(20))

    def test_small_dates_merge_into_the_nearest_cluster(self):
        d = [date(2020, 1, 1)] * 10 + [date(2020, 1, 2)] + [date(2020, 1, 5)] * 2 + [date(2020, 1, 9)] * 10
        cluster = audit.date_clusters(d)
        self.assertEqual(cluster[date(2020, 1, 2)], cluster[date(2020, 1, 1)])
        self.assertEqual(cluster[date(2020, 1, 5)], cluster[date(2020, 1, 1)])
        self.assertNotEqual(cluster[date(2020, 1, 9)], cluster[date(2020, 1, 1)])
        self.assertEqual(set(audit.date_clusters([date(2020, 1, 1)] * 3).values()), {0})

    def test_verdict_follows_the_frozen_rule(self):
        self.assertEqual(audit.verdict(5, 0.2, 0.1), "not a situation confound")
        self.assertEqual(audit.verdict(1, 0.0, 0.9), "not a situation confound")
        self.assertTrue(audit.verdict(5, 0.01, 0.6).startswith("confound"))
        self.assertEqual(audit.verdict(5, 0.01, 0.4), "inconclusive")
        self.assertEqual(audit.verdict(5, 0.2, 0.4), "inconclusive")

    def test_altered_archive_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "dataset.zip"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("dataset/x.wav", b"")
            with self.assertRaisesRegex(ValueError, "differs"):
                audit.load(path, folder)


@unittest.skipIf(audit.np is None, "needs experiments/c01_requirements.txt")
class PlantedBatchTest(unittest.TestCase):
    """Synthetic design: 4 homes x 2 cats x 3 situations x 3 sessions x 3 clips."""

    def design(self, batch_of):
        np = audit.np
        rows, meta, levels = [], [], []
        rng = np.random.default_rng(3)
        for h in range(4):
            for c in range(2):
                for i, label in enumerate("BFI"):
                    for s in (1, 2, 3):
                        for k in range(3):
                            cat = f"C{h}{c}"
                            rows.append((f"{label}_{cat}_{s}{k}", label, f"OWN{h}", (cat, label, str(s))))
                            day = batch_of(i, s)
                            meta.append((datetime(2020, 1 + day, 1, 10, s), ("fmt ", "data")))
                            levels.append((10 * s + rng.normal(), rng.normal()))
        return audit.audit(rows, meta, np.array(levels), draws=200)

    def test_batch_equal_to_situation_is_a_confound(self):
        out = self.design(lambda situation, session: situation)
        self.assertAlmostEqual(out["primary"]["cmi_bits"], audit.np.log2(3), places=3)
        self.assertEqual(out["effect_size"]["weighted_cramers_v"], 1.0)
        self.assertLess(out["primary"]["p"], 0.01)
        self.assertTrue(out["verdict"].startswith("confound"))
        self.assertEqual(out["secondary_b_levels"]["handle_peak_db"]["sum_h_over_situations"], 0)

    def test_batch_by_session_is_not_a_confound_but_shows_levels_and_order(self):
        out = self.design(lambda situation, session: session)
        self.assertAlmostEqual(out["primary"]["cmi_bits"], 0, places=9)
        self.assertEqual(out["primary"]["p"], 1.0)
        self.assertEqual(out["verdict"], "not a situation confound")
        levels = out["secondary_b_levels"]
        self.assertLess(levels["handle_peak_db"]["p"], 0.05)
        self.assertGreater(levels["onset_offset_s"]["p"], levels["handle_peak_db"]["p"])
        self.assertEqual(levels["clips_not_in_block_majority_batch"], 0)
        self.assertAlmostEqual(out["secondary_c_time_vs_session"]["mean_spearman"], 1.0)

    def test_kruskal_matches_scipy(self):
        from scipy.stats import kruskal
        np = audit.np
        x = np.array([1, 2, 2, 3, 5, 8, 8, 9.0])
        g = np.array([0, 0, 1, 1, 1, 2, 2, 2])
        self.assertAlmostEqual(audit.kruskal_h(x, g), kruskal(x[g == 0], x[g == 1], x[g == 2]).statistic)


if __name__ == "__main__":
    unittest.main()
