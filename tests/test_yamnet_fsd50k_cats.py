import io
import unittest
import zipfile
import zlib

try:
    import numpy as np
    from experiments import yamnet_fsd50k_cats as f
except ModuleNotFoundError:
    np = None


@unittest.skipIf(np is None, "needs numpy")
class YamnetFsd50kCats(unittest.TestCase):
    def test_kind_keeps_cat_clips_without_dog_or_bark(self):
        self.assertEqual(f.kind({"Cat", "Meow", "Animal"}), "Meow")
        self.assertEqual(f.kind({"Cat", "Purr", "Meow"}), "Meow+Purr")
        self.assertEqual(f.kind({"Cat", "Animal"}), "none")
        self.assertIsNone(f.kind({"Cat", "Meow", "Dog"}))
        self.assertIsNone(f.kind({"Cat", "Meow", "Bark"}))
        self.assertIsNone(f.kind({"Meow"}))

    def test_rip_regex_matches_whole_words_only(self):
        for text in ("cat from a TV show", "youtube rip", "Movie scene", "recorded from the radio"):
            self.assertTrue(f.RIP.search(text), text)
        for text in ("my cat on a trip", "dripping tap", "I filmed my cat", "description"):
            self.assertFalse(f.RIP.search(text), text)

    def test_draw_caps_each_uploader_and_repeats(self):
        who = {str(i): "a" if i < 8 else "b" for i in range(10)}
        d = f.draw(list(who), who)
        self.assertEqual(d, f.draw(list(who)[::-1], who))
        self.assertEqual(sum(who[i] == "a" for i in d), 5)
        self.assertEqual(sum(who[i] == "b" for i in d), 2)
        self.assertEqual(d, sorted(d, key=int))

    def test_summary_kappa_and_majority_baseline(self):
        human = ["Meow"] * 6 + ["Purr"] * 4
        groups = [str(i) for i in range(10)]
        s = f.summary(human, human, groups)
        self.assertEqual((s["kappa"], s["accuracy"], s["macro_recall"]), (1.0, 1.0, 1.0))
        self.assertEqual(s["majority_baseline"], {"class": "Meow", "accuracy": .6, "macro_recall": .5, "kappa": 0.0})
        s = f.summary(human, ["Meow"] * 10, groups)
        self.assertEqual(s["kappa"], 0.0)
        s = f.summary(human, ["none"] * 6 + ["Purr"] * 4, groups)  # none counts as disagreement
        self.assertEqual((s["accuracy"], s["coverage"], s["recall"]["Meow"]), (.4, .4, 0.0))
        self.assertEqual(f.verdict(f.summary(human * 3, human * 3, groups * 3)), "supported within scope")

    def test_listed_crcs_reads_a_zip_tail(self):
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("FSD50K.dev_audio/12.wav", b"abc")
            z.writestr("FSD50K.dev_audio/notes.txt", b"x")
        self.assertEqual(f.listed_crcs(buf.getvalue()[-200:]), {"12": zlib.crc32(b"abc")})


if __name__ == "__main__":
    unittest.main()
