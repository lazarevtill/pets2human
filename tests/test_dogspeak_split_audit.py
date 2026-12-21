import unittest
from pathlib import Path
from unittest import mock
from urllib.error import HTTPError

from experiments import dogspeak_split_audit as d


class SamplingTest(unittest.TestCase):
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


if __name__ == "__main__":
    unittest.main()
