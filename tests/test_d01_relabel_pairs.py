import unittest

try:
    from experiments.d01_relabel_pairs import pairs
except ImportError:  # the offline CI has no third-party packages
    pairs = None


@unittest.skipIf(pairs is None, "needs numpy and scipy")
class PairsTest(unittest.TestCase):
    def test_one_to_one_maximum_overlap_with_50_ms_floor(self):
        reviewed = [(0.0, 1.0, "Pant"), (1.0, 2.0, "Growl"), (5.0, 5.04, "Other")]
        # first[0] overlaps both reviewed events; the assignment must give each reviewed event its best
        # partner, and the 40 ms overlap with reviewed[2] is below the floor, so that event stays unpaired.
        first = [(0.9, 1.9, "Grunt"), (0.0, 0.95, "Pant"), (4.0, 5.04, "Other")]
        self.assertEqual(sorted(pairs(reviewed, first)), [(0, 1), (1, 0)])

    def test_empty_layer(self):
        self.assertEqual(pairs([], [(0.0, 1.0, "Pant")]), [])


if __name__ == "__main__":
    unittest.main()
