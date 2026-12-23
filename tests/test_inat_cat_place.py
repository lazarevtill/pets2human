"""Synthetic checks of the place split of the iNaturalist cat background test. No audio, no coordinates of
real observations, no animal evidence."""

import unittest
from unittest import mock

from experiments import inat_cat_place as place
from experiments import inat_background_recorder as harness

np = place.np
OPEN = {"location": "10.0,20.0", "obscured": False, "geoprivacy": None, "taxon_geoprivacy": None,
        "positional_accuracy": 30, "license_code": "cc-by-nc"}


class Rules(unittest.TestCase):
    def test_great_circle_distance(self):
        self.assertAlmostEqual(place.km((0, 0), (1, 0)), 111.195, places=2)
        self.assertEqual(place.km((48.1, 11.5), (48.1, 11.5)), 0)
        self.assertAlmostEqual(place.km((48.1, 11.5), (48.101, 11.5)), place.km((48.101, 11.5), (48.1, 11.5)))

    def test_rights_and_privacy_checked_before_location(self):
        class Restricted(dict):
            def get(self, key, default=None):
                if key == "location":
                    raise AssertionError("read coordinates without eligibility")
                return super().get(key, default)

        for change in ({"license_code": None}, {"obscured": True}, {"geoprivacy": "private"},
                       {"taxon_geoprivacy": "obscured"}):
            self.assertFalse(place.eligible(Restricted(OPEN, **change)))

    def test_observation_eligibility(self):
        self.assertTrue(place.eligible(OPEN))
        self.assertTrue(place.eligible({**OPEN, "positional_accuracy": None, "geoprivacy": "open"}))
        for change in ({"location": None}, {"obscured": True}, {"geoprivacy": "obscured"},
                       {"geoprivacy": "private"}, {"taxon_geoprivacy": "obscured"}, {"positional_accuracy": 1001},
                       {"license_code": None}, {"license_code": "cc-by-nd"}):
            self.assertFalse(place.eligible({**OPEN, **change}), change)


@unittest.skipIf(np is None, "needs numpy and scipy")
class Blocks(unittest.TestCase):
    def test_block_place_needs_every_recording_placed_and_close(self):
        v = np.zeros(25)
        records = [{"id": 1, "observer": 0, "day": 1, "background": v}, {"id": 2, "observer": 0, "day": 1, "background": v},
                   {"id": 3, "observer": 0, "day": 2, "background": v}, {"id": 4, "observer": 0, "day": 2, "background": v},
                   {"id": 5, "observer": 0, "day": 3, "background": v}, {"id": 6, "observer": 0, "day": 3, "background": None},
                   {"id": 7, "observer": 0, "day": 4, "background": v}, {"id": 8, "observer": 0, "day": 4, "background": v}]
        where = {1: (48.0, 11.0), 2: (48.001, 11.0), 3: (48.0, 11.0), 4: (48.01, 11.0), 5: (48.0, 11.0), 7: (48.0, 11.0)}
        keys = [(0, 1), (0, 2), (0, 3), (0, 4)]
        got = place.block_places(records, keys, where)
        self.assertAlmostEqual(got[0][0], 48.0005)  # 0.11 km apart: kept, median place
        self.assertIsNone(got[1])  # 1.1 km apart
        self.assertEqual(got[2], (48.0, 11.0))  # a recording without background does not count
        self.assertIsNone(got[3])  # one recording without a place

    def test_pair_classes(self):
        cls = place.pair_class([(48.0, 11.0), (48.0015, 11.0), (48.005, 11.0), (48.02, 11.0), None])
        self.assertEqual(cls[0, 1], 1)  # 0.17 km
        self.assertEqual(cls[0, 2], 0)  # 0.56 km: neither
        self.assertEqual(cls[0, 3], 2)  # 2.2 km
        self.assertEqual(cls[0, 4], 0)
        self.assertTrue((cls == cls.T).all())

    def test_level_is_summary_coefficient_zero(self):
        x = np.random.default_rng(1).normal(0, 300, 8000)
        segments = [x[80 * j:80 * j + 200] for j in range(0, 90, 3)]
        self.assertAlmostEqual(place.c0(*segments).std(), harness.summary(*segments)[12], places=10)


