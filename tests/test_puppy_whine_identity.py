import tempfile
import unittest

from experiments import puppy_whine_identity as study

np = study.np


def synthetic(identity, puppies=20, features=8, seed=0):
    """Four days, a condition per day rotated across puppies, three litters, large day and condition shifts."""
    rng = np.random.default_rng(seed)
    conditions = np.array(["CONTROL", "HARNESS", "PHEROMONE", "BOTH"])
    profile = rng.normal(size=(puppies, features))
    rows = [(p, d, conditions[(p + d) % 4]) for p in range(puppies) for d in range(1, 5)]
    puppy = np.array([r[0] for r in rows])
    day = np.array([r[1] for r in rows])
    cond = np.array([r[2] for r in rows])
    shift = {c: rng.normal(scale=5, size=features) for c in conditions}
    x = np.array([identity * profile[p] + 3 * d + shift[c] for p, d, c in rows]) + rng.normal(size=(len(rows), features))
    return dict(puppy=puppy, day=day, condition=cond, litter=puppy % 3, acoustic=x,
                behaviour=rng.normal(size=(len(rows), 3)), intensity=rng.normal(size=(len(rows), 1)),
                rows_total=len(rows))


@unittest.skipIf(np is None, "numpy not installed")
class PuppyWhineIdentityTest(unittest.TestCase):
    def test_cells_are_centred(self):
        d = synthetic(1.0)
        x = study.by_cell(d["acoustic"], d["day"], d["condition"])
        for cell in set(zip(d["day"], d["condition"])):
            rows = (d["day"] == cell[0]) & (d["condition"] == cell[1])
            self.assertTrue(np.all(np.abs(x[rows].mean(axis=0)) < 0.5))
        self.assertLessEqual(np.abs(x).max(), 3.0)

    def test_identical_vectors_tie_at_half(self):
        puppy = np.repeat(np.arange(3), 2)
        day = np.tile([1, 2], 3)
        s, c, _, _ = study.score(np.zeros((6, 2)), puppy, day, 3)
        self.assertEqual(study.accuracy(s, c), 0.5)
        self.assertEqual(c.sum(), 2 * 3)

    def test_stable_profile_is_found_and_absent_profile_is_not(self):
        strong = study.run(synthetic(2.0), null_draws=40, boot_draws=100)
        self.assertGreater(strong["arms"]["primary_acoustic"]["pairwise_accuracy"], 0.9)
        self.assertLess(strong["arms"]["primary_acoustic"]["p"], 0.05)
        self.assertEqual(strong["verdict"], "supported within scope")
        self.assertGreater(strong["S2_within_litter"]["pairwise_accuracy"], 0.8)
        self.assertAlmostEqual(strong["arms"]["C1_behaviour"]["pairwise_accuracy"], 0.5, delta=0.1)
        null = study.run(synthetic(0.0, seed=1), null_draws=40, boot_draws=100)
        self.assertAlmostEqual(null["arms"]["primary_acoustic"]["pairwise_accuracy"], 0.5, delta=0.1)
        self.assertNotEqual(null["verdict"], "supported within scope")


class PuppyWhineInputTest(unittest.TestCase):
    def test_wrong_file_is_refused(self):
        with tempfile.NamedTemporaryFile(suffix=".xlsx") as f:
            f.write(b"not the table")
            f.flush()
            with self.assertRaises(ValueError):
                study.load(f.name)


if __name__ == "__main__":
    unittest.main()
