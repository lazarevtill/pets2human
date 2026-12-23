"""Checks for experiments/cat_meow_reply.py on synthetic trials only."""

import itertools
import random
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    import numpy as np
    import scipy  # noqa: F401
except ModuleNotFoundError as exc:
    if exc.name not in {"numpy", "scipy"}:
        raise
    raise unittest.SkipTest("needs numpy and scipy") from exc

from experiments import cat_meow_reply as m

HEADER = "Subject;Name;Household;Stim_valence;Stim_category;Stim_version;Stim_order;Test_day;Meow;Purr"
RAW_HEADER = "Subject;Name;Household;Stim_valence;Stim_category;Stim_version;Stim_order;Test_day;Hiss;Yowl;Trill;Purr;Meow"


def brute_force(values, avail):
    """Null distribution of column counts by listing every within-cat permutation of available trials."""
    per_cat = []
    for row, ok in zip(values, avail):
        cols = [j for j in range(4) if ok[j]]
        outcomes = []
        for perm in itertools.permutations(cols):
            placed = [0] * 4
            for src, dst in zip(cols, perm):
                placed[dst] = row[src]
            outcomes.append(tuple(placed))
        per_cat.append(outcomes)
    dist = {}
    for combo in itertools.product(*per_cat):
        key = tuple(sum(c[j] for c in combo) for j in range(4))
        dist[key] = dist.get(key, 0) + 1
    total = sum(dist.values())
    return {k: v / total for k, v in dist.items()}


