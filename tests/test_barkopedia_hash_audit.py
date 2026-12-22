import unittest
from unittest import mock

from experiments import barkopedia_hash_audit as b

BIG = b.MIN_BYTES


def h(n):
    return f"{n:064x}"


class HashAuditTest(unittest.TestCase):
    sounds = {h(1): {"d1"}, h(2): {"d2"}, h(3): {"d1", "d2"}, h(4): {"d3"}}

    def test_matches_count_only_eligible_clips_and_flag_ambiguous_ones(self):
        items = [("train", "husky", h(1), BIG), ("train", "husky", h(3), BIG),
                 ("train", "husky", h(9), BIG), ("test", None, h(2), BIG - 1),
                 ("test", None, None, 0)]
        count = b.matches(items, self.sounds)
        self.assertEqual(count["train"], {"eligible": 3, "matched": 2, "uniquely_mapped": 1,
                                          "matched_share": 0.6667})
        self.assertEqual(count["test"]["eligible"], 0)
        self.assertEqual(b.matches(items, self.sounds, 45)["test"]["matched"], 1)

    def test_dog_held_out_split_gives_zero_and_random_split_does_not(self):
        held_out_by_dog = [("train", "a", {"d1"}), ("test", None, {"d2"})]
        self.assertEqual(b.leakage(held_out_by_dog)["held_out"]["shared_dogs"], 0)
        random = held_out_by_dog + [("validation", "a", {"d1"}), ("test", None, {"d1"})]
        leak = b.leakage(random)
        self.assertEqual((leak["validation"]["shared_dogs"], leak["test"]["shared_dogs"]), (1, 1))
        self.assertEqual(leak["held_out"], {"dogs": 2, "shared_dogs": 1, "mapped_clips": 3,
                                            "clips_of_shared_dogs": 2, "share": 0.6667})
        self.assertEqual(b.leakage(random, min_side=2)["held_out"]["shared_dogs"], 0)

    def test_mapped_keeps_ambiguous_clips_only_when_asked(self):
        items = [("train", "a", h(3), BIG), ("test", None, h(1), BIG)]
        self.assertEqual(len(b.mapped(items, self.sounds)), 1)
        self.assertEqual(len(b.mapped(items, self.sounds, each_dog=True)), 2)

    def test_agreement_and_purity(self):
        rows = [("train", "husky", {"d1"}), ("validation", "pitbull", {"d1"}),
                ("test", None, {"d2"})]
        self.assertEqual(b.agreement(rows, {"d1": "husky", "d2": "husky"})["share"], 0.5)
        purity = b.purity([("train", "1", {"d1"}), ("train", "1", {"d2"}),
                           ("train", "2", {"d2"})])
        self.assertEqual(purity, {"numbers_mapped": 2, "numbers_with_2_plus_dogspeak_dogs": 1,
                                  "dogspeak_dogs_mapped": 2, "dogspeak_dogs_with_2_plus_numbers": 1})

    def test_inside_counts_relabelled_and_cross_split_copies(self):
        items = [("train", "a", h(1), BIG), ("train", "b", h(1), BIG),
                 ("train", "a", h(2), BIG), ("test", None, h(2), BIG),
                 ("train", "a", h(3), BIG), ("train", "a", h(3), BIG - 1)]
        self.assertEqual(b.inside(items), {"repeated_values": 2, "clips_in_them": 4,
                                           "values_under_2_plus_labels": 1,
                                           "values_in_train_and_held_out": 1})

    def test_verdict_follows_the_frozen_rule(self):
        def count(train, held):
            row = lambda m: {"eligible": 100, "matched": m}
            return {"all": {"matched_share": (train + 2 * held) / 300}, "train": row(train),
                    "validation": row(held), "test": row(held)}
        leak = {"held_out": {"shared_dogs": 1}}
        none = {"held_out": {"shared_dogs": 0}}
        good, bad = {"share": 0.99}, {"share": 0.5}
        self.assertTrue(b.verdict(count(1, 0), leak, good).startswith("byte-distinct"))
        self.assertIn("held-out part", b.verdict(count(90, 0), leak, good))
        self.assertTrue(b.verdict(count(90, 90), leak, bad).startswith("inconclusive"))
        self.assertTrue(b.verdict(count(90, 90), leak, good).startswith("does not hold"))
        self.assertTrue(b.verdict(count(90, 90), none, None).startswith("holds dogs out"))

    def test_clips_rejects_a_label_table_that_disagrees_with_the_folders(self):
        files = [("train/husky/bark_0.wav", h(1), BIG), ("validation/pitbull/bark_x.wav", h(2), BIG),
                 ("test/bark_y.wav", "0" * 40, 0)]
        tables = {"train_labels.csv": [{"audio_id": "bark_0", "c": "husky"}],
                  "validation_labels.csv": [{"audio_id": "bark_x", "pred_dog_id": "pitbull"}]}
        with mock.patch.object(b, "listing", return_value=files), \
                mock.patch.object(b, "table", side_effect=lambda f, k, n, fl: tables[n]):
            self.assertEqual(b.clips(None, "breed")[2], ("test", None, None, 0))
            tables["train_labels.csv"][0]["c"] = "pitbull"
            with self.assertRaisesRegex(ValueError, "label folders"):
                b.clips(None, "breed")

    def test_explore_describes_the_shared_dog_and_split_numbers(self):
        sounds = {h(1): {"d1"}, h(2): {"d1"}, h(3): {"d2"}, h(4): {"d1", "d2"}}
        items = {"breed": [("train", "husky", h(1), BIG), ("test", None, h(2), BIG),
                           ("test", None, h(3), BIG), ("validation", "husky", h(4), BIG)],
                 "age": [("test", None, h(1), BIG)],
                 "individual": [("train", "1", h(1), BIG), ("train", "2", h(2), BIG)]}
        meta = [{"dog_id": "d1"}] * 3 + [{"dog_id": "d2"}]
        with mock.patch.object(b, "reference", return_value=(sounds, {"d1": "husky", "d2": "husky"})), \
                mock.patch.object(b, "clips", side_effect=lambda f, k: items[k]), \
                mock.patch.object(b.s01, "metadata", return_value=meta):
            out = b.explore(b.Path("unused"))
        self.assertEqual(out["breed_shared_dogs"], [{"breed": "husky", "dogspeak_clips": 3,
                                                     "clips_by_split": {"train": 1, "test": 1}}])
        self.assertEqual(out["breed_dogs_train_only_held_out_only_any"], [0, 1, 2, 2])
        self.assertEqual(out["breed_ambiguous_clips"]["dogs_per_clip"], [2])
        self.assertEqual(out["individual_dogspeak_dogs_on_2_plus_numbers_clips"], [[1, 1]])
        self.assertEqual(out["clips_also_in_breed_training_by_split"]["age"], {"test": 1})

    def test_blob_id_matches_git(self):
        self.assertEqual(b.blob_id(b""), "e69de29bb2d1d6434b8b29ae775ad8c2e48c5391")


if __name__ == "__main__":
    unittest.main()
