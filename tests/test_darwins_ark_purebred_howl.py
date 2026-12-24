import json
import unittest
from pathlib import Path

try:
    import numpy as np
    from scipy.stats import mannwhitneyu
    from experiments import darwins_ark_purebred_howl as h
except ModuleNotFoundError as exc:
    if exc.name not in ("numpy", "scipy"):
        raise
    raise unittest.SkipTest("requires numpy and scipy for the Darwin's Ark purebred howling study") from exc


def synthetic(n, link_s, link_h, seed):
    """Mostly non-carriers; 5% carry spitz (S), 9% hound (H); a 0-4 answer driven by a latent score."""
    rng = np.random.default_rng(seed)
    s = np.where(rng.random(n) < 0.05, rng.uniform(0.05, 1, n), 0.0)
    hh = np.where(rng.random(n) < 0.09, rng.uniform(0.05, 1, n), 0.0)
    latent = link_s * (s > 0) + link_h * (hh > 0) + rng.normal(size=n)
    return np.digitize(latent, np.quantile(latent, [0.5, 0.7, 0.85, 0.95])).astype(float), s, hh


class Rule(unittest.TestCase):
    def test_planted_spitz_link_is_consistent_with_s75(self):
        r = h.compare(*synthetic(1000, 2.0, 0.0, 1), boot=1000, perm=200)
        self.assertEqual(h.verdict(r["ci_S"], r["ci_D"]), "consistent with S75's direction")

    def test_planted_hound_link_is_contradicted(self):
        r = h.compare(*synthetic(1000, 0.0, 2.0, 2), boot=1000, perm=200)
        self.assertEqual(h.verdict(r["ci_S"], r["ci_D"]), "contradicted")

    def test_no_link_is_inconclusive(self):
        r = h.compare(*synthetic(1000, 0.0, 0.0, 3), boot=1000, perm=200)
        self.assertEqual(h.verdict(r["ci_S"], r["ci_D"]), "inconclusive")

    def test_support_needs_a_positive_spitz_link(self):
        self.assertEqual(h.verdict([-0.01, 0.10], [0.01, 0.20]), "inconclusive")
        self.assertEqual(h.verdict([0.01, 0.10], [-0.30, -0.01]), "contradicted")

    def test_share_matches_brute_force_and_u(self):
        rng = np.random.default_rng(4)
        x, y = rng.integers(0, 5, 37), rng.integers(0, 5, 81)
        brute = np.mean([(a > b) + 0.5 * (a == b) for a in x for b in y])
        r = h.head_to_head(x, y, boot=500)
        self.assertAlmostEqual(r["share"], brute, places=12)
        self.assertAlmostEqual(r["share"], mannwhitneyu(x, y).statistic / (37 * 81), places=12)
        self.assertLessEqual(r["ci"][0], r["share"])
        self.assertGreaterEqual(r["ci"][1], r["share"])
        self.assertEqual(h.head_to_head([], y), {"n_x": 0, "n_y": 81})

    def test_carrier_output_omits_group_means(self):
        pair = h.head_to_head([0, 1, 2, 3, 4], [1, 1, 0, 0, 4], boot=50)
        self.assertEqual(set(pair), {"n_x", "n_y", "share", "ci", "p"})
        path = Path(__file__).resolve().parents[1] / "research/runs/2026-12-24-t53-darwins-ark-purebred-howl.json"
        record = json.loads(path.read_text())
        counts = record["descriptive"]["carrier_group_counts"]
        self.assertEqual(sum(counts.values()), record["counts"]["kept"])
        self.assertNotIn("q17_mean_by_group", record["descriptive"])
        for row in record["secondaries"]["carriers_head_to_head"].values():
            if isinstance(row, dict):
                self.assertEqual(set(row), set(pair))

    def test_exploratory_output_has_no_means(self):
        path = Path(__file__).resolve().parents[1] / "research/runs/2026-12-24-t53-darwins-ark-purebred-howl-explore.json"
        self.assertNotIn("mean", path.read_text())

    def test_excludes(self):
        self.assertTrue(h.excludes([0.01, 0.2], 1))
        self.assertTrue(h.excludes([-0.2, -0.01], -1))
        self.assertFalse(h.excludes([-0.01, 0.2], 1))
        self.assertFalse(h.excludes([0.01, 0.2], -1))


class Loader(unittest.TestCase):
    def test_owner_label_rule(self):
        def row(b1="NA", b2="NA", ob="NA"):
            return {"breed1": b1, "breed2": b2, "owner_breed": ob}
        for named in (row("Siberian Husky"), row(b2="Treeing Walker Coonhound"), row(ob="beagle mix"),
                      row("Basset"), row(ob="Alaskan Malamute"), row("Chow Chow"), row("Greyhound")):
            self.assertTrue(h.owner_named(named), named)
        for other in (row("Labrador Retriever"), row(), row("Dachshund", "Shar-Pei"), {"breed1": None}):
            self.assertFalse(h.owner_named(other), other)

    def test_option_text_must_match_the_code(self):
        rows = [{"dog": "1", "question": "17", "answer": "2", "option": "Often", "time": "1", "age_years": "3"}]
        with self.assertRaises(h.Stop):
            h.earliest(rows, {"17": {"1"}, "64": set()})

    def test_earliest_skips_dogs_outside_keep(self):
        rows = [{"dog": "1", "question": "64", "answer": "9", "option": "x", "time": "1", "age_years": "3"},
                {"dog": "2", "question": "64", "answer": "1", "option": "Rarely", "time": "5", "age_years": "NA"},
                {"dog": "2", "question": "64", "answer": "3", "option": "Often", "time": "2", "age_years": "4"}]
        ans, _ = h.earliest(rows, {"17": set(), "64": {"2"}})
        self.assertEqual(ans["64"], {"2": [3, 4.0, 2, 2]})

    def test_select_drops_relatives_of_115_and_prunes_inside(self):
        calls = {f"a{i}": {"beagle": 0.3, "akita": 0.3} for i in range(4)}
        calls.update({f"p{i}": {"beagle": 0.9} for i in range(6)})
        q17 = {d: [0, None, 1, 1] for d in calls if d != "p5"}
        pairs = {frozenset(p) for p in (("a0", "a1"), ("a2", "p0"), ("p1", "p2"), ("p3", "p4"), ("p4", "p5"))}
        sel = h.select(calls, q17, pairs, seed=7, kept_115=3)
        self.assertEqual((sel["near_purebred"], sel["eligible_q17"]), (6, 5))
        self.assertEqual(sel["related_to_115"], 1)  # a2 is unrelated inside #115's set, so it is always kept
        self.assertNotIn("p0", sel["kept"])
        self.assertEqual(len(sel["kept"]), 2)  # p0 dropped, p5 has no answer, one of p1/p2 and one of p3/p4 kept
        self.assertFalse(any(p <= set(sel["kept"]) for p in pairs))
        with self.assertRaises(h.Stop):
            h.select(calls, q17, pairs, kept_115=4)

    def test_near_purebred_count_is_checked(self):
        rows = [{"dog": "a", "breed": b, "pct": "0.07"} for b in h.ANCIENT + h.HOUND]
        rows += [{"dog": "p", "breed": "beagle", "pct": "0.45"}]
        self.assertEqual(len(h.breed_calls(rows, expect=(2, 13, 1, 1))), 2)
        with self.assertRaises(h.Stop):
            h.breed_calls(rows, expect=(2, 13, 2, 0))


if __name__ == "__main__":
    unittest.main()
