"""Synthetic checks only; no animal recordings are used."""

import unittest

try:
    import numpy as np

    from experiments import t59_distance_novelty as t
    from experiments import t59_distance_novelty_explore as e
    if t.np is None:
        t = None
except ImportError:
    t = None


def synthetic(centres, dogs=10, spread=1.0, seed=0):
    """Five breeds of `dogs` dogs (half per sex), 20 clips each, around per-breed centres."""
    rng = np.random.default_rng(seed)
    breed = np.repeat(np.arange(len(centres)), dogs)
    sex = np.tile(np.arange(dogs) % 2, len(centres))
    dog_mean = np.asarray(centres, float)[breed] + rng.normal(0, 0.3, (len(breed), len(centres[0])))
    x = np.repeat(dog_mean, t.CLIPS, axis=0) + rng.normal(0, spread, (len(breed) * t.CLIPS, len(centres[0])))
    return x, breed, sex


@unittest.skipIf(t is None, "needs experiments/dogspeak_requirements.txt")
class DistanceNoveltyTest(unittest.TestCase):
    names = ["a", "b", "c", "d", "e"]

    def test_cells_follow_the_round_and_fold_layout(self):
        _, breed, sex = synthetic([[0, 0]] * 5, dogs=9)
        grid = t.cells(breed, sex)
        self.assertEqual(len(grid), 25)
        self.assertEqual(t.counts(grid, breed, self.names), {n: (9, 36) for n in self.names})
        for _, _, _, held, fake in grid:  # the pseudo-novel half is half of each breed, rounded down
            for b in np.unique(breed[held]):
                self.assertEqual(fake[breed[held] == b].sum(), (breed[held] == b).sum() // 2)

    def test_cells_match_59s_draw_lines(self):
        # h3_unseen_breed.run's draws, copied verbatim, on #59's breed sizes and random sexes
        breed = np.repeat(np.arange(5), [20, 26, 24, 25, 31])
        sex = np.random.default_rng(5).integers(0, 2, len(breed))
        grid = iter(t.cells(breed, sex))

        def by_breed(dogs):
            return [dogs[breed[dogs] == b] for b in np.unique(breed[dogs])]
        for r in np.unique(breed):
            rng = np.random.default_rng(t.SEED + r)
            trained, novel = np.flatnonzero(breed != r), np.flatnonzero(breed == r)
            fold = t.dog_folds(breed[trained] * (sex.max() + 1) + sex[trained], rng)
            train = [trained[fold != k] for k in range(t.FOLDS)]
            held = [trained[fold == k] for k in range(t.FOLDS)]
            [np.concatenate([rng.permutation(d)[:round(0.2 * len(d))] for d in by_breed(x)]) for x in train]
            pseudo = [np.concatenate([rng.permutation(d)[:len(d) // 2] for d in by_breed(h)]) for h in held]
            for k in range(t.FOLDS):
                _, nv, tr, hd, fake = next(grid)
                np.testing.assert_array_equal(nv, novel)
                np.testing.assert_array_equal(tr, train[k])
                np.testing.assert_array_equal(hd, held[k])
                np.testing.assert_array_equal(np.sort(hd[fake]), np.sort(pseudo[k]))

    def test_distance_to_the_nearest_centroid_by_hand(self):
        x = np.repeat(np.array([[0.0], [2], [4], [0]]), t.CLIPS, axis=0)
        x[1::2] += 1  # every dog has mean +0.5 and SD 0.5 around its value
        breed = np.array([0, 0, 1, 2])
        got = t.clip_distances(x, breed, np.array([0, 2]), np.array([1, 3]))
        ref = np.r_[x[:t.CLIPS], x[2 * t.CLIPS:3 * t.CLIPS]]  # reference dogs 0 and 2
        mu, sd = ref.mean(), ref.std()
        expected = np.minimum(abs((x[t.CLIPS:2 * t.CLIPS, 0] - mu) / sd - (0.5 - mu) / sd),
                              abs((x[t.CLIPS:2 * t.CLIPS, 0] - mu) / sd - (4.5 - mu) / sd))
        np.testing.assert_allclose(got[0], expected)
        self.assertEqual(got.shape, (2, t.CLIPS))

    def test_clip_pairs_count_shares_of_clip_pairs(self):
        ca, cb = np.zeros((1, t.CLIPS)), np.zeros((2, t.CLIPS))
        ca[0, :10] = 1  # half of the novel clips beat everything, half tie
        cb[1] = 2       # the second known dog beats every novel clip
        _, _, h = t.clip_pairs(np.array([0]), np.array([1, 2]), ca, cb)
        np.testing.assert_allclose(h, [[0.75, 0.0]])

    def test_a_breed_between_the_others_is_flagged_and_the_control_is_not(self):
        centres = [[4, 4], [4, -4], [0, 0], [-4, 4], [-4, -4]]
        out = t.run(*synthetic(centres), self.names, boot=200)
        self.assertGreater(out["per_round"]["c"]["auroc"], 0.9)
        self.assertGreater(out["per_round"]["c"]["ci95"][0], 0.6)
        self.assertTrue(out["pseudo_novel_control"]["contains_0_5"])
        self.assertGreater(out["breed_shift_left_out_minus_known"]["per_breed"]["c"], 0)
        self.assertEqual(out["cells"], 25)

    def test_identical_breeds_give_no_separation(self):
        out = t.run(*synthetic([[0, 0]] * 5, seed=1), self.names, boot=200)
        self.assertLess(abs(out["primary_distance_auroc"]["auroc"] - 0.5), 0.15)
        self.assertLess(abs(out["single_clips"]["auroc"]["auroc"] - 0.5), 0.15)
        self.assertNotEqual(out["verdict"], "supported within scope")

    def test_second_route_and_jackknife_agree_with_the_harness(self):
        centres = [[4, 4], [4, -4], [0, 0], [-4, 4], [-4, -4]]
        x, breed, sex = synthetic(centres, seed=2)
        out, grid = t.run(x, breed, sex, self.names, boot=50), t.cells(breed, sex)
        second = e.second_route(x, breed, grid, self.names)
        self.assertAlmostEqual(second["pooled"], out["primary_distance_auroc"]["auroc"], places=4)
        self.assertEqual(second["per_round"]["c"], out["per_round"]["c"]["auroc"])
        w = t.dog_weights(breed, 50)
        left = e.rounds_and_jackknife(x, breed, grid, self.names, w)["pooled_with_one_round_left_out"]
        self.assertEqual(len(left), 5)
        self.assertEqual(e.profile_distances(x, breed, grid[0][2], grid[0][3]).shape, (len(grid[0][3]),))

    def test_breed_kept_rival_removes_the_novelty_of_a_planted_breed(self):
        centres = [[4, 4], [4, -4], [0, 0], [-4, 4], [-4, -4]]
        x, breed, sex = synthetic(centres, seed=3)
        out = e.after_check(x, breed, t.cells(breed, sex), self.names, t.dog_weights(breed, 50))
        c = out["breed_kept_in_reference"]["per_round"]["c"]
        self.assertGreater(c["left_out_auroc"], 0.9)  # far from the four others when left out
        self.assertLess(c["breed_kept_auroc"], 0.8)   # near its own centroid when kept
        self.assertAlmostEqual(c["left_out_minus_kept"], c["left_out_auroc"] - c["breed_kept_auroc"], places=3)
        self.assertEqual(out["rounds_resampled_as_the_unit"]["draws"], 5 ** 5)

    def test_rounds_as_unit_enumerates_whole_rounds(self):
        out = e.rounds_as_unit(np.array([0.0, 10.0]), np.array([10.0, 10.0]))  # AUROC 0 and 1
        self.assertEqual(out["draws"], 4)  # pooled 0, 0.5, 0.5, 1
        self.assertEqual(out["share_at_or_above_0_6"], 0.25)

    def test_run_stops_when_rounds_differ_from_59(self):
        with self.assertRaises(SystemExit):
            t.run(*synthetic([[0, 0]] * 5), self.names, boot=10, expected=t.EXPECTED)


if __name__ == "__main__":
    unittest.main()
