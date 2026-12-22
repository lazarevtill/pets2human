"""Synthetic intervals and recordings only. No released identifiers or sound."""
import io
import itertools
import json
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from experiments import pant_seconds as ps


class Seconds(unittest.TestCase):
    def test_shared_time_is_a_union_but_edges_are_not_merged(self):
        events = [(100_000, 400_000), (200_000, 450_000), (ps.US, 3 * ps.US)]
        self.assertEqual(ps.masks(events[::-1], 3), dict(M=6, A=7, F=6, S=3, E=5, R=0))
        self.assertEqual(ps.masks([(0, 500_000)], 1)["M"], 1)

    def test_restart_needs_a_full_observed_gap_and_respects_nested_events(self):
        events = [(0, 1_900_000), (10, 20), (2_500_000, 3_000_000), (4_000_000, 5_000_000)]
        self.assertEqual(ps.masks(events, 5)["R"], 16)
        self.assertEqual(ps.masks([(999_999, 1_000_000)], 1)["R"], 0)
        self.assertEqual(ps.masks([(ps.US, 2 * ps.US)], 2)["R"], 2)

    def test_cutoff_does_not_invent_end_or_start(self):
        self.assertEqual(ps.masks([(0, 2_000_001), (2_000_000, 3_000_000)], 2),
                         dict(M=3, A=3, F=3, S=1, E=0, R=0))

    def test_expected_overlap_by_exhaustive_permutations(self):
        x, y = [1, 0, 1, 1, 0], [1, 0, 0, 1, 0]
        shared = [sum(a*b for a, b in zip(p, y)) for p in itertools.permutations(x)]
        row = ps.counts(0b01101, 0b01001, 5)
        self.assertAlmostEqual(row["P"], sum(shared) / len(shared))
        self.assertEqual(row["L"], row["P"])
        self.assertEqual(row["tp"], 2)
        self.assertEqual(row["D"], 1)
        self.assertEqual(row["V"], sum(a*b for a, b in zip(reversed(x), y)))
        self.assertEqual(ps.f1(row, "Y"), 4 / 7)
        self.assertEqual(ps.confusion(row), dict(tp=2, fp=1, fn=0, tn=2))

    def test_delay_wrap_reversal_and_short_last_block(self):
        row = ps.counts(1 << 10, 1, 11)
        self.assertEqual((row["D"], row["V"], row["L"]), (1, 1, 0))
        row = ps.counts(1 << 10, 1 << 10, 11)
        self.assertEqual((row["L"], row["P"]), (1, 1/11))

    def test_compound_filenames_and_last_non_pant_label(self):
        with ZipFile(io.BytesIO(), "w") as archive:
            name = "root/FirstLayer/test.wav.selections.txt"
            archive.writestr(name, "Begin Time (s)\tEnd Time (s)\tAnnotation\n0\t0.45\tE\n1\t2\tL\n")
            self.assertEqual(ps.annotations(archive, "FirstLayer", {"test"}),
                             {"test": (2_000_000, [(0, 450_000)])})
            archive.writestr("root/FirstLayer/test.copy.txt", "")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                ps.annotations(archive, "FirstLayer", {"test"})

    def test_wrong_release_stops_before_parsing(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            for k in ("04", "05"):
                (root / k).write_bytes(b"invalid")
            with self.assertRaisesRegex(ValueError, "S02"):
                ps.load(root)

    def test_resampled_dates_repeat_each_dog_on_that_date(self):
        got = ps.estimate([("a", 0), ("a", 1), ("b", 1)], ["a", "b"], [["a", "b"], ["a", "a"]])
        self.assertEqual(got["mean"], 2 / 3)
        self.assertEqual(got["omit_date"], [.5, 1.])
        self.assertEqual(got["ci95"][0], .5)

    def test_empty_dogs_are_removed_on_both_sides_and_single_sided_zeros_stay(self):
        samples = [["a", "a"], ["a", "b"], ["b", "b"]]
        got = ps.compare([("a", ps.counts(0, 0, 2)), ("b", ps.counts(0, 1, 2))], ["a", "b"], samples)
        self.assertEqual((got["dogs"], got["seconds"], got["aligned"]["mean"]), (1, 2, 0))
        self.assertEqual(got["controls"]["Y"]["gain"]["draws"], 2)
        self.assertEqual(got["controls"]["Y"]["gain"]["mean"], -2 / 3)
        self.assertIsNone(got["aligned"]["omit_date"])

    def test_per_dog_pooling_all_comparisons_and_no_private_values(self):
        positive, negative = [(0, ps.US)], []
        paired = [(1, positive, positive, 0), (3, positive, negative, 1)]
        days = ["private day", "other day"]
        result = ps.audit(days, [(days[0], paired), (days[1], [(2, positive, positive, 0)])], draws=50)
        self.assertNotIn("private day", json.dumps(result))
        self.assertEqual(result["seconds"], 6)
        self.assertEqual(result["full_seconds_trimmed"], 1)
        self.assertEqual(sum(len(r["controls"]) for r in result["targets"].values()), 30)
        self.assertAlmostEqual(result["targets"]["M"]["aligned"]["mean"], (2 / 3 + 1) / 2)
        self.assertEqual(result["omit_longest"]["aligned"], 1)
        self.assertIsNone(result["targets"]["R"]["controls"]["L"]["gain"]["mean"])

    def test_decision_requires_both_metrics_and_all_dates(self):
        def decide(a, gain, dogs=12):
            def metric(x):
                return dict(ci95=x[:2], omit_date=x[2:])
            return ps.verdict(dict(dogs=dogs, aligned=metric(a), controls={"L": {"gain": metric(gain)}}))
        self.assertEqual(decide([2/3]*4, [.11]*4), "supported within scope")
        self.assertEqual(decide([.9]*4, [.10]*4), "contradicted within scope")
        self.assertEqual(decide([.6]*4, [.2]*4), "contradicted within scope")
        self.assertEqual(decide([.9]*4, [.09, .09, .09, .11]), "inconclusive")
        self.assertEqual(decide([.9]*4, [.11]*4, dogs=11), "inconclusive")

    def test_verifier_rejects_a_changed_count(self):
        from experiments.pant_seconds_verify import match
        match(1/3, 0.33333333, "rounded")
        with self.assertRaisesRegex(ValueError, "count"):
            match(1492, 1493, "count")

    def test_disjoint_invented_labels_give_matching_negative_verdicts(self):
        from experiments import pant_seconds_recount as recount
        from experiments.pant_seconds_verify import verify
        days = list(range(7))
        session = (4, [(ps.US, 2 * ps.US)], [(2 * ps.US, 3 * ps.US)], 0)
        dogs = [(i % 7, [session]) for i in range(12)]
        assigned = [{} for _ in days]
        for i, (day, _) in enumerate(dogs):
            assigned[day][i] = {t: recount.hits({1}, {2}, 4) for t in ps.TASKS}
        audit = ps.audit(days, dogs)
        control = recount.compare(assigned, list(range(12)))
        decision = ps.verdict(audit["targets"]["M"])
        self.assertEqual(decision, "contradicted within scope")
        verify(dict(primary=audit, explored=audit, primary_verdict=decision),
               dict(primary=control, descriptive=control))
