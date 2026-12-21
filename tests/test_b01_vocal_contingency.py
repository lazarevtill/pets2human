import json
import random
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from experiments import b01_vocal_contingency as b01
from experiments import b01_vocal_contingency_simulation as sim

NEEDS = "needs experiments/b01_vocal_contingency_requirements.txt"


class PlanRulesTest(unittest.TestCase):
    def test_allocation_keeps_a_date_whole_and_reserves_seven_of_eleven(self):
        dates = [f"day-{i:02d}" for i in range(11)]
        parts = b01.allocate(dates + dates[::-1])
        self.assertEqual(sorted(parts), dates)
        self.assertEqual(sum(p == "reserved" for p in parts.values()), 7)

    def test_events_closer_than_the_gap_are_one_bout(self):
        self.assertEqual(b01.bouts([(3.0, 4.0), (0.0, 1.0), (1.4, 2.0), (0.2, 0.5)]),
                         [[0.0, 2.0], [3.0, 4.0]])

    def test_verdict(self):
        self.assertTrue(b01.verdict(.04, (1.1, 2)).endswith("sooner"))
        self.assertTrue(b01.verdict(.04, (.4, .9)).endswith("later"))
        self.assertTrue(b01.verdict(.04, (None, .9)).endswith("later"))
        self.assertTrue(b01.verdict(.04, (1.1, None)).endswith("sooner"))
        self.assertEqual(b01.verdict(.04, (None, None)), "inconclusive")
        self.assertEqual(b01.verdict(.06, (1.1, 2)), "inconclusive")  # lost to Holm
        self.assertTrue(b01.verdict(.9, (.9, 1.2)).startswith("contradicted"))
        self.assertEqual(b01.verdict(.9, (None, 1.2)), "inconclusive")


@unittest.skipIf(b01.np is None, NEEDS)
class EstimatorTest(unittest.TestCase):
    def look(self, human, dog, **options):
        return [round(float(v), 6) for v in b01.look(human, dog, 100, b01.np.zeros(1), **options)]

    def test_cue_count_uses_only_session_limits_and_silence_through_dead_time(self):
        human = [[1, 2]]
        self.assertEqual(b01.cue_count([], [], 4), 0)
        self.assertEqual(b01.cue_count(human, [], 4), 1)
        self.assertEqual(b01.cue_count(human, [], 3.99), 0)
        self.assertEqual(b01.cue_count([[.99, 2]], [], 4), 0)
        self.assertEqual(b01.cue_count(human, [[2.2, 3]], 4), 0)
        self.assertEqual(b01.cue_count(human, [[2.201, 3]], 4), 1)

    def test_resumed_and_running_sounds_are_not_responses(self):
        human = [[10, 11], [20, 21], [30, 31], [40, 41]]
        # a reply after 0.5 s; a bout already running at the voice; an onset inside the 0.2 s dead
        # time; a dog that stopped only 0.5 s before the voice, so a pause may just be ending
        dog = [[11.5, 12], [19.5, 22], [31.1, 31.5], [39, 39.5], [41.4, 41.6]]
        self.assertEqual(self.look(human, dog), [1, .3, 1])
        self.assertEqual(self.look(human, dog, quiet=.5), [2, .5, 2])

    def test_time_under_a_later_voice_adds_nothing(self):
        human, dog = [[10, 11], [11.8, 12.5]], [[12.6, 13]]
        self.assertEqual(self.look(human, dog), [0, .6, 1])
        self.assertEqual(self.look(human, dog, voice_free=False), [1, 1.4, 1])

    def test_sign_flips_are_exact(self):
        row = [6, 10, 60, 300, 5]  # 0.6 onsets a second at the cue, 0.2 nearby
        result = b01.flip_test(b01.np.array([row] * 6, float))
        self.assertEqual((result["ratio"], result["p"]), (3.0, round(2 / 64, 5)))
        self.assertEqual(b01.flip_test(b01.np.array([row] * 5, float))["ci95"], [None, None])

    def test_files_to_aggregate_report(self):
        rng = random.Random(1)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            meta = ["Audio_file;ID_dog;Recording_date;Total_duration-s"]
            for layer in ("FirstLayer", "SecondLayer"):
                (root / layer).mkdir()
            for i in range(11):
                meta.append(f"SECRET-{i}.wav;NAME{i};2000-01-{i + 1:02d};300")
                starts = [t + rng.random() * 3 for t in range(0, 290, 5)]
                rows = [(s, s + 1, rng.choice(["Human", "Human", "Pant", "Sneeze"])) for s in starts]
                (root / "SecondLayer" / f"SECRET-{i}.Table").write_text("tmin\ttier\ttext\ttmax\n" + "".join(
                    f"{a}\t{'noise' if x == 'Human' else 'calls'}\t{x}\t{b}\n" for a, b, x in rows))
                (root / "FirstLayer" / f"SECRET-{i}.Table.1.selections.txt").write_text(
                    "Begin Time (s)\tEnd Time (s)\tAnnotation\n" + "".join(
                        f"{a}\t{b}\t{dict(Human='L', Pant='E', Sneeze='J')[x]}\n" for a, b, x in rows))
            (root / "meta.csv").write_text("\n".join(meta))
            with self.assertRaisesRegex(ValueError, "differ from Zenodo"):
                b01.require_release(root)
            result = b01.run(root, "reserved")
            self.assertEqual((result["dogs"], result["sessions"]), (7, 7))
            self.assertEqual(result["primary"], result["secondary"]["first_layer_labels"])
            self.assertEqual(b01.run(root, "explored")["sessions"], 4)
            with patch.object(b01, "table", side_effect=AssertionError("computed outcome table")), \
                    patch.object(b01, "look", side_effect=AssertionError("looked up a response")):
                support = b01.run(root, "reserved", support=True)
            self.assertEqual(support["usable_cues"], result["primary"]["cues"])
            self.assertFalse({"primary", "secondary", "per_dog_onsets_and_expected"} & set(support))
            for secret in ("SECRET", "NAME", "2000-01"):
                self.assertNotIn(secret, json.dumps(result))


@unittest.skipIf(b01.np is None, NEEDS)
class SyntheticStudyTest(unittest.TestCase):
    """Whole synthetic studies with the reserved dogs' session lengths and label counts."""

    def result(self, name, studies):
        options = {**sim.NULLS, **sim.EFFECTS}[name]
        return sim.simulate((name, options, studies, 99))[1]["12_dogs"]

    def test_large_planted_reply_is_found(self):
        result = self.result("dog_rate_x4", 100)
        self.assertGreater(result["called_at_0.05"], 0.7)
        self.assertGreater(result["median_ratio"], 1.8)

    def test_rival_explanations_alone_are_not_called_an_effect(self):
        for rival in ("shared_excitement_20s_strong", "all_of_these"):
            self.assertLess(self.result(rival, 250)["called_at_0.05"], 0.1)


if __name__ == "__main__":
    unittest.main()
