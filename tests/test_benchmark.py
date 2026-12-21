import csv
import tempfile
import unittest
from pathlib import Path

from pets2human.__main__ import benchmark, generate, load_manifest, metrics


class BenchmarkTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.manifest = generate(Path(self.temp.name))

    def change(self, edit):
        with self.manifest.open(newline="") as stream:
            rows = list(csv.reader(stream))
        edit(rows)
        with self.manifest.open("w", newline="") as stream:
            csv.writer(stream).writerows(rows)

    def test_fixture_and_majority(self):
        result = benchmark(self.manifest, data_kind="synthetic")
        self.assertEqual(result["test_records"], 12)
        self.assertGreater(result["nearest_centroid"]["macro_f1"], result["majority"]["macro_f1"])
        self.assertEqual(sum(map(sum, result["nearest_centroid"]["confusion_actual_rows_predicted_columns"])), 12)

    def test_background_leak(self):
        self.change(lambda rows: rows[-1].__setitem__(4, rows[1][4]))
        with self.assertRaisesRegex(ValueError, "group leakage: background_id"):
            load_manifest(self.manifest)

    def test_missing_class(self):
        self.change(lambda rows: rows.__setitem__(
            slice(1, None), [r for r in rows[1:] if r[5] != "test" or r[1] != "synthetic_mid"]))
        with self.assertRaisesRegex(ValueError, "every class"):
            load_manifest(self.manifest)

    def test_macro_f1_counts_missing_prediction_as_zero(self):
        result = metrics(["a", "b"], ["a", "a"], ["a", "b"])
        self.assertAlmostEqual(result["macro_f1"], 1/3)

    def test_audio_path_duplicates(self):
        self.change(lambda rows: rows[-1].__setitem__(0, rows[1][0]))
        with self.assertRaisesRegex(ValueError, "duplicate audio"):
            load_manifest(self.manifest)

    def test_cross_species_manifest_refused(self):
        self.change(lambda rows: rows[-1].__setitem__(6, "cat"))
        with self.assertRaisesRegex(ValueError, "one species"):
            load_manifest(self.manifest)

    def test_identical_pcm_under_different_names(self):
        rows, _, _ = load_manifest(self.manifest)
        folder = self.manifest.parent
        (folder / rows[-1]["path"]).write_bytes((folder / rows[0]["path"]).read_bytes())
        with self.assertRaisesRegex(ValueError, "identical PCM"):
            benchmark(self.manifest, data_kind="synthetic")
