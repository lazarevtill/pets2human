import csv
import hashlib
import math
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    import numpy as np

    from experiments import s01_s52_overlap as s
except ImportError:
    s = None


@unittest.skipIf(s is None, "needs numpy (experiments/dogspeak_requirements.txt)")
class OverlapScreenTest(unittest.TestCase):
    def test_longest_run_counts_consecutive_values_in_the_same_order(self):
        a = np.array([1, 2, 3, 4, 5, 6])
        self.assertEqual(s.longest_run(a, np.array([9, 3, 4, 5, 9, 1])), 3)
        self.assertEqual(s.longest_run(a, a[::-1]), 1)
        self.assertEqual(s.longest_run(a, np.array([7, 8])), 0)
        self.assertEqual(s.longest_run(a, a), 6)
        self.assertEqual(s.longest_run(a, np.array([], int)), 0)

    def test_hashed_windows_match_a_direct_search(self):
        rng = np.random.default_rng(1)
        for _ in range(200):
            a, b = rng.integers(0, 3, rng.integers(1, 15)), rng.integers(0, 3, rng.integers(1, 15))
            direct = max([k for k in range(1, min(len(a), len(b)) + 1)
                          if {tuple(a[i:i + k]) for i in range(len(a) - k + 1)}
                          & {tuple(b[j:j + k]) for j in range(len(b) - k + 1)}], default=0)
            self.assertEqual(s.longest_run(a, b), direct)

    def test_bound_is_never_below_the_shuffled_frequency(self):
        rng = np.random.default_rng(2)
        a, b = rng.integers(0, 4, 40), rng.integers(0, 4, 30)
        runs = np.array([s.longest_run(a, rng.permutation(b)) for _ in range(3000)])
        for k in range(1, 7):
            bound = math.exp(s.log_bound(a, b, k))
            self.assertLessEqual((runs >= k).mean(), bound + 3 * math.sqrt(bound * (1 - bound) / 3000) + 1e-9)
        self.assertEqual(s.log_bound(a, np.array([9, 9]), 1), -math.inf)
        self.assertEqual(s.log_bound(a, b, 0), 0.0)

    def test_bound_for_one_value_counts_matching_pairs(self):
        a, b = np.array([1, 2, 7]), np.arange(1000)
        # three values of a occur once each in b: expected matches = 1000 * 3 / 1000 = 3, capped at 1
        self.assertEqual(s.log_bound(a, b, 1), 0.0)
        self.assertAlmostEqual(math.exp(s.log_bound(np.array([5]), b, 1)), 1.0)
        self.assertAlmostEqual(math.exp(s.log_bound(np.array([5, 6]), b, 2)), 999 / (1000 * 999))

    def test_null_runs_agree_with_the_direct_search(self):
        rng = np.random.default_rng(3)
        group = [rng.integers(0, 5, n) for n in (20, 35, 1)]
        b = rng.integers(0, 5, 25)
        with mock.patch.object(s, "SHUFFLES", 50):
            out = s.null_runs(group, b, np.random.default_rng(7), [])
        again = np.random.default_rng(7)
        for row in out:
            shuffled = again.permutation(b)
            self.assertEqual(row.tolist(), [s.longest_run(a, shuffled) for a in group])

    def test_units_round_half_up_and_grid_uses_half_a_millisecond(self):
        self.assertEqual(s.to_units([0, 7999, 8000, 16000, 24000]).tolist(), [0, 0, 1, 1, 2])
        self.assertEqual(s.on_grid([16000, 16500, 16501, 31500, 8000]).tolist(),
                         [True, True, False, True, False])
        self.assertEqual(s.microseconds("0.048"), 48000)

    def test_verdict_follows_the_frozen_rule(self):
        small, tiny = math.log(0.01), math.log(0.0001)
        self.assertEqual(s.verdict([10, 2], [tiny, 0]), "overlap indicated")
        self.assertEqual(s.verdict([9, 2], [tiny, 0]), "inconclusive")
        self.assertEqual(s.verdict([10, 2], [small, 0]), "inconclusive")
        self.assertEqual(s.verdict([5, 4], [0, -1]), "no ordered overlap found")
        self.assertEqual(s.verdict([6, 4], [0, 0]), "inconclusive")

    def test_planted_shared_recordings_are_found_and_random_ones_are_not(self):
        rng = np.random.default_rng(4)
        dogs01 = {f"dog_{i}": ("husky" if i < 3 else "pitbull", rng.integers(5, 200, 300)) for i in range(5)}
        planted = dogs01["dog_1"][1][100:130]
        dogs52 = {f"dog_{i:06d}": ("husky" if i < 3 else "labrador",
                                   {n: rng.integers(5, 200, 200) for n in s.SEQUENCES}) for i in range(1, 5)}
        clean, _ = s.compare(dogs01, dogs52)
        found = s.summary(clean, dogs01, dogs52, True)
        self.assertEqual(found["verdict_rule"], "no ordered overlap found")
        self.assertEqual(found["tests"], 2 * 3 * 2)
        dogs52["dog_000002"][1]["barkseq"][50:80] = planted
        planted_tests, _ = s.compare(dogs01, dogs52)
        found = s.summary(planted_tests, dogs01, dogs52, True)
        self.assertEqual(found["verdict_rule"], "overlap indicated")
        self.assertGreaterEqual(found["longest_run"], 30)
        self.assertEqual(found["s52_dogs_in_a_flagged_test"]["dogs"], 1)
        self.assertGreaterEqual(found["most_shared_8grams_in_one_test"], 23)
        self.assertEqual(s.summary(planted_tests, dogs01, dogs52, False)["tests_with_family_p_below_0.05"], 0)

    def test_loaders_check_digests_order_and_units(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            meta = "filename,breed,sex,dog_id\n2_husky_M_dog_3.wav,husky,M,dog_3\n" \
                   "1_husky_M_dog_3.wav,husky,M,dog_3\n3_husky_M_dog_3.wav,husky,M,dog_3\n"
            (root / "metadata.csv").write_text(meta)
            files = [("2_husky_M_dog_3.wav", "x", 44 + 2 * 512), ("1_husky_M_dog_3.wav", "y", 44 + 2 * 300),
                     ("3_husky_M_dog_3.wav", "z", 40)]
            with (root / "files.csv").open("w", newline="") as stream:
                csv.writer(stream).writerows(files)
            tsv = ("dog_id\tbreed\tbarkseq_id\tbark_unit_id\tbarkunit_duration_seconds\t"
                   "barkseq_duration_seconds\tsub_bark_start_seconds\n"
                   "dog_000001\thusky\tbarkseq_000002\tbu_000004\t0.032\t0.5\t0.2\n"
                   "dog_000001\thusky\tbarkseq_000002\tbu_000003\t0.016\t0.5\t0.1\n"
                   "dog_000001\thusky\tbarkseq_000001\tbu_000001\t0.048\t\t0.0\n")
            (root / "barkunit_metadata.tsv").write_text(tsv)
            listing = hashlib.sha256("".join(f"{n}\t{d}\t{z}\n" for n, d, z in sorted(files)).encode()).hexdigest()
            with mock.patch.object(s, "METADATA_SHA256", s.sha256(meta.encode())), \
                    mock.patch.object(s, "LISTING_SHA256", listing), \
                    mock.patch.object(s, "S52_SHA256", s.sha256(tsv.encode())):
                dogs01, audit01 = s.load_s01(root)
                dogs52, audit52 = s.load_s52(root)
                (root / "metadata.csv").write_text(meta + "4_husky_M_dog_3.wav,husky,M,dog_3\n")
                self.assertRaisesRegex(ValueError, "pinned", s.load_s01, root)
        self.assertEqual(dogs01["dog_3"][1].tolist(), [1, 2])  # 300 samples round to 1, 512 to 2; file order
        self.assertEqual(audit01["clips_without_samples"], 1)
        self.assertEqual(dogs52["dog_000001"][1]["bark_unit"].tolist(), [48000, 16000, 32000])
        self.assertEqual(dogs52["dog_000001"][1]["barkseq"].tolist(), [500000])
        self.assertEqual(audit52["unit_number_order_agrees_with_start_time"], 1.0)

    def test_reach_finds_the_shortest_flaggable_run(self):
        from experiments.s01_s52_overlap_reach import reach
        rng = np.random.default_rng(5)
        a, b = rng.integers(0, 200, 500), rng.integers(0, 200, 400)
        self.assertEqual(reach(a, b, 1000), 10)
        self.assertIsNone(reach(a[:9], b, 1000))
        self.assertIsNone(reach(np.zeros(50, int), np.zeros(50, int), 1000))


class CommittedRecordTest(unittest.TestCase):
    def test_exploratory_counts_follow_from_the_frozen_result(self):
        """The two exploratory blocks are arithmetic on frozen fields: cumulative run histograms, and the
        summed shuffles divided by 1,000."""
        import json
        record = json.loads((Path(__file__).parents[1] / "research/runs/2026-12-22-s01-s52-overlap-screen.json").read_text())
        frozen, explored = record["frozen_result"], record["exploratory_after_scoring"]

        def at_least(family, k):
            runs = frozen[family]["tests_by_run_10_means_10_plus"]
            return [sum(v for r, v in runs.items() if int(r) >= k), frozen[family]["tests"]]

        for k, row in explored["tests_with_run_at_least_k_same_vs_different_breed"].items():
            self.assertEqual(row, {"same_breed": at_least("same_breed", int(k)),
                                   "different_breed": at_least("different_breed_control", int(k))})
        for k, row in explored["same_breed_tests_with_run_at_least_k_shuffle_expected_vs_observed"].items():
            shuffled = frozen["null_check_shuffles_reaching_k_observed_vs_bound"][k][0]
            self.assertEqual(row, {"shuffle_expected_tests": round(shuffled / 1000, 1),
                                   "observed_tests": at_least("same_breed", int(k))[0]})


if __name__ == "__main__":
    unittest.main()
