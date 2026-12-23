import csv
import shutil
import tempfile
import unittest
import wave
from pathlib import Path
from unittest import mock

try:
    import numpy as np

    from experiments import c01_frozen_model as c
except ImportError:
    c = None

TONE = {"B": 500, "F": 1000, "I": 2000}


def clip(path, label, rng):
    """1.5 s at 8 kHz: a tone for the situation in the core, noise only in the 0.5 s handles."""
    x = rng.normal(0, 300, 12000)
    x[4000:8000] += 6000 * np.sin(2 * np.pi * TONE[label] * np.arange(4000) / 8000)
    with wave.open(str(path), "wb") as out:
        out.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
        out.writeframes(x.astype("<i2").tobytes())


def write_manifest(path, rows, columns=c.COLUMNS if c else None):
    with open(path, "w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(columns)
        writer.writerows(rows)


@unittest.skipIf(c is None, "needs experiments/c01_requirements.txt")
class FrozenModelTest(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)

    def test_manifest_rules(self):
        rows = [(f"{h}-{i}.wav", f"home{h}", f"cat{h}", "BFI"[i % 3]) for h in range(17) for i in range(10)]
        write_manifest(self.dir / "m.csv", rows + [("small.wav", "tiny", "cat", "B")])
        kept, dropped = c.manifest(self.dir / "m.csv")
        self.assertEqual((len(kept), dropped), (170, 1))
        write_manifest(self.dir / "few.csv", rows[:150])
        with self.assertRaisesRegex(ValueError, "15 homes"):
            c.manifest(self.dir / "few.csv")
        write_manifest(self.dir / "label.csv", rows + [("x.wav", "home0", "cat0", "play")])
        with self.assertRaisesRegex(ValueError, "situation"):
            c.manifest(self.dir / "label.csv")
        write_manifest(self.dir / "cols.csv", rows, ["clip", "home", "situation", "cat"])
        with self.assertRaisesRegex(ValueError, "columns"):
            c.manifest(self.dir / "cols.csv")

    def test_ineligible_rows_cannot_create_a_sixteenth_home(self):
        rows = [(f"{h}-{i}.wav", f"home{h}", f"cat{h}", "BFI"[i % 3]) for h in range(16) for i in range(10)]
        path = self.dir / "m.csv"
        for last, reason in [(rows[-2], "duplicate clip"), (("./15-8.wav", "home15", "cat15", "I"), "duplicate clip"),
                             (("a.wav", "home15", "cat0", "B"), "one home"),
                             (("a.wav", " ", "cat15", "B"), "complete fields"),
                             (("a.wav", "home15", "", "B"), "complete fields"),
                             (("", "home15", "cat15", "B"), "complete fields"),
                             (("a.wav", "home15", "cat15"), "complete fields"),
                             (("../a.wav", "home15", "cat15", "B"), "relative path")]:
            write_manifest(path, rows[:-1] + [last])
            with self.subTest(last=last), self.assertRaisesRegex(ValueError, reason):
                c.manifest(path)

    def test_tied_home_order_is_stable(self):
        rows = [{"home": h, "situation": "F"} for h in ("h2", "h1", "h3", "h3")]
        for order in (rows, rows[::-1]):
            self.assertEqual(c.home_order(order), ["h3", "h1", "h2"])

    def test_copies_and_outside_files_stop_before_fitting(self):
        train, new = self.dir / "train", self.dir / "new"
        train.mkdir()
        new.mkdir()
        rng = np.random.default_rng(3)
        clip(train / "a.wav", "I", rng)
        clip(new / "b.wav", "B", rng)
        shutil.copyfile(train / "a.wav", new / "copy.wav")
        shutil.copyfile(new / "b.wav", new / "repeat.wav")
        (new / "outside.wav").symlink_to(train / "a.wav")
        for name, reason in [("copy.wav", "overlap"), ("repeat.wav", "repeated"), ("outside.wav", "inside")]:
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, reason):
                c.check_recordings(train, new, [{"clip": "b.wav"}, {"clip": name}])

    def test_verdict_follows_the_per_home_interval(self):
        rng = np.random.default_rng(1)
        y, home = np.tile([0, 1, 2], 160), np.repeat(np.arange(16), 30)
        noise = rng.integers(0, 3, len(y))
        self.assertEqual(c.evaluate(y, noise, y, home)["verdict"], "supported within scope")
        self.assertEqual(c.evaluate(noise, y, y, home)["verdict"], "contradicted")
        found = c.evaluate(noise, rng.integers(0, 3, len(y)), y, home)
        self.assertEqual(sum(h["vocal_correct"] for h in found["households"]), int((noise == y).sum()))
        self.assertLess(found["mean_advantage_ci95"][0], found["mean_advantage"])

    def test_end_to_end_on_synthetic_clips(self):
        rng = np.random.default_rng(2)
        (self.dir / "train").mkdir(), (self.dir / "new").mkdir()
        train = []
        for k in range(36):
            label, name = "BFI"[k % 3], f"t{k}.wav"
            clip(self.dir / "train" / name, label, rng)
            train.append((name, label, f"owner{k % 4}", (f"cat{k % 4}", label, "1")))
        rows = []
        for h in range(17):
            for i in range(10 if h < 16 else 4):
                label, name = "BFI"[i % 3], f"n{h}-{i}.wav"
                clip(self.dir / "new" / name, label, rng)
                rows.append((name, f"home{h}", f"cat{h}", label))
        write_manifest(self.dir / "m.csv", rows)
        with mock.patch.object(c, "admit", return_value=(train, 0)):
            out = c.run(self.dir / "train", self.dir / "new", self.dir / "m.csv")
        self.assertEqual((out["homes"], out["clips"], out["homes_dropped_under_10_clips"]), (16, 160, 1))
        for version in ("frozen_pipeline", "each_cats_mean_removed"):
            self.assertEqual(out[version]["verdict"], "supported within scope")
            self.assertGreater(out[version]["pooled_macro_f1"]["vocal"]["value"], 0.95)


if __name__ == "__main__":
    unittest.main()
