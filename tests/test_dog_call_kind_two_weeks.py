import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import dog_call_kind_two_weeks as t


def world(own=0.0, passing=0.0, dogs=27, seed=0):
    """A session copies the dog's own kind with chance `own`, or the kind of the session before with `passing`."""
    rng = np.random.default_rng(seed)
    draw = lambda *size: (rng.uniform(size=size) < 0.5).astype(float)
    mine, kind = draw(dogs), draw(dogs, 6)
    for s in range(6):
        u = rng.uniform(size=dogs)
        before = kind[:, s - 1] if s else kind[:, s]
        kind[:, s] = np.where(u < own, mine, np.where(u < own + passing, before, kind[:, s]))
    return np.where(rng.uniform(size=kind.shape) < 0.6, kind, np.nan)


def pooled(q):
    return t.summary(lambda drawn: t.rows(q, drawn))


class TwoWeeksTest(unittest.TestCase):
    def test_scale_and_verdicts(self):
        self.assertAlmostEqual(t.number(t.pairs(world(own=1, dogs=80)))[0], 1)
        self.assertLess(abs(np.mean([t.number(t.pairs(world(seed=s)))[0] for s in range(20)])), 0.06)
        self.assertTrue(t.verdict(pooled(t.pairs(world(own=0.85)))).startswith("dogs differ"))
        self.assertTrue(t.verdict(pooled(t.pairs(world(dogs=900)))).startswith("not found"))
        self.assertEqual(t.verdict(pooled(t.pairs(world(dogs=3)))), "insufficient")
        self.assertEqual(t.verdict(pooled(t.pairs(np.ones((9, 6))))), "insufficient")

    def test_a_passing_state_fades_with_distance(self):
        q = world(passing=0.8, dogs=900)
        self.assertGreater(t.number(t.pairs(q, far=1))[0], t.number(t.pairs(q, near=3))[0] + 0.2)

    def test_by_hand(self):
        x = np.nan
        q = t.pairs(np.array([[1, 0, x, x, x, 1], [1, x, x, x, x, x], [0, x, x, x, x, x]]))
        a, c = t.rows(q)  # dog 0: one of three pairs agrees; the others whine in half of their sessions
        np.testing.assert_allclose([a[0, 0], c[0, 0]], [1 / 3, 1 / 2])
        self.assertTrue(np.isnan(a[0, 1]))
        self.assertAlmostEqual(t.rows(q, np.array([[2.0, 3, 1]]))[1][0, 0], (2 * 0.75 + 1 * 0.25) / 3)
        self.assertEqual(t.pairs(np.array([[1, 0, x, x, x, 1]]), near=4)["pairs"][0], 2)

    def test_table_checks(self):
        head = ["", "ID"] + [f"Kennel{s}.{c}" for c in ("Barking", "Whining") for s in t.SESSIONS]
        line = lambda dog, v: ["1", dog] + [v] * 12
        bark, whine = t.table([head, line("a", "0.5"), line("a", "0.5"), line("b", "NA")])
        self.assertEqual(bark.shape, (2, 6))
        self.assertTrue(np.isnan(whine[1]).all())
        for bad in ([line("a", "0.5"), line("a", "0.4")], [line("a", "1.5")], [line(" ", "0.5")], [line("a", "x")]):
            with self.assertRaises(SystemExit):
                t.table([head] + bad)
        with self.assertRaises(SystemExit):  # a needed column occurs twice
            t.table([head + ["Kennel3.Whining"], line("a", "0.5") + ["0.5"]])
        with self.assertRaises(SystemExit):  # a needed column is missing
            t.table([head[:-1], line("a", "0.5")[:-1]])

    def test_label_does_not_lean_on_twelve_intervals(self):
        got = t.label(np.array([0, 1 / 11, 2 / 11, 0.5, np.nan]), np.array([1 / 11, 1 / 11, 1 / 11, 0.5 + 1e-9, 0.5]))
        np.testing.assert_array_equal(got, [1, np.nan, 0, np.nan, np.nan])
        with self.assertRaises(SystemExit):  # smaller than one interval: rounding or two different video lengths
            t.label(np.array([0.50]), np.array([0.52]))

    def test_undefined_resamples_are_gated(self):
        s = {"dogs": 9, "number": 0.5, "ci": [0.1, 0.9], "resamples_without_a_value": t.DRAWS // 10}
        self.assertEqual(t.verdict(s), "insufficient")
        self.assertTrue(t.verdict({**s, "resamples_without_a_value": 3}).startswith("dogs differ"))

    def test_session_matching_qualifies_a_positive_primary(self):
        from unittest.mock import patch

        # Each dog is seen in the first or last three sessions only.
        kind = np.full((40, 6), np.nan)
        for i in range(40):
            start = 0 if i < 20 else 3
            kind[i, start:start + 3] = float(i >= 20)
            if i % 20 < 6:
                kind[i, start + i % 3] = 1 - kind[i, start + i % 3]
        with patch.object(t, "load", return_value=(1 - kind, kind)):
            result = t.score("synthetic")
        primary, matched = result["primary"], result["other_dogs_from_the_same_sessions"]
        self.assertGreater(primary["ci"][0], 0)
        self.assertLess(matched["ci"][1], 0)
        self.assertEqual(result["verdict"], "not shown once sessions are matched")
        self.assertEqual(t.verdict(primary, {**matched, "ci": [0, 0.5]}), result["verdict"])
        self.assertEqual(t.verdict(primary, {"number": None}), "insufficient")
        self.assertEqual(t.verdict(primary, {**matched, "resamples_without_a_value": t.DRAWS}), "insufficient")
        self.assertEqual(t.verdict(primary, primary), t.verdict(primary))

    def test_sessions_matched_by_hand(self):
        x = np.nan
        kind = np.array([[1, 0, x, x, x, x], [1, 1, x, x, x, x], [0, 1, x, x, x, x]])
        a, c = t.matched_rows(kind)  # dog 0: its 1 in session A against B of the others (1, 1), its 0 in B against A (1, 0)
        np.testing.assert_allclose([a[0, 0], c[0, 0]], [0, (1 + 1 / 2) / 2])
        self.assertTrue(np.isnan(t.matched_rows(kind, np.array([[3.0, 0, 0]]))[1][0, 0]))

    def test_a_shared_course_looks_consistent_only_without_matching(self):
        rng, pooled, matched = np.random.default_rng(4), [], []
        for _ in range(12):  # early sessions bark, late ones whine, for all dogs; every dog is seen early or late only
            late = rng.uniform(size=200) < 0.5
            kind = (rng.uniform(size=(200, 6)) < np.array([.1, .1, .1, .9, .9, .9])).astype(float)
            kind[np.where(late[:, None], np.arange(6) < 3, np.arange(6) >= 3)] = np.nan
            pooled.append(t.number(t.pairs(kind))[0])
            matched.append(t.score_of(*t.matched_rows(kind))[0])
        self.assertGreater(np.mean(pooled), 0.4)
        self.assertLess(abs(np.mean(matched)), 0.05)


if __name__ == "__main__":
    unittest.main()
