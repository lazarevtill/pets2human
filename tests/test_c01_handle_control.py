import tempfile
import unittest
import wave
from pathlib import Path

from experiments import c01_handle_control as c01


class NamingAndVerdictTest(unittest.TestCase):
    def test_miscoded_owner_does_not_become_a_new_household(self):
        names = ["B_AAA01_MC_FN_OWN01_101.wav", "F_AAA01_MC_FN_OWN01_201.wav",
                 "F_AAA01_MC_FN_OWN10_201.wav", "I_BBB01_EU_FN_OWN02_401.wav"]
        rows, dropped = c01._parse(names)
        self.assertEqual((len(rows), dropped), (3, 1))
        self.assertEqual({r[2] for r in rows}, {"OWN01", "OWN02"})

    def test_unknown_name_is_refused(self):
        with self.assertRaisesRegex(ValueError, "unexpected clip name"):
            c01._parse(["X_AAA01_MC_FN_OWN01_101.wav"])

    def test_incomplete_changed_or_extra_mismatch_refused_before_scoring(self):
        with tempfile.TemporaryDirectory() as folder:
            paths = [Path(folder) / f"B_CAT{i % 21:02d}_MC_FN_OWN{i % 21 % 11:02d}_{i:03d}.wav"
                     for i in range(440)]
            for path in paths[:-1]:
                path.touch()
            with self.assertRaisesRegex(ValueError, "440"):
                c01.run(folder)
            paths[-1].touch()
            paths[0].rename(Path(folder) / "B_CAT00_MC_FN_OTHER_000.wav")
            with self.assertRaisesRegex(ValueError, "names or contents"):
                c01.run(folder)
            paths[1].rename(Path(folder) / "B_CAT01_MC_FN_OTHER_001.wav")
            with self.assertRaisesRegex(ValueError, "one owner mismatch"):
                c01.run(folder)

    def test_verdict_needs_both_comparisons(self):
        self.assertEqual(c01.verdict((.4, .6), (.05, .2), .33), "supported within scope")
        self.assertEqual(c01.verdict((.4, .6), (-.05, .2), .33), "inconclusive")
        self.assertEqual(c01.verdict((.3, .6), (.05, .2), .33), "inconclusive")
        self.assertEqual(c01.verdict((.4, .6), (-.2, -.05), .33), "contradicted")


@unittest.skipIf(c01.np is None, "needs experiments/c01_requirements.txt")
class PlantedSignalTest(unittest.TestCase):
    """Synthetic noise and tones: only the arm that carries the label may recover it."""

    def planted(self, where):
        np, rng = c01.np, c01.np.random.default_rng(1)
        with tempfile.TemporaryDirectory() as folder:
            for h in range(6):
                for i, label in enumerate("BFI"):
                    for clip in range(4):
                        x = rng.normal(0, 20, 14000)
                        tone = 400 * np.sin(2 * np.pi * (500 + 900 * i) * np.arange(14000) / 8000)
                        core = np.zeros(14000, bool)
                        core[4000:-4000] = True
                        x += tone * (core if where == "vocal" else ~core)
                        name = f"{label}_CAT{h:02d}_EU_FN_OWN{h:02d}_1{clip:02d}.wav"
                        with wave.open(str(Path(folder) / name), "wb") as audio:
                            audio.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
                            audio.writeframes(x.astype("<i2").tobytes())
            rows, dropped = c01._parse(p.name for p in Path(folder).glob("*.wav"))
            return c01._evaluate(folder, rows, dropped, permutations=19)

    def test_signal_in_one_arm_only(self):
        for where, other in (("vocal", "handles"), ("handles", "vocal")):
            result = self.planted(where)
            self.assertEqual(result["primary"][f"{where}_macro_f1"], 1.0)
            self.assertLess(result["primary"][f"{other}_macro_f1"], 0.6)
            self.assertEqual(result["verdict"],
                             "supported within scope" if where == "vocal" else "contradicted")
            self.assertNotIn("OWN", str(result))


if __name__ == "__main__":
    unittest.main()