def write_tables(folder, meow_rate, seed=3, cats=12, homes=6):
    """Synthetic processed and raw tables; meow_rate maps call type to meow probability."""
    rng = random.Random(seed)
    aud, vis, raw_aud, raw_vis = [HEADER], [HEADER], [RAW_HEADER], [RAW_HEADER]
    for c in range(cats):
        for i, t in enumerate(m.TYPES):
            meow, purr = int(rng.random() < meow_rate[t]), int(t == "purr" and rng.random() < 0.6)
            cells = [str(c), f"Name{c}", str(c % homes), m.VALENCE[t], t, f"{t}{c % 3 + 1}", str(i + 1), str(1 + i // 2)]
            aud.append(";".join(cells + [str(meow * (1 + c % 3)), str(purr)]))
            raw_aud.append(";".join(cells + ["0", "0", "0", str(2 * purr), str(meow * (1 + c % 3))]))
        for i, t in enumerate(m.POSTURES):
            meow = int(rng.random() < 0.05)
            cells = [str(c), f"Name{c}", str(c % homes), "neg", t, f"{t}1", str(i + 1), str(1 + i // 2)]
            vis.append(";".join(cells + [str(meow), "0"]))
            raw_vis.append(";".join(cells + ["0", "0", "0", "0", str(meow)]))
    for name, lines in [("data_auditory.csv", aud), ("data_visual.csv", vis),
                        ("RAW_auditory.csv", raw_aud), ("RAW_visual.csv", raw_vis)]:
        (Path(folder) / name).write_text("\n".join(lines + [";;;;;;;;;"]) + "\n", encoding="utf-8")


class CatMeowReply(unittest.TestCase):
    def test_exact_null_matches_brute_force_with_a_missing_trial(self):
        values = np.array([[1, 0, 0, 0], [1, 1, 0, 0], [0, 1, 1, 1], [1, 0, 1, 0]])
        avail = np.ones_like(values, bool)
        avail[3, 2] = False
        dist = m.exact_null(values, avail)
        expected = brute_force(values.tolist(), avail.tolist())
        self.assertAlmostEqual(dist.sum(), 1.0)
        for key, prob in expected.items():
            self.assertAlmostEqual(dist[key], prob)
        self.assertAlmostEqual(sum(expected.values()), dist[tuple(np.array(list(expected)).T)].sum())  # no mass elsewhere

    def test_type_test_detects_a_strong_effect_and_ignores_none(self):
        strong = np.array([[1, 0, 0, 0]] * 10 + [[0, 0, 0, 0]] * 4)
        self.assertLess(m.type_test(strong, np.ones_like(strong, bool))["p"], 0.001)
        flat = np.array([[1, 1, 1, 1]] * 5 + [[0, 0, 0, 0]] * 5)
        self.assertAlmostEqual(m.type_test(flat, np.ones_like(flat, bool))["p"], 1.0)

    def test_monte_carlo_agrees_with_exact(self):
        rng = np.random.default_rng(0)
        values = (rng.random((20, 4)) < [0.5, 0.2, 0.2, 0.1]).astype(int)
        result = m.type_test(values, np.ones_like(values, bool))
        self.assertAlmostEqual(m.monte_carlo_p(values, result["S"], draws=20_000), result["p"], delta=0.02)

    def test_cochran_q_matches_textbook_example(self):
        # textbook formula, four treatments: Q = (k - 1)(k * sum C_j^2 - N^2) / (k * N - sum R_i^2)
        values = np.array([[1, 1, 0, 1], [1, 0, 0, 0], [1, 1, 1, 0], [0, 1, 0, 1]])
        cols, rows, total = values.sum(0), values.sum(1), values.sum()
        expected = 3 * (4 * (cols ** 2).sum() - total ** 2) / (4 * total - (rows ** 2).sum())
        self.assertAlmostEqual(m.cochran_q(values)[0], round(expected, 4))

    def test_home_sign_flip_and_bootstrap(self):
        diffs, homes = np.array([0.5, 0.5, 0.25, 0.25]), np.array([0, 0, 1, 1])
        two, one = m.home_sign_flip(diffs, homes)
        self.assertAlmostEqual(two, 0.5)  # 4 patterns: two reach |0.375|
        self.assertAlmostEqual(one, 0.25)
        low, high = m.home_bootstrap(diffs, homes, draws=500)
        self.assertTrue(0.25 <= low <= high <= 0.5)

    def test_verdict_rules(self):
        self.assertEqual(m.verdict(0.001, [0.01], [0.1, 0.4], 5, False, 0.001), "inconclusive (too few meowing cats)")
        self.assertEqual(m.verdict(0.001, [0.01, 0.02], [0.1, 0.4], 8, False, 0.001), "supported: call type changes meowing")
        self.assertEqual(m.verdict(0.001, [0.01, 0.2], [0.1, 0.4], 8, False, 0.001), "inconclusive")
        self.assertTrue(m.verdict(0.001, [0.01], [0.1, 0.4], 8, True, 0.3).startswith("supported, but"))
        self.assertEqual(m.verdict(0.4, [0.5], [-0.1, 0.12], 8, False, 0.5), "contradicted within scope")
        self.assertEqual(m.verdict(0.4, [0.5], [-0.1, 0.15], 8, False, 0.5), "inconclusive")

    def test_reader_drops_the_name_column_and_checks_digests(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "t.csv"
            path.write_text(HEADER + "\n1;Secret;7;neg;hiss;hiss1;1;1;0;1\n;;;;;;;;;\n")
            rows = m.read_rows(path)
            self.assertEqual(len(rows), 1)
            self.assertNotIn("Name", rows[0])
            self.assertNotIn("Secret", rows[0].values())
            with self.assertRaises(ValueError):
                m.read_rows(path, "0" * 64)
        self.assertEqual((m.presence("0"), m.presence("1"), m.presence("4")), (0, 1, 1))
        for bad in ("-1", "1,5", "x"):
            with self.assertRaises(ValueError):
                m.presence(bad)
        self.assertIsNone(m.presence("NA"))

    def test_eligibility_needs_meow_but_not_purr(self):
        def trial(cat, t, meow, purr):
            return {"Subject": cat, "Household": "h", "Stim_valence": m.VALENCE[t], "Stim_category": t.upper(),
                    "Stim_version": t + "1", "Stim_order": "1", "Test_day": "1", "Meow": meow, "Purr": purr}
        rows = [trial("a", t, "0", "") for t in m.TYPES] + [trial("b", t, "" if t == "hiss" else "1", "0") for t in m.TYPES]
        cats, left_out = m.auditory_cats(rows)
        self.assertEqual(([c["cat"] for c in cats], left_out), (["a"], 1))
        with self.assertRaises(ValueError):
            m.auditory_cats([dict(rows[0], Stim_valence="pos")])

    def test_main_on_synthetic_tables_finds_a_planted_hiss_effect_and_purr_leak(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(m.SHA256, {k: None for k in m.SHA256}):
            write_tables(tmp, {"hiss": 0.9, "yowl": 0.0, "trill": 0.0, "purr": 0.0}, cats=16, homes=8)
            out = m.main(tmp)
        self.assertEqual(out["counts"]["eligible_cats"], 16)
        self.assertLess(out["primary"]["exact_p"], 0.001)
        self.assertGreater(out["primary"]["delta_neg_minus_pos"], 0.3)
        self.assertAlmostEqual(out["primary"]["self_check_monte_carlo_p"], out["primary"]["exact_p"], delta=0.01)
        self.assertEqual(out["b_purr_leakage"]["reading"], "leakage pattern present")
        self.assertEqual(out["d_raw_vs_processed"]["auditory"]["Meow"]["mismatches"], 0)
        self.assertEqual(out["d_raw_vs_processed"]["auditory"]["Purr"]["raw_count_above_1"],
                         out["b_purr_leakage"]["purr_cats_by_type"]["purr"])
        self.assertNotIn("Name", str(out))
        self.assertGreater(out["amendment_1_value_tally"]["auditory_Meow"]["cells_above_1"], 0)
        self.assertEqual(set(out["c_balance"]["meow_by_stim_order"]), {"1", "2", "3", "4+"})
        self.assertEqual(len(out["counts"]["cats_by_number_of_meow_trials_0_1_2_3plus"]), 4)
        self.assertEqual(sum(out["counts"]["cats_by_number_of_meow_trials_0_1_2_3plus"]), 16)
        self.assertEqual(out["amendment_1_raw_presence_sensitivity"]["trials_differing_from_processed"], 0)
        self.assertEqual(out["amendment_1_raw_presence_sensitivity"]["exact_p"], out["primary"]["exact_p"])

    def test_agreement_requires_unique_complete_trials(self):
        row = dict(Subject="1", Household="2", Stim_category="hiss", Stim_version="hiss1",
                   Test_day="1", Stim_order="2", Meow="1", Purr="0")
        self.assertEqual(m.raw_agreement([row], [row])["Meow"]["matched_trials"], 1)
        for field in ("Subject", "Household", "Stim_category", "Stim_version", "Test_day", "Stim_order"):
            with self.subTest(field=field):
                other = {**row, field: "different"}
                blank = {**row, field: ""}
                self.assertEqual(m.raw_agreement([row], [other])["Meow"]["unmatched"], 1)
                self.assertEqual(m.raw_agreement([blank], [blank])["Meow"]["unmatched"], 1)
        self.assertEqual(m.raw_agreement([row, row], [row])["Meow"]["unmatched"], 2)
        self.assertEqual(m.raw_agreement([row], [row, row])["Meow"]["unmatched"], 1)

    def test_missing_codes_are_not_zeros(self):
        self.assertIsNone(m.raw_presence([[{"Meow": "NA"}]], "Meow"))
        self.assertIsNone(m.raw_presence([[None]], "Meow"))
        self.assertEqual(m.raw_presence([[{"Meow": "0"}, {"Meow": "2"}]], "Meow").tolist(), [[0, 1]])

    def test_wrong_recording_blocks_raw_checks_but_keeps_processed_primary(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(m.SHA256, {k: None for k in m.SHA256}):
            write_tables(tmp, dict.fromkeys(m.TYPES, 0.5))
            before = m.main(tmp)
            path = Path(tmp) / "RAW_auditory.csv"
            lines = path.read_text().splitlines()
            cells = lines[1].split(";")
            cells[5] = "different_recording"
            lines[1] = ";".join(cells)
            path.write_text("\n".join(lines) + "\n")
            out = m.main(tmp)
        self.assertEqual(before["primary"], out["primary"])
        self.assertEqual(out["d_raw_vs_processed"]["auditory"]["Meow"]["unmatched"], 1)
        raw = out["b_purr_leakage"]["b4_raw_codes_descriptive"]
        self.assertEqual(raw["trials_without_raw_row"], 1)
        self.assertIn("unavailable", raw["Hiss"]["status"])
        self.assertIn("unavailable", out["amendment_1_raw_presence_sensitivity"]["status"])
        self.assertNotIn("different_recording", str(out))

    def test_main_stop_rule_with_too_few_meows(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(m.SHA256, {k: None for k in m.SHA256}):
            write_tables(tmp, dict.fromkeys(m.TYPES, 0.0))
            out = m.main(tmp)
        self.assertTrue(out["stop_rule_met"])
        self.assertEqual(out["primary"]["verdict"], "inconclusive (too few meowing cats)")
        self.assertNotIn("exact_home_sign_flip_p_two_sided", out["a_sound_vs_picture"])



class CatMeowReplyExplore(unittest.TestCase):
    def test_exploratory_checks_run_on_synthetic_tables(self):
        from experiments import cat_meow_reply_explore as x
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(x.m.SHA256, {k: None for k in x.m.SHA256}):
            write_tables(tmp, {"hiss": 0.0, "yowl": 0.0, "trill": 0.9, "purr": 0.9}, cats=8, homes=4)
            out = x.main(tmp)
        x1, x2 = out["X1_day2_minus_day1"], out["X2_sound_vs_picture_meowers"]
        self.assertEqual(x1["cats"], 8)
        self.assertGreater(x1["mean_day2_minus_day1"], 0.3)  # trill and purr sit on day 2 in write_tables
        self.assertEqual(sum(x2["sound_yes_picture_yes_no"] + x2["sound_no_picture_yes_no"]), 8)
        self.assertEqual(out["X3_picture_type_within_cat"]["cats"], 8)

    def test_within_home_null_matches_brute_force(self):
        from experiments import cat_meow_reply_explore_homes as h
        cats = {("1", "a"): (1, 1), ("2", "a"): (0, 1), ("3", "a"): (1, 0), ("4", "b"): (1, 1), ("5", "b"): (0, 0)}
        per_cat = {k: {"sound": s, "picture": p} for k, (s, p) in cats.items()}
        dist, _ = h.within_home_null(per_cat)
        counts = {}
        a, b = [cats[k] for k in cats if k[1] == "a"], [cats[k] for k in cats if k[1] == "b"]
        for pa in itertools.permutations(a):
            for pb in itertools.permutations(b):
                t = sum(s and p for (s, _), (_, p) in zip(pa + pb, a + b))
                counts[t] = counts.get(t, 0) + 1
        total = sum(counts.values())
        for t, c in counts.items():
            self.assertAlmostEqual(dist[t], c / total)
        self.assertAlmostEqual(dist.sum(), 1.0)

    def test_home_level_x2_runs_on_synthetic_tables(self):
        from experiments import cat_meow_reply_explore_homes as h
        with tempfile.TemporaryDirectory() as tmp, mock.patch.dict(h.m.SHA256, {k: None for k in h.m.SHA256}):
            write_tables(tmp, dict.fromkeys(m.TYPES, 0.5), cats=8, homes=4)
            out = h.main(tmp)["X4_X2_with_homes"]
        self.assertEqual(out["homes"], 4)
        self.assertEqual(sum(out["homes_sound_yes_picture_yes_no"] + out["homes_sound_no_picture_yes_no"]), 4)
        self.assertLessEqual(out["within_home_permutation_p_two_sided"], 1.0)


if __name__ == "__main__":
    unittest.main()
