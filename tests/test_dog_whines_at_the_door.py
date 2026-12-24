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
        x, m = t.overlap(calls, door, [0, 1])  # the third dog never calls
        np.testing.assert_allclose(m, [[0.75, 0], [0.5, 0.5]])
        np.testing.assert_allclose(x, [0.75, 0])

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
