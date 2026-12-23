import importlib.util
import unittest

from experiments import t39_type_triplets as tt

READY = tt.np is not None and importlib.util.find_spec("scipy") is not None


class VerdictTest(unittest.TestCase):
    def test_falsifier_is_checked_first(self):
        self.assertEqual(tt.verdict((0.51, 0.54), (0.01, 0.05)), "contradicted")
        self.assertEqual(tt.verdict((0.56, 0.70), (0.01, 0.10)), "supported within scope")
        self.assertEqual(tt.verdict((0.56, 0.70), (-0.01, 0.10)), "inconclusive")
        self.assertEqual(tt.verdict((0.49, 0.60), (0.01, 0.10)), "inconclusive")


@unittest.skipIf(not READY, "needs numpy and scipy")
class TripletTest(unittest.TestCase):
    def setUp(self):
        np = tt.np
        # dogs 0 and 1 on dates 0 and 1; types Pant (0) and Growl (1); one feature
        self.y = np.array([0, 1, 0, 1, 0, 1])
        self.dog = np.array([0, 0, 1, 1, 1, 1])
        self.date = np.array([0, 0, 1, 1, 1, 1])
        self.session = np.array([0, 0, 1, 1, 2, 2])
        self.length = np.array([0.5, 0.5, 0.5, 0.54, 0.4, 0.8])
        self.x = np.array([0.0, 10.0, 1.0, 9.0, 1.0, 9.0])

    def trips(self, **k):
        return tt.triplets(self.y, self.dog, tt.np.log(self.length), tt.np.ones(6, bool), **k)

    def test_matching_and_sessions(self):
        pg = dict(zip(tt.PAIRS, self.trips()))[(0, 1)]
        # dog 1: pant 2 with growl 3 (log ratio 0.077); pant 4 (0.4 s) matches no growl
        pairs = {(int(p), int(n)) for p, n in zip(pg[1], pg[2])}
        self.assertEqual(pairs, {(0, 1), (2, 3)})
        unmatched = dict(zip(tt.PAIRS, self.trips(matched=False)))[(0, 1)]
        self.assertEqual(len(unmatched[1]), 1 + 4)
        same = dict(zip(tt.PAIRS, self.trips(matched=False, session=self.session)))[(0, 1)]
        self.assertEqual({(int(p), int(n)) for p, n in zip(same[1], same[2])}, {(0, 1), (2, 3), (4, 5)})

    def test_scores_skip_the_anchor_dog_and_halve_ties(self):
        np = tt.np
        dist = np.abs(self.x[:, None] - self.x[None])
        dog_date = np.array([0, 1])
        S, W = tt.tally(dist, self.trips(), self.dog, self.date, dog_date)
        acc, per = tt.accuracy(S, W, np.ones((1, 2)), dog_date)
        self.assertEqual(acc[0], 1.0)
        # Pant>Growl: anchor 0 with dog 1's (2, 3); anchors 2 and 4 with dog 0's (0, 1)
        self.assertEqual(W[tt.PAIRS.index((0, 1))].sum(), 3)
        tie = tt.tally(np.zeros((6, 6)), self.trips(), self.dog, self.date, dog_date)
        self.assertEqual(tt.accuracy(*tie, np.ones((1, 2)), dog_date)[0][0], 0.5)
        # a draw without date 1 leaves no triplet: every type pair crosses the two dates
        acc, per = tt.accuracy(S, W, np.array([[2.0, 0.0]]), dog_date)
        self.assertTrue(np.isnan(per).all())
        cross = tt.tally(dist, self.trips(), self.dog, self.date, dog_date, cross_date=True)
        self.assertEqual(cross[1].sum(), W.sum())  # each dog is alone on its date here

    def test_zscore_and_stop_rule(self):
        np = tt.np
        z = tt.zscore(np.array([[1.0, 5.0], [3.0, 5.0]]))
        self.assertTrue(np.allclose(z, [[-1, 0], [1, 0]]))
        self.assertEqual(tt.kept_types(self.y, self.dog, np.ones(6, bool)), [])
        y = np.repeat([0, 1], 5)
        dog = np.r_[np.arange(5), np.arange(4), 0]
        self.assertEqual(tt.kept_types(y, dog, np.ones(10, bool)), [0])


@unittest.skipIf(not READY, "needs numpy and scipy")
class ExploreTest(unittest.TestCase):
    """The exploratory per-dog tally gives the scored date values, and leaving dogs out drops their triplets."""

    def setUp(self):
        from experiments import t39_type_triplets_explore as ex
        np = tt.np
        self.ex, rng = ex, np.random.default_rng(3)
        self.dog = np.repeat([0, 1, 2], 6)
        self.y = np.tile(np.repeat([0, 1], 3), 3)
        self.date = np.array([0, 0, 1])[self.dog]  # dogs 0 and 1 share date 0
        x = rng.normal(size=18) + 2 * self.y
        self.dist = np.abs(x[:, None] - x[None])
        self.loglen = np.zeros(18)

    def tallies(self, keep):
        trips = tt.triplets(self.y, self.dog, self.loglen, keep)
        return trips, {"V": self.ex.by_dog(self.dist, trips, self.dog, 3),
                       "B": self.ex.by_dog(tt.np.zeros((18, 18)), trips, self.dog, 3)}

    def test_dog_tally_matches_date_tally(self):
        np = tt.np
        dog_date = np.array([0, 0, 1])
        trips, tallies = self.tallies(np.ones(18, bool))
        S, W = tt.tally(self.dist, trips, self.dog, self.date, dog_date)
        m = tt.draws(2)
        got = self.ex.scores(tallies, np.ones(3), m[:, dog_date])
        point, _ = tt.accuracy(S, W, np.ones((1, 2)), dog_date)
        self.assertAlmostEqual(got["V"]["accuracy"], round(float(point[0]), 4))
        # every draw weighs each triplet as the scored run does (draws without a date pair stay empty)
        np.testing.assert_allclose(tt.accuracy(*tallies["V"], m[:, dog_date], np.arange(3))[0],
                                   tt.accuracy(S, W, m, dog_date)[0], equal_nan=True)
        self.assertEqual(got["B"]["accuracy"], 0.5)

    def test_leaving_a_dog_out_drops_its_triplets(self):
        np = tt.np
        _, tallies = self.tallies(np.ones(18, bool))
        got = self.ex.scores(tallies, np.array([1.0, 1.0, 0.0]), tt.draws(2)[:, [0, 0, 1]])
        trips, alone = self.tallies(self.dog != 2)
        S, W = alone["V"]
        self.assertAlmostEqual(got["V"]["accuracy"], round(float(tt.accuracy(S, W, np.ones((1, 3)), np.arange(3))[0][0]), 4))
        out = self.ex.leave_out(tallies, tt.draws(2)[:, [0, 0, 1]], 3, k=1)
        self.assertEqual(out["sets"], 3)
        self.assertEqual(sum(out["verdicts"].values()), 3)


if __name__ == "__main__":
    unittest.main()
