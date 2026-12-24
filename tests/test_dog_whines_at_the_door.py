import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import dog_whines_at_the_door as t

t.DRAWS = 1000


def world(link=0.0, course=0.0, keen=0.0, dogs=50, seed=0):
    """`link`: a dog whines more in its own door episodes; `course`: all dogs do both more in episode 5; `keen`: some
    dogs do much more of both everywhere."""
    rng = np.random.default_rng(seed)
    common = course * np.array([0, 0, 0, 0, 1.0, 0, 0])
    much = np.exp(keen * rng.normal(size=(dogs, 1)))
    own = rng.normal(size=(dogs, 7))
    door = rng.poisson(20 * much * np.exp(common + 0.8 * own)).astype(float)
    whines = rng.poisson(4 * much * np.exp(common + link * own)).astype(float)
    return {"whines": whines, "door": door}


class DoorTest(unittest.TestCase):
    def test_finds_a_link_inside_dogs_in_both_directions(self):
        self.assertTrue(t.verdict(t.compare(world(link=0.8), "whines", "door")).startswith("supported"))
        self.assertTrue(t.verdict(t.compare(world(link=-0.8), "whines", "door")).startswith("contradicted"))

    def test_a_shared_course_and_keen_dogs_do_not_count(self):
        means = [t.compare(world(course=1.5, keen=1, seed=s), "whines", "door")["mean"] for s in range(20)]
        self.assertLess(abs(np.mean(means)), 0.01)

    def test_false_alarms(self):
        hits = sum(t.verdict(t.compare(world(course=1, seed=s), "whines", "door")) != "inconclusive" for s in range(60))
        self.assertLessEqual(hits, 8)

    def test_by_hand(self):
        calls = np.array([[2.0, 0], [1, 1], [0, 0]])
        door = np.array([[3.0, 1], [0, 5], [4, 4]])
        m = t.overlap(calls, door, [0, 1])  # the third dog never calls
        np.testing.assert_allclose(m, [[0.75, 0], [0.5, 0.5]])
        self.assertAlmostEqual(t.summary(m)["mean"], 0.375)

    def test_other_dogs_are_taken_from_the_resample(self):
        m = np.array([[0.9, 0.2, 0.4], [0.1, 0.8, 0.3], [0.5, 0.6, 0.7]])
        whole = t.centred(m, np.ones((1, 3)))[0]
        self.assertAlmostEqual(whole, np.mean([0.9 - 0.3, 0.8 - 0.2, 0.7 - 0.55]))
        # dog 0 twice, dog 1 once, dog 2 not drawn: a copy of a dog is not "another dog"
        self.assertAlmostEqual(t.centred(m, np.array([[2.0, 1, 0]]))[0], (2 * (0.9 - 0.2) + (0.8 - 0.1)) / 3)
        self.assertAlmostEqual(t.centred(m, np.array([[0.0, 1, 1]]))[0], ((0.8 - 0.3) + (0.7 - 0.6)) / 2)
        self.assertTrue(np.isnan(t.centred(m, np.array([[3.0, 0, 0]]))[0]))

    def test_too_few_dogs_give_no_result(self):
        d = {"whines": np.array([[1.0] * 7, [0.0] * 7]), "door": np.array([[1.0] * 7, [1.0] * 7])}
        r = t.compare(d, "whines", "door")
        self.assertEqual((r["dogs"], r["mean"], r["p"]), (1, None, None))
        self.assertEqual(t.verdict(r), "insufficient")

    def test_blank_negative_and_odd_fields_stop_the_run(self):
        for bad in ("", "-1", "nan", "inf", "x"):
            with self.assertRaises(SystemExit):
                t.number(bad)
        self.assertEqual(t.number(" 2,5 "), 2.5)

    def test_reads_the_uneven_column_names(self):
        head = ["Dog Number"]
        for stem in t.COLUMNS.values():
            head += [f"{stem} Ep1"] + [f"{stem} Ep {e}" for e in range(2, 8)]
        row = ["1"] + [f"{i},5" for i in range(len(head) - 1)]
        d = t.table([head, row, [""] * len(head)])
        np.testing.assert_allclose(d["whines"], [[i + 0.5 for i in range(7)]])
        with self.assertRaises(SystemExit):
            t.table([head[:-1], row[:-1]])


if __name__ == "__main__":
    unittest.main()
