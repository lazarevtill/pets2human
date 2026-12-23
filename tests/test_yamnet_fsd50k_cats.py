import io
import json
import tempfile
from pathlib import Path
from unittest import mock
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
    def test_reject_unapproved_or_changed_draw_before_use(self):
        self.assertTrue(all(terms == f.PRIMARY for _, terms in f.ARMS.values()))
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(f, "tail") as tail, \
                mock.patch.object(f.t76, "Yamnet") as net:
            p = Path(tmp)
            for licence in (f.NC, f.SAMPLING, None, f.BY):
                draw = {"clips": {"1": {"licence": licence}}, "arms": {"primary": ["1"]}}
                (p / "manifest.json").write_text(json.dumps(draw))
                for call in (lambda: f.fetch(p, p / "out"), lambda: f.listen("model", p)):
                    with self.assertRaisesRegex(ValueError, "CC0|pinned selection"):
                        call()
            tail.assert_not_called()
            net.assert_not_called()

    def test_listen_rejects_stale_selection_and_changed_bytes(self):
        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(f.t76, "Yamnet"), \
                mock.patch.object(f.t76, "decode") as decode:
            p = Path(tmp)
            (p / "clips").mkdir()
            draw = {"clips": {"1": {"licence": f.CC0}}, "arms": {"primary": ["1"]}}
            (p / "manifest.json").write_text(json.dumps(draw))
            digest = f.sha256(json.dumps(draw, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
            with mock.patch.object(f, "DRAW_SHA256", digest):
                (p / "verified.json").write_text(json.dumps({"1": f.sha256(b"before").hexdigest()}))
                (p / "fetched.json").write_text(json.dumps({"2": 1.0}))
                with self.assertRaisesRegex(ValueError, "verified draw"):
                    f.listen("model", p)
                (p / "fetched.json").write_text(json.dumps({"1": 1.0}))
                (p / "clips/1.wav").write_bytes(b"after")
                with self.assertRaisesRegex(ValueError, "changed"):
                    f.listen("model", p)
            decode.assert_not_called()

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

    def test_central_directory_reads_no_file_data(self):
        for limit in (zipfile.ZIP_FILECOUNT_LIMIT, 1):  # 1 forces ZIP64 end records, as in the FSD50K archives
            buf = io.BytesIO()
            with mock.patch.object(zipfile, "ZIP_FILECOUNT_LIMIT", limit), zipfile.ZipFile(buf, "w") as z:
                z.writestr("FSD50K.dev_audio/12.wav", b"a" * 5000)
                z.writestr("FSD50K.dev_audio/34.wav", b"b" * 7)
            data, asked = buf.getvalue(), []
            with mock.patch.object(f, "tail", lambda url, n: asked.append(n) or data[-n:]):
                cd = f.central_directory("url")
            self.assertTrue(cd.startswith(b"PK\1\2"))
            self.assertLess(asked[-1], 300)
            self.assertEqual(f.listed_crcs(cd, 24), {"12": 5000, "34": 7})


if __name__ == "__main__":
    unittest.main()
