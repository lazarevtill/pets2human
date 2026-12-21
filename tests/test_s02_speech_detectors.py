import contextlib
import io
import json
import random
import tempfile
import unittest
from pathlib import Path
from unittest import mock

try:
    import numpy as np
    from experiments import s02_speech_detectors as det
except ModuleNotFoundError:
    np = None


@unittest.skipIf(np is None, "needs experiments/s02_speech_detectors_requirements.txt")
class SpeechDetectors(unittest.TestCase):
    def test_strata_keep_the_two_labels_apart(self):
        reviewed = [(1.0, 2.0, "Human"), (1.5, 3.0, "Pant"), (6.0, 7.0, "Human")]
        s = det.strata(reviewed, [(9.0, 9.5, "Dog")], 1000)
        at = {place: np.flatnonzero(grid) / det.GRID for place, grid in s.items()}
        self.assertEqual((at["human during a dog sound"].min(), at["human during a dog sound"].max()), (1.5, 1.99))
        self.assertEqual((at["human, no dog sound"].min(), at["human, no dog sound"].max()), (1.0, 6.99))
        self.assertEqual(at["dog sound, no human"].min(), 2.5)  # half a second after the voice
        self.assertFalse(s["silence"][850:1000].any())  # the first pass marked a sound there
        self.assertFalse((s["silence"] & (s["human, no dog sound"] | s["dog sound, no human"])).any())

    def test_threshold_lets_through_at_most_the_stated_share(self):
        other = np.arange(1000) / 1000
        self.assertAlmostEqual(det.found_at(other, other, .05), .049)
        self.assertEqual(det.found_at(np.zeros(5), np.zeros(100), .05), 0)  # ties never count as found

    def test_only_four_dates_are_explored(self):
        rows = [{"Recording_date": f"d{i:02}", "Audio_file": f"s{i}.wav", "ID_dog": str(i)} for i in range(17)]
        days = [r["Recording_date"] for r in rows]
        random.Random(20261221).shuffle(days)
        self.assertEqual({dog for _, dog in det.explored(rows)}, {str(int(day[1:])) for day in days[:4]})

    def test_shares_count_moments_over_half(self):
        scores = {(place, d): np.array([.4, .4, .6, .9]) for d in ("Silero", "YAMNet") for place in
                  ("human, no dog sound", "human during a dog sound", "dog sound, no human", "silence")}
        before, after = np.array([True, False, False, False]), np.array([False, True, True, False])
        done = "dog", scores, {"dog sound, no human": [det.changes(before, after)], "silence": []}
        pool = mock.MagicMock()
        pool.return_value.__enter__.return_value.map.return_value = [done]
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as out, \
                mock.patch.multiple(det, PINS={}, explored=lambda rows: [], Pool=pool):
            Path(folder, "05").write_text("")
            det.main(Path(folder))
        result = json.loads(out.getvalue())
        self.assertEqual(result["share_flagged"]["Silero: silence"]["pooled"], .5)  # the mean score is .575
        planted = result["planted_silero"]["dog sound, no human"]  # one loss must not hide one of the two gains
        self.assertEqual((planted["newly_flagged"]["pooled"], planted["no_longer_flagged"]["pooled"]), (.5, .25))


if __name__ == "__main__":
    unittest.main()
