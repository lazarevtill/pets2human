import tempfile
import unittest
from pathlib import Path

try:
    import numpy as np

    from experiments import s30_sequence_clustering as s
except ImportError:
    s = None


@unittest.skipIf(s is None, "needs experiments/s30_sequence_clustering_requirements.txt")
class SequenceClustering(unittest.TestCase):
    def test_one_dog_per_sequence_cannot_be_tested(self):
        rng = np.random.default_rng(1)
        y = np.array([1, 0, 1, 1, 0, 1, 1], float)
        self.assertAlmostEqual(s.chi2_null(np.arange(7), y)[0], 7.0)  # chi-square equals n
        out = s.perm_test([(np.arange(7), y), (np.arange(5), np.array([1, 1, 0, 1, 0], float))], 500, rng)
        self.assertEqual((out["p"], out["distinct_null_values"]), (1.0, 1))

    def test_chi_square_matches_a_hand_count(self):
        # labels 0,0,1,1 with moves 1,1,0,0: perfect split, chi-square 4
        self.assertAlmostEqual(s.chi2_null(np.array([0, 0, 1, 1]), np.array([1, 1, 0, 0], float))[0], 4.0)
        self.assertEqual(s.chi2_null(np.array([0, 1, 1]), np.ones(3))[0], 0.0)

    def test_planted_clustering_is_found_and_no_clustering_is_calibrated(self):
        strong = s.simulate(np.random.default_rng(2), s.makers("B_premise_four_sequences_per_group"), 3.0, 60, 199)
        null = s.simulate(np.random.default_rng(3), s.makers("C_next_test_first_recording"), 0.0, 300, 199)
        self.assertGreater(strong, 0.8)
        self.assertLess(null, 0.1)

    def test_number_shared_across_groups(self):
        rng = np.random.default_rng(4)
        numbers = np.arange(8)
        planted = [(numbers, (numbers < 4).astype(float)) for _ in range(6)]  # numbers 0-3 always approach
        self.assertLess(s.number_test(planted, 999, rng)["p"], 0.01)
        mixed = [(rng.permutation(8), (numbers < 4).astype(float)) for _ in range(6)]
        self.assertEqual(s.number_test(mixed, 999, rng)["numbers"], 8)

    def test_loader_and_gate(self):
        head = ("name\tSex\tAge\tContext\tsound\tspecies\ttype\tInitial_reaction\t"
                "Approach_latency\tWithdrawal_latency\n")
        rows = ["A\tMale\t6\tPlay/Comfort\tm3\tDog\tVocalization\t1\t2,5\t",
                "B\tMale\t2\tPlay/Comfort\tm3\tDog\tVocalization\t0\t\t4",
                "C\tFemale\t3\tAgonistic\tg9\tDog\tVocalization\t"]
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "x_MOESM1_ESM.csv").write_text(head + "\n".join(rows))
            Path(folder, "x_MOESM2_ESM.praat").write_text("form x\n\tinteger cycles 44\nendform")
            Path(folder, "x_MOESM4_ESM.rmd").write_text('filter(name != "C") %>%')
            dogs, cycles = s.load(folder, verify=False)
        self.assertEqual((cycles, [d["latency"] for d in dogs]), (44, [2.5, 4.0]))
        self.assertEqual(s.gate(dogs)["dog play"]["most_dogs_on_one_label"], 2)


if __name__ == "__main__":
    unittest.main()
