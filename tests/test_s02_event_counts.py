import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from experiments import s02_event_counts as c

META = ("Audio_file;ID_dog;Recording_date;Microphone;Total_duration-s\n"
        "synthetic-a.wav;1;d1;shotgun;10\n"
        "synthetic-b.wav;2;d2;ME64 cardioid microphone;10\n")
TABLES = {
    "synthetic-a": "tmin\ttier\ttext\ttmax\n1.0\tcalls\tPant\t1.5\n2.0\tcalls\tGrowl\t2.1\n"
                  "3.0\tnoise\tHuman\t4.0\n5.0\tcalls\tCough/woof\u00a0\t5.2\n",
    "synthetic-b": "tmin\ttier\ttext\ttmax\n9.8\tcalls\tPant\t9.95\n1.0\tcalls\tCough/woof\t1.1\n",
}


def fixture(root, tables=TABLES):
    (root / "05").write_text(META, encoding="utf-8")
    with ZipFile(root / "03", "w") as audio:
        for stem in TABLES:
            audio.writestr(f"03 Play session recordings/{stem}.wav", b"")
        audio.writestr("__MACOSX/03 Play session recordings/._synthetic-a.wav", b"")
    with ZipFile(root / "04", "w") as archive:
        for stem, text in tables.items():
            archive.writestr(f"04 Annotations/SecondLayer/{stem}.Table", text)
            archive.writestr(f"04 Annotations/FirstLayer/{stem}.Table.1.selections.txt", "ignored")


class EventCountsTest(unittest.TestCase):
    def test_counts_reviewed_calls_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture(Path(tmp))
            out = c.count(Path(tmp))
        self.assertEqual(out["inputs"], {"wavs": 2, "metadata_rows": 2, "reviewed_tables": 2})
        self.assertEqual((out["sessions"], out["dogs"], out["dates"], out["cardioid_sessions"]), (2, 2, 2, 1))
        self.assertEqual(out["calls_labels"], {"Pant": 2, "Cough/woof": 2, "Growl": 1})
        self.assertEqual(out["classes"]["Pant"], {"events": 2, "sessions": 2, "dogs": 2, "dates": 2,
                                                  "shorter_than_window": 1})
        self.assertEqual(out["eligible"]["events"], 3)
        self.assertEqual(out["windows_past_end"], 1)

    def test_mismatched_tables_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            fixture(Path(tmp), {"synthetic-a": TABLES["synthetic-a"]})
            with self.assertRaises(ValueError):
                c.count(Path(tmp))


if __name__ == "__main__":
    unittest.main()
