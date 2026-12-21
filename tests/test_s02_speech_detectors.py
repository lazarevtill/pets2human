import unittest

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
        self.assertEqual(len(det.explored(rows)), 4)


if __name__ == "__main__":
    unittest.main()
