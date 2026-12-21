import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError

from experiments import dogspeak_split_audit as d


class SamplingTest(unittest.TestCase):
    def test_listing_is_pinned_even_when_the_cached_names_match(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            saved = root / "files.csv"
            saved.write_text("b,second,4\na,first,3\n")
            digest = hashlib.sha256(b"a\tfirst\t3\nb\tsecond\t4\n").hexdigest()
            with mock.patch.object(d, "LISTING_SHA256", digest):
                self.assertEqual(len(d.listing(root)), 2)
                saved.write_text("a,first,3\nb,first,4\n")
                with self.assertRaisesRegex(ValueError, "pinned release"):
                    d.listing(root)

    def test_substitution_stops_admission_before_decoding(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "clips").mkdir()
            (root / "clips" / "example").write_bytes(b"changed")
            rows = [{"dog_id": "test", "filename": "example"}]
            with mock.patch.object(d, "metadata", return_value=rows), \
                    mock.patch.object(d, "CLIPS", 1), mock.patch.object(d, "read") as decode:
                with self.assertRaisesRegex(ValueError, "pinned release"):
                    d.admit(root)
                decode.assert_not_called()

    def test_sample_is_capped_repeatable_and_skips_small_dogs(self):
        rows = [{"dog_id": f"dog_{dog}", "filename": f"{i}_husky_M_dog_{dog}.wav"}
                for dog, n in ((1, 19), (2, 20), (3, 500)) for i in range(n)]
        chosen = d.sample(rows)
        self.assertEqual({k: len(v) for k, v in chosen.items()}, {"dog_2": 20, "dog_3": 26})
        self.assertEqual(chosen, d.sample(rows[::-1]))

    def test_split_folder_falls_back_only_on_not_found(self):
        def reply(remote, target):
            tried.append(remote.split("/")[1])
            if tried[-1] in missing:
                raise HTTPError(remote, code, "", {}, None)
        for missing, code, expected, fails in (
                ((), 404, ["dog_7a"], False), (("dog_7a",), 404, ["dog_7a", "dog_7b"], False),
                (("dog_7a",), 500, ["dog_7a"], True)):
            tried = []
            with mock.patch.object(d, "download", reply):
                if fails:
                    self.assertRaises(HTTPError, d.download_clip, "9_husky_M_dog_7.wav", Path())
                else:
                    d.download_clip("9_husky_M_dog_7.wav", Path())
            self.assertEqual(tried, expected)

    def test_copies_across_dogs_are_separated_from_repeats_within_a_dog(self):
        rows = [{"filename": str(i), "dog_id": dog, "breed": breed, "sex": sex}
                for i, (dog, breed, sex) in enumerate((
                    ("a", "husky", "male"), ("a", "husky", "male"), ("b", "pitbull", "male"),
                    ("b", "pitbull", "male"), ("a", "husky", "male"), ("b", "pitbull", "male")))]
        sounds = ("x", "x", "y", "x", "short", "short")
        files = [(str(i), s, 100 if s == "short" else 20000) for i, s in enumerate(sounds)]
        found = d.copies(rows, files)
        self.assertEqual((found["copied_sounds"], found["clips_in_them"]), (1, 3))
        self.assertEqual(found["copied_sounds_across_dogs"], 1)
        self.assertEqual(found["across_dogs_with_different_breeds"], 1)
        self.assertEqual(found["across_dogs_with_different_sexes"], 0)
        with self.assertRaisesRegex(ValueError, "disagree"):
            d.copies(rows, files[1:])

    def test_verdict_needs_size_and_the_same_sign_in_every_fold_draw(self):
        self.assertEqual(d.verdict([0.02, 0.2], [0.1, 0.1]), "supported within scope")
        self.assertEqual(d.verdict([0.02, 0.2], [0.2, -0.01]), "inconclusive")
        self.assertEqual(d.verdict([0.01, 0.06], [0.04, 0.04]), "inconclusive")
        self.assertEqual(d.verdict([0.01, 0.04], [0.02, 0.02]), "contradicted")
        self.assertEqual(d.verdict([-0.02, 0.2], [0.1, 0.1]), "inconclusive")


@unittest.skipIf(d.np is None, "needs experiments/dogspeak_requirements.txt")
class SplitTest(unittest.TestCase):
    def setUp(self):
        self.label = d.np.repeat(d.np.arange(5), 6)
        self.other = d.np.tile([0, 1], 15)
        self.rng = d.np.random.default_rng(0)

    def test_folds_hold_out_whole_dogs_and_random_folds_do_not(self):
        fold = d.dog_folds(self.label * 2 + self.other, self.rng)
        self.assertEqual(set(d.np.bincount(fold)), {6})
        mixed = d.random_folds(30, self.rng).reshape(30, d.CLIPS)
        self.assertTrue(all(set(row) == set(range(d.FOLDS)) for row in mixed))

    def test_shuffle_keeps_the_other_label_balanced(self):
        fake = d.shuffled(self.label, self.other, self.rng)
        for o in (0, 1):
            self.assertEqual(sorted(fake[self.other == o]), sorted(self.label[self.other == o]))
        self.assertFalse((fake == self.label).all())

    def test_planted_identity_inflates_only_the_random_split(self):
        noise = self.rng.normal(size=(600, 40))
        identity = d.np.repeat(self.rng.normal(size=(30, 40)) * 5, d.CLIPS, 0)
        mixed, held = d.macro_f1(d.arms(identity + noise, self.label, self.other, [1])[0].sum(1))
        self.assertGreater(mixed, 0.95)
        self.assertLess(held, 0.45)
        planted = d.np.repeat(d.np.eye(5)[self.label] * 8, d.CLIPS, 0)
        held = d.arms(d.np.c_[planted, noise], self.label, self.other, [1])[0, 1]
        self.assertGreater(d.macro_f1(held.sum(0)), 0.95)


if __name__ == "__main__":
    unittest.main()
