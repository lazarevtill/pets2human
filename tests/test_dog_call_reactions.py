import math
import random
import tempfile
import unittest
from pathlib import Path

from experiments import dog_call_reactions as r


class DogCallReactions(unittest.TestCase):
    def test_exact_p_matches_direct_enumeration(self):
        # dog calls 5/6 against 1/5, other calls 3/7 against 4/6
        strata = [(True, 5, 6, 5, 6), (False, 3, 7, 6, 7)]
        weight = {x: math.comb(6, x) * math.comb(5, 6 - x) * math.comb(7, 8 - x) * math.comb(6, x - 1)
                  for x in range(1, 7)}
        high = sum(w for x, w in weight.items() if x >= 5) / sum(weight.values())
        out = r.ratio_test(strata)
        self.assertAlmostEqual(out["p_two_sided"], 2 * high)
        self.assertLess(out["ci95"][0], out["ratio"])
        self.assertGreater(out["ci95"][1], out["ratio"])

    def test_interval_and_p_value_agree(self):
        rng = random.Random(1)
        for _ in range(200):
            out = r.ratio_test(r.simulated(rng, ratio=8.0))
            self.assertEqual(out["p_two_sided"] <= 0.05, not out["ci95"][0] <= 1 <= out["ci95"][1])

    def test_planted_difference_is_found(self):
        self.assertGreater(r.rejections(random.Random(2), 500, ratio=20.0)["at_0.05"], 0.9)

    def test_uneven_willingness_and_a_shared_call_effect_are_not_a_difference(self):
        for common in (1.0, 4.0):
            rate = r.rejections(random.Random(3), 2000, common=common, rates=(0.85, 0.55, 0.75, 0.65))
            self.assertLess(rate["at_0.05"], 0.05)

    def test_known_blind_spot_recording_sets_do_pass_as_a_difference(self):
        # Every dog in a condition heard the same recordings, so the primary test cannot see this.
        self.assertGreater(r.rejections(random.Random(4), 1000, spread=1.5)["at_0.05"], 0.1)

    def test_recording_set_check_is_a_t_test_on_the_other_sources(self):
        strata = [(False, 10, 20, 20, 20), (True, 18, 20, 20, 22), (False, 12, 20, 20, 20),
                  (False, 8, 20, 20, 20)]
        out = r.recording_sets(strata)
        self.assertGreater(out["ratio"], 1)
        self.assertEqual(out["p_two_sided"] <= 0.05, out["ci95"][0] > 1)

    def test_changed_group_sizes_are_refused(self):
        dogs = [{"source": s, "call": c} for s, sizes in r.GROUPS.items()
                for c, n in zip(r.CALLS, sizes) for _ in range(n)]
        r.require_groups(dogs)
        with self.assertRaisesRegex(ValueError, "Table 4"):
            r.require_groups(dogs[1:])

    def test_verdict(self):
        self.assertEqual(r.verdict(0.2, 9.0), "inconclusive")
        self.assertEqual(r.verdict(0.004, 9.0), "supported within scope")
        self.assertEqual(r.verdict(0.004, 0.1), "contradicted")
        self.assertIn("only if Holm", r.verdict(0.03, 9.0))

    def test_loader_applies_the_authors_exclusion_and_reads_missing_moves(self):
        head = "name\tSex\tAge\tContext\tspecies\ttype\tInitial_reaction\r\n"
        rows = ["A\tMale\t6,5\tPlay/Comfort\tDog\tVocalization\t1", "B\tMale\t2\tDistress\tHuman\tSpeech\t",
                "C\tFemale\t\tAgonistic\tChimpanzee\tVocalization\t0"]
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "x_MOESM1_ESM.csv").write_bytes((head + "\r\n".join(rows)).encode())
            Path(folder, "x_MOESM4_ESM.rmd").write_text('filter(name != "C") %>%')
            dogs = r.load(folder, verify=False)
            with self.assertRaises(ValueError):
                r.load(folder)
        self.assertEqual([(d["source"], d["call"], d["approach"]) for d in dogs],
                         [("dog", "play", 1), ("speech", "distress", None)])
        self.assertEqual(dogs[0]["age"], 6.5)


if __name__ == "__main__":
    unittest.main()
