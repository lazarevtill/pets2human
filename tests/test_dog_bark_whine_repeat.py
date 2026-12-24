import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:  # the offline CI has no third-party packages
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("needs numpy") from exc

from experiments import dog_bark_whine_repeat as t


def world(link=0.0, trait=0.0, camera=0.0, dogs=17, seed=0):
    """`link`: change of wagging in whining minutes; `trait`: whining dogs wag less in every video; `camera`: videos
    taken by a person have more barking and more wagging."""
    rng = np.random.default_rng(seed)
    person, whiny = np.arange(28) % 4 == 0, rng.uniform(-1, 1, (dogs, 1))
    whine = rng.uniform(size=(dogs, 28)) < np.clip(0.5 + 0.3 * whiny - 0.4 * camera * person, 0.05, 0.95)
    calls = rng.uniform(size=(dogs, 28)) < 0.3
    wag = np.clip(0.5 + link * whine - trait * whiny + camera * 0.3 * person + 0.2 * rng.normal(size=(dogs, 28)), 0, 1) * 12
    return {"bark": np.where(calls & ~whine, 6.0, 0), "whine": np.where(calls & whine, 6.0, 0), "wagging": wag}


class RepeatTest(unittest.TestCase):
    def test_verdicts(self):
        self.assertEqual(t.verdict(t.compare(world(link=-0.25))), "repeated in other dogs")
        self.assertTrue(t.verdict(t.compare(world(link=0.2, dogs=60))).startswith("not repeated"))
        self.assertAlmostEqual(t.compare(world(link=-0.2, dogs=600))["difference"], -0.2, delta=0.03)

    def test_dogs_and_ways_of_filming_do_not_count(self):
        for k in ({"trait": 0.4}, {"camera": 1.0}):
            means = [t.compare(world(seed=s, dogs=40, **k))["difference"] for s in range(12)]
            self.assertLess(abs(np.mean(means)), 0.02)

    def test_false_alarms(self):
        hits = sum(t.compare(world(seed=s))["p"] < 0.05 for s in range(100))
        self.assertLessEqual(hits, 11)

    def test_by_hand(self):
        kind = np.full((2, 28), np.nan)
        value = np.zeros((2, 28))
        kind[0, [1, 2, 3]], value[0, [1, 2, 3]] = [1, 0, 0], [1, 3, 5]  # webcam videos of dog 0
        kind[0, [0, 5]] = [0, 0]  # filmed by a person against by webcam: another stratum
        value[0, 5] = 4
        kind[1, [1, 2]] = [1, 1]  # dog 1 never changes
        top, bottom = t.contributions(kind, value, np.ones(kind.shape, bool))
        self.assertEqual(len(top), 1)
        self.assertAlmostEqual(top[0] / bottom[0], 1 - (3 + 5 + 4) / 3)

    def test_other_sheets_are_left_after_their_first_cell(self):
        class Sheet:
            def __init__(self, first):
                self.first, self.asked = first, []

            def iter_rows(self, min_row, max_row, min_col, max_col, values_only):
                self.asked.append((min_row, max_row, min_col, max_col))
                if max_col == 1:
                    return iter([(self.first,)])
                label = next(v[1] for v in t.ROWS.values() if v[0] == min_row)
                return iter([(label,) + (1,) * 28])

        other, dog = Sheet("CORT"), Sheet("DOG NAME #")
        self.assertIsNone(t.read_dog(other))
        self.assertEqual(other.asked, [(1, 1, 1, 1)])
        got = t.read_dog(dog)
        self.assertEqual(sorted(got), sorted(t.ROWS))
        self.assertEqual({a[0] for a in dog.asked[1:]}, {v[0] for v in t.ROWS.values()})

    def test_unknown_values_and_few_dogs(self):
        got = t.intervals([0, 12, 17, -1, None, "x"])
        np.testing.assert_array_equal(np.isnan(got), [False, False, True, True, True, True])
        np.testing.assert_array_equal(t.label(np.array([1.0, 0, np.nan]), np.array([1.0, 2, 3])), [np.nan, 1, np.nan])
        few = t.compare(world(dogs=3))
        self.assertIsNone(few["difference"])
        self.assertEqual(t.verdict(few), "insufficient")

    def test_unknown_proximity_is_not_no_proximity(self):
        d = {"near": np.array([[0.0, 0], [np.nan, np.nan], [0, 3], [0, np.nan]]), "touch": np.zeros((4, 2)),
             "bark": np.zeros((4, 2))}
        np.testing.assert_array_equal(t.no_recorded_proximity(d), [True, False, False, False])

    def test_a_change_linked_to_the_day_drops_out_of_the_same_day_view(self):
        rng, plain, same = np.random.default_rng(3), [], []
        for _ in range(8):
            busy = np.repeat(rng.uniform(size=(60, 7)) < 0.5, 4, 1)  # on busy days more barking and more wagging
            whine = rng.uniform(size=busy.shape) < np.where(busy, 0.2, 0.8)
            d = {"bark": np.where(whine, 0, 6.0), "whine": np.where(whine, 6.0, 0), "wagging": np.where(busy, 9.0, 3) + rng.normal(size=busy.shape)}
            plain.append(t.compare(d)["difference"])
            same.append(t.compare(d, same_day=True)["difference"])
        self.assertLess(np.mean(plain), -0.2)
        self.assertLess(abs(np.mean(same)), 0.02)


if __name__ == "__main__":
    unittest.main()
