import unittest

from experiments import puppy_whine_identity as study
from experiments import puppy_whine_room_split as split

np = study.np
ROOM = {"CONTROL": 0, "HARNESS": 0, "PHEROMONE": 1, "BOTH": 1}


def synthetic(identity, room_specific, puppies=24, features=8, seed=0):
    """Four days, each puppy gets each condition once, three litters, large day and condition shifts.
    `room_specific` adds a separate profile per puppy and room (a puppy x room interaction)."""
    rng = np.random.default_rng(seed)
    conditions = np.array(split.CONDITIONS)
    profile = rng.normal(size=(puppies, features))
    per_room = rng.normal(size=(puppies, 2, features))
    rows = [(p, d, conditions[(p + d) % 4]) for p in range(puppies) for d in range(1, 5)]
    puppy, day, cond = (np.array([r[k] for r in rows]) for k in range(3))
    shift = {c: rng.normal(scale=5, size=features) for c in conditions}
    x = np.array([identity * profile[p] + room_specific * per_room[p, ROOM[c]] + 3 * d + shift[c]
                  for p, d, c in rows]) + rng.normal(size=(len(rows), features))
    return dict(puppy=puppy, day=day, condition=cond, litter=puppy % 3, acoustic=x,
                behaviour=rng.normal(size=(len(rows), 3)))


@unittest.skipIf(np is None, "numpy not installed")
class PuppyWhineRoomSplitTest(unittest.TestCase):
    def test_swap_rule_matches_dot_product_rule(self):
        d = synthetic(1.0, 0.0, puppies=9)
        x = study.by_cell(d["acoustic"], d["day"], d["condition"])
        s, c, g = split.pair_score(x, d["puppy"], d["day"], d["condition"], "CONTROL", "BOTH", 9)
        a = {p: x[k] for k, p in enumerate(d["puppy"]) if d["condition"][k] == "CONTROL"}
        b = {p: x[k] for k, p in enumerate(d["puppy"]) if d["condition"][k] == "BOTH"}
        for i in range(9):
            for j in range(i + 1, 9):
                self.assertEqual(s[i, j], float((a[i] - a[j]) @ (b[i] - b[j]) > 0))
        self.assertEqual(c.sum(), 36)
        self.assertTrue(set(g[c > 0]) <= {1.0, 1.5, 2.0, 2.5, 3.0})

    def test_cell_shuffle_keeps_one_row_per_condition(self):
        d = synthetic(1.0, 0.0)
        cells = d["day"] * 10 + np.array([split.CONDITIONS.index(c) for c in d["condition"]])
        for p in study.shuffles(d["puppy"], cells, 5, np.random.default_rng(0)):
            self.assertEqual(len(set(zip(p.tolist(), d["condition"].tolist()))), len(p))

    def test_puppy_profile_passes_and_room_profile_meets_falsifier(self):
        stable = split.run(synthetic(2.0, 0.0), null_draws=40, boot_draws=200)
        self.assertGreater(stable["primary"]["acc_A_room_differs"], 0.8)
        self.assertLess(abs(stable["primary"]["delta_B_minus_A"]), 0.05)
        self.assertNotEqual(stable["verdict"], "falsifier met")
        roomy = split.run(synthetic(1.0, 2.0, seed=1), null_draws=40, boot_draws=200)
        self.assertGreater(roomy["primary"]["delta_ci95"][0], 0)
        self.assertEqual(roomy["verdict"], "falsifier met")
        absent = split.run(synthetic(0.0, 0.0, seed=2), null_draws=40, boot_draws=200)
        self.assertAlmostEqual(absent["primary"]["acc_A_room_differs"], 0.5, delta=0.1)
        self.assertNotEqual(absent["verdict"], "supported within scope")

    def test_decision_order(self):
        self.assertEqual(split.decide(0.001, 0.9, 0.01, 0.04), "falsifier met")
        self.assertEqual(split.decide(0.001, 0.9, -0.02, 0.04), "supported within scope")
        self.assertEqual(split.decide(0.001, 0.9, -0.02, 0.06), "inconclusive")
        self.assertEqual(split.decide(0.2, 0.45, -0.02, 0.04), "inconclusive")


if __name__ == "__main__":
    unittest.main()
