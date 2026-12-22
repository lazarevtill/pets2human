import unittest

try:
    import numpy as np
    from experiments import dogspeak_yamnet as y
except ModuleNotFoundError:
    np = None


def node(name, *children):
    return {"id": name, "name": name, "child_ids": list(children)}


@unittest.skipIf(np is None, "needs numpy and scipy")
class YamnetLabelValidity(unittest.TestCase):
    def test_groups_follow_the_frozen_precedence(self):
        ontology = [node("Human voice", "Speech", "Shout"), node("Speech", "Conversation"), node("Conversation"),
                    node("Shout"), node("Music", "Cowbell", "Guitar"), node("Guitar"),
                    node("Animal", "Domestic animals, pets", "Cowbell", "Wild animals"),
                    node("Domestic animals, pets", "Dog", "Cat"), node("Dog", "Bark"), node("Bark"), node("Cat"),
                    node("Cowbell"), node("Wild animals", "Canidae, dogs, wolves"), node("Canidae, dogs, wolves"),
                    node("Silence"), node("Static")]
        names = ["Speech", "Conversation", "Shout", "Music", "Guitar", "Animal", "Domestic animals, pets", "Dog",
                 "Bark", "Cat", "Cowbell", "Canidae, dogs, wolves", "Silence", "Static"]
        g = y.groups(names, ontology)
        self.assertEqual(g["dog"], [7, 8])
        self.assertEqual(g["speech-like"], [0, 1])
        self.assertEqual(g["music"], [3, 4, 10])  # Cowbell has two parents; music claims it first
        self.assertEqual(g["other animals"], [9, 11])
        self.assertEqual(g["other"], [2, 13])  # generic parents and Silence are on neither side
        self.assertEqual(g["human voice"], [0, 1, 2])

    def test_frozen_spans(self):
        self.assertEqual(y.spans("1,3-5,9"), [1, 3, 4, 5, 9])
        sides = [i for k, t in y.FROZEN.items() if k != "human voice" for i in y.spans(t)]
        self.assertEqual(sorted(sides + [67, 68, 494]), list(range(521)))  # every class once

    def test_windows_cover_the_clip_and_pad_the_end(self):
        for n, expected in ((100, 1), (15600, 1), (15601, 2), (15600 + 7680, 2), (15600 + 7681, 3)):
            w = y.windows(np.arange(1, n + 1, dtype=float))
            self.assertEqual(w.shape, (expected, 15600))
            self.assertEqual(w[-1].max(), n)  # the last sample is in the last window
        w = y.windows(np.arange(1, 30001, dtype=float))
        self.assertEqual((w[1, 0], w[2, 0]), (7681, 15361))
        self.assertEqual(w[2, -1], 0)

    def test_ties_are_not_non_dog(self):
        top = {"dog": np.array([.5, .5, .2]), "a": np.array([.5, .4, .1]), "b": np.array([.1, .6, .3])}
        self.assertEqual(y.non_dog(top, "dog", ("a", "b")).tolist(), [False, True, True])

    def test_permutations_stay_within_sex(self):
        breed, sex = np.repeat(np.arange(5), 6), np.tile(["female", "male"], 15)
        moved = y.within(breed, sex, np.random.default_rng(1))
        for s in ("female", "male"):
            self.assertEqual(sorted(moved[sex == s]), sorted(breed[sex == s]))
        self.assertFalse((moved == breed).all())

    def test_resampling_stays_within_breed(self):
        breed = np.array([0, 0, 0, 1, 1, 2])
        times = y.resample(breed, np.random.default_rng(1), 50)
        self.assertEqual(times[:, :3].sum(1).tolist(), [3] * 50)
        self.assertEqual(times[:, 5].tolist(), [1] * 50)

    def test_summary_finds_a_planted_breed_difference_and_not_a_flat_one(self):
        breed, sex = np.repeat(np.arange(5), 6), np.tile(["female", "male"], 15)
        times = y.resample(breed, np.random.default_rng(0), 200)
        nulls = [y.within(breed, sex, np.random.default_rng(i)) for i in range(200)]
        names = list("abcde")
        planted = np.repeat(np.repeat([0, 2, 5, 10, 15], 6), y.CLIPS).reshape(-1, y.CLIPS) > np.arange(y.CLIPS)
        found = y.summary(planted.ravel(), breed, times, nulls, names)
        self.assertLess(found["breed_p"], 0.01)
        self.assertEqual(found["by_breed"]["e"]["share"], 0.75)
        self.assertAlmostEqual(found["share"], 32 / 100)
        flat = y.summary(np.tile(np.arange(y.CLIPS) < 3, 30), breed, times, nulls, names)
        self.assertEqual((flat["kruskal_h"], flat["breed_p"], flat["ci95"]), (0.0, 1.0, [0.15, 0.15]))

    def test_verdict_covers_every_case(self):
        self.assertIn("candidate channel confound", y.verdict(0.02, 0.04, 0.01))
        self.assertIn("contradicted", y.verdict(0.05, 0.09, 0.5))
        self.assertIn("without a breed link", y.verdict(0.10, 0.15, 0.5))
        self.assertIn("inconclusive on the amount", y.verdict(0.08, 0.12, 0.5))


if __name__ == "__main__":
    unittest.main()