def synthetic(rng, follows, observers=14):
    """Each observer: two dates at home and two at a far place, each place its own; `follows` sets the signature."""
    records, where, sid = [], {}, 0
    for o in range(observers):
        home, away = (40 + o, 10.0), (40 + o, 10.5)
        sig = {"observer": [rng.normal(size=25)] * 2, "place": [rng.normal(size=25), rng.normal(size=25)]}[follows]
        for d, (spot, s) in enumerate(((home, sig[0]), (home, sig[0]), (away, sig[1]), (away, sig[1]))):
            sid += 1
            where[sid] = (spot[0] + .0001 * d, spot[1])
            records.append({"id": sid, "observer": o, "day": 100 * d + o, "fmt": ("aac", 44100),
                            "background": 2 * s + rng.normal(size=25), "level": rng.normal(size=1) + o})
    metric = [{"background": rng.normal(size=25), "level": rng.normal(size=1)} for _ in range(60)]
    return records, metric, where


@unittest.skipIf(np is None, "needs numpy and scipy")
@mock.patch.multiple(harness, ORDERS=200, DRAWS=400)
class Scoring(unittest.TestCase):
    def test_place_signature_matches_near_not_far(self):
        # one signature per place, so the far arm varies with the draw: 40 observers keep it near 0.5
        out = place.score_place(*synthetic(np.random.default_rng(4), "place", observers=40))
        self.assertEqual(out["place_arms"]["observers_with_far_pair"], 40)
        self.assertEqual(out["place_arms"]["observers_with_both"], 40)
        self.assertEqual(out["place_arms"]["date_pairs"], {"near": 80, "far": 160})
        self.assertGreater(out["secondary_near"]["estimate"], .85)
        self.assertLess(abs(out["primary_far"]["estimate"] - .5), .15)
        self.assertGreater(out["near_minus_far"]["ci95"][0], 0)
        self.assertIn("level_only", out["checks"])

    def test_verdict_rule(self):
        self.assertTrue(place.verdict({"ci95": [.55, .8], "p": .01}, {}).startswith("supported"))
        self.assertTrue(place.verdict({"ci95": [.4, .6], "p": .3}, {"ci95": [.51, .9]}).startswith("contradicted"))
        self.assertEqual(place.verdict({"ci95": [.4, .61], "p": .3}, {"ci95": [.51, .9]}), "inconclusive")
        self.assertEqual(place.verdict({"ci95": [.4, .6], "p": .3}, {"ci95": [.5, .9]}), "inconclusive")
        self.assertEqual(place.verdict({"ci95": [.4, .6], "p": .3}, {"estimable": False}), "inconclusive")
        self.assertEqual(place.verdict({"ci95": [.51, .8], "p": .06}, {}), "inconclusive")

    def test_observer_signature_matches_both(self):
        out = place.score_place(*synthetic(np.random.default_rng(3), "observer"))
        self.assertGreater(out["primary_far"]["estimate"], .85)
        self.assertGreater(out["secondary_near"]["estimate"], .85)
        self.assertTrue(out["verdict"].startswith("supported within scope"))
        self.assertGreater(out["checks"]["level_only"]["far"]["estimate"], .85)  # level planted per observer
        self.assertFalse(any(k.startswith("_") for k in out["primary_far"]))

    def test_difference_not_estimable_with_a_thin_arm(self):
        records, metric, where = synthetic(np.random.default_rng(3), "observer")
        keys, vectors = harness.blocks(records, "background", place.whitener(
            np.array([m["background"] for m in metric]), np.zeros(len(metric))))
        rng = np.random.default_rng(1)
        order, rows = harness.shuffles(len(keys), rng), harness.matchings(keys)
        thin = rows[np.isin(rows[:, :2], [0, 1, 2]).all(1)]  # 3 observers: 3 observer pairs
        self.assertTrue(place.difference(vectors, rows, rows, order, rng)["estimable"])
        self.assertFalse(place.difference(vectors, rows, thin, order, rng)["estimable"])

    def test_stop_rule(self):
        records, metric, where = synthetic(np.random.default_rng(4), "observer", observers=9)
        out = place.score_place(records, metric, where)
        self.assertTrue(out["verdict"].startswith("inconclusive (stop rule"))
        self.assertNotIn("primary_far", out)


if __name__ == "__main__":
    unittest.main()
