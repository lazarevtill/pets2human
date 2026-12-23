"""Synthetic checks for the learned detector on collar and room audio. No recordings are used."""

import csv
import importlib.util
import io
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

NEEDED = ("numpy", "scipy", "sklearn", "soundfile")
MISSING = [m for m in NEEDED if importlib.util.find_spec(m) is None]

if not MISSING:
    import numpy as np
    import soundfile as sf

    from experiments import d01_collar_fresh as cf
    from experiments import d01_collar_learned as cl
    from experiments import d01_learned_frames as lf
    from experiments.d01.inputs import RATE, Session

SECOND = 1_000_000


def made_up(seed, pant_gain, voiced_gain, frames=300):
    """11 dates, 17 dogs, 30 sessions of 6 random features. Column 0 follows pants, column 1 voiced."""
    rng, sessions = np.random.default_rng(seed), []
    for i in range(30):
        dog = i % 17
        pant, voiced = np.arange(frames) // 25 % 2 == 1, np.arange(frames) // 10 % 7 == 3
        x = {}
        for m in ("room", "collar"):
            x[m] = rng.normal(size=(frames, 6))
            x[m][:, 0] += pant_gain[m] * pant
            x[m][:, 1] += voiced_gain * voiced
        edges = range(25, frames, 50)
        sessions.append(dict(
            x, dog=dog, day=f"day {dog % 11:02d}", cover=1.0, voiced=voiced, voiced_events=9, first=pant.copy(),
            pant=pant, pants=[None] * len(edges), pant_or_quiet=np.arange(frames) < 200,
            annotated=np.arange(frames) < 250, clipped=[(a * 20_000, (a + 25) * 20_000) for a in edges]))
    wrong = [dict(session=i, day=f"day {(s['dog'] + 1) % 11:02d}", pant=s["pant"], collar=rng.normal(size=(frames, 6)))
             for i, s in enumerate(sessions)]
    return sessions, wrong


@unittest.skipIf(MISSING, f"missing {MISSING}")
class CollarLearnedTest(unittest.TestCase):
    def run_made_up(self, *args):
        sessions, wrong = made_up(*args)
        with mock.patch.object(cl, "ROUNDS", 5):
            p, logs = cl.probabilities(sessions, wrong)
        self.assertEqual(set(logs), set(cl.ARMS))
        out = cl.summarize(sessions, wrong, dict(reserved=set(range(12)), fresh=set(range(3, 17))), p)
        lf.json.dumps(lf.rounded(out), allow_nan=False)
        return out

    def test_auc_counts_ties_as_half_and_needs_both_kinds(self):
        y = np.array([True, True, False, False])
        self.assertEqual(cl.auc(y, np.array([3.0, 2, 2, 1])), 0.875)
        self.assertEqual(cl.auc(y, np.zeros(4)), 0.5)
        self.assertEqual(cl.auc(y, np.array([1.0, 0, 0, 0])), 0.75)
        self.assertTrue(np.isnan(cl.auc(y, np.zeros(4), np.array([True, True, False, False]))))

    def test_a_dog_without_a_defined_session_is_left_out(self):
        sessions = [dict(dog=d) for d in (5, 5, 2, 9)]
        values = cl.by_dog(sessions, [0.6, np.nan, np.nan, 0.8])
        np.testing.assert_array_equal(values, [0.6, np.nan, 0.8])
        out = cl.contrast(values, np.array([0.5, 0.5, 0.5]), np.array(["a", "b", "c"]))
        self.assertEqual((out["dogs"], out["dates"]), (2, 2))
        self.assertAlmostEqual(out["difference"]["mean"], 0.2)

    def test_a_constant_session_offset_leaves_the_linear_auc_alone(self):
        sessions, _ = made_up(1, dict(room=1, collar=1), 0)
        predict, _ = lf.fit([dict(x=s["room"], y=s["pant"]) for s in sessions[:20]])
        for s in sessions[20:]:
            moved = s["room"] + np.array([0.7, -0.4, 0.2, 0.1, -0.9, 0.3])
            self.assertAlmostEqual(cl.auc(s["pant"], predict(s["room"])), cl.auc(s["pant"], predict(moved)), 12)
            self.assertAlmostEqual(cl.auc(s["pant"], predict(cl.centred(s["room"]))),
                                   cl.auc(s["pant"], predict(cl.centred(moved))), 12)

    def test_no_training_row_comes_from_the_held_out_date_or_the_wrong_dog(self):
        days = ["a", "b", "b", "c", "c"]
        rows = [dict(day=d, x=np.full((4, 1), i), y=np.zeros(4)) for i, d in enumerate(days)]
        rows[4]["y"] = None
        trained = []

        def spy(train):
            trained.append({int(t["x"][0, 0]) for t in train})
            return lambda x: x[:, 0] + 100 * len(trained), dict(n=len(train))

        out, log = cl.held_out(rows, spy)
        self.assertEqual(trained, [{1, 2, 3}, {0, 3}, {0, 1, 2}])
        self.assertEqual([p[0] for p in out], [100, 201, 202, 303, 304])
        self.assertEqual(log, dict(n=[2, 3]))

    def test_every_branch_of_the_verdict_table(self):
        def rule(mean, lo, hi, centred_hi=0.0, passed=True):
            return cl.verdict(dict(mean=mean, ci95=[lo, hi]), dict(ci95=[-1, centred_hi]), passed)
        self.assertEqual(rule(0.05, 0.01, 0.09), "supported")
        self.assertEqual(rule(0.05, 0.01, 0.09, passed=False), "inconclusive")
        self.assertEqual(rule(0.049, 0.01, 0.09), "inconclusive")
        self.assertEqual(rule(0.06, 0.0, 0.12), "inconclusive")
        self.assertEqual(rule(0.02, 0.01, 0.049), "contradicted")
        self.assertEqual(rule(-0.1, -0.2, -0.05), "contradicted")
        self.assertEqual(rule(0.02, 0.01, 0.049, centred_hi=0.05), "inconclusive")
        self.assertEqual(rule(0.02, 0.01, 0.05), "inconclusive")
        self.assertEqual(rule(0.02, 0.01, 0.049, passed=False), "inconclusive")

    def test_a_sound_only_the_collar_hears_is_supported(self):
        out = self.run_made_up(2, dict(room=0, collar=1.5), 2)
        self.assertEqual(out["verdict"], "supported")
        self.assertGreater(out["primary"]["difference"]["mean"], 0.25)
        self.assertGreater(out["centred"]["difference"]["mean"], 0.25)
        self.assertGreater(out["secondary"]["both_minus_room"]["difference"]["mean"], 0.25)
        self.assertGreater(out["secondary"]["boosted"]["difference"]["mean"], 0.2)
        self.assertGreater(out["secondary"]["top_fifth_pant_time"]["difference"]["mean"], 0.1)
        self.assertEqual(out["secondary"]["first_annotation_pass"]["mean"], 1.0)
        self.assertEqual(out["voiced_control"]["dogs"], 13)  # four dogs have one session of nine events
        self.assertAlmostEqual(out["controls"]["wrong_dog_collar"]["mean"], 0.5, delta=0.05)
        cohorts = out["secondary"]["cohorts"]
        self.assertEqual((cohorts["reserved"]["dogs"], cohorts["fresh"]["dogs"]), (12, 14))
        self.assertEqual(cohorts["one_date_out"]["table_would_say"], {"supported": 11})

    def test_no_collar_gain_is_contradicted_only_if_voiced_sounds_are_found(self):
        same = dict(room=1.5, collar=1.5)
        self.assertEqual(self.run_made_up(3, same, 2)["verdict"], "contradicted")
        out = self.run_made_up(3, same, 0)
        self.assertFalse(out["voiced_control"]["passed"])
        self.assertEqual(out["verdict"], "inconclusive")

    def test_noise_scores_half_and_is_inconclusive(self):
        out = self.run_made_up(4, dict(room=0, collar=0), 0)
        for m in ("room", "collar"):
            self.assertAlmostEqual(out["primary"][m]["mean"], 0.5, delta=0.03)
            self.assertAlmostEqual(out["controls"]["shifted_labels"][m]["mean"], 0.5, delta=0.03)
        self.assertEqual(out["verdict"], "inconclusive")

    def test_shifted_labels_roll_by_half_a_session(self):
        sessions, wrong = made_up(5, dict(room=0, collar=0), 0)
        for s in sessions:  # 300 frames, pants only in the first half
            s["pant"] = np.arange(300) < 150
        p = {arm: [s["pant"].astype(float) for s in sessions] for arm in cl.ARMS}
        p["pant_collar"] += [w["pant"].astype(float) for w in wrong]
        out = cl.summarize(sessions, wrong, dict(reserved={0, 1, 2}), p)
        self.assertEqual(out["primary"]["room"]["mean"], 1.0)
        self.assertEqual(out["controls"]["shifted_labels"]["room"]["mean"], 0.0)

    def test_first_pass_keeps_pants_only(self):
        table = "Begin Time (s)\tEnd Time (s)\tAnnotation\n1\t2.5\tE\n3\t4\tA\n5\t5.25\tE \n"
        self.assertEqual(cl.first_pants(table.encode()), [(SECOND, 2_500_000), (5 * SECOND, 5_250_000)])

    def test_placement_reports_the_common_stretch(self):
        env = np.random.default_rng(0).exponential(size=2000) ** 2
        self.assertEqual(cl.place(env, env[300:900]), (300, 0, 600, 1.0, True))
        lag, lo, hi, cover, ok = cl.place(env[330:], env[300:900])
        self.assertEqual((lag, lo, hi, cover, bool(ok)), (-30, 30, 600, 0.95, True))
        self.assertFalse(cl.place(env[400:], env[300:900])[4])  # aligned, but under 90% covered

    def test_saved_folds_are_reused_only_for_the_same_data(self):
        sessions, wrong = made_up(6, dict(room=1, collar=1), 1)
        arms = {k: cl.ARMS[k] for k in ("pant_room", "pant_collar")}
        with tempfile.TemporaryDirectory() as folder, mock.patch.object(cl, "ARMS", arms):
            first, logs = cl.probabilities(sessions, wrong, Path(folder))
            self.assertEqual(len(list(Path(folder).iterdir())), 22)
            with mock.patch.object(lf.LogisticRegression, "fit", side_effect=AssertionError):
                again, same = cl.probabilities(sessions, wrong, Path(folder))
            self.assertEqual(logs, same)
            self.assertEqual(len(again["pant_collar"]), 60)
            for arm in arms:
                for a, b in zip(first[arm], again[arm]):
                    np.testing.assert_array_equal(a, b)
            sessions[0]["room"][0, 0] += 1
            with self.assertRaises(ValueError):
                cl.probabilities(sessions, wrong, Path(folder))

    def test_end_to_end_on_made_up_audio(self):
        """Files in the release layout; the pant tone exists on the collar only, the bark on both."""
        rng = np.random.default_rng(7)
        order = list(range(1, 18))
        day_of = {d: f"2026-01-{(d - 1) % 11 + 1:02d}" for d in order}
        by_dog = {d: [n for n in range(30) if n % 17 + 1 == d] for d in order}
        groups, seconds = [], 8
        t = np.arange(seconds * RATE) / RATE
        with tempfile.TemporaryDirectory() as folder:
            inputs, m1dir = Path(folder) / "in", Path(folder) / "m1"
            inputs.mkdir()
            m1dir.mkdir()
            with zipfile.ZipFile(inputs / "03", "w") as audio, zipfile.ZipFile(inputs / "04", "w") as tables:
                for dog in order:
                    parts = [0.001 * rng.normal(size=RATE)]
                    for number in by_dog[dog]:
                        stem = f"P-{dog:02d}-S-P_{number}"
                        pants = [(float(a), a + 0.9) for a in rng.choice(8, 3, replace=False)]
                        barks = [(a, a + 0.1) for a in np.sort(rng.uniform(0, 7.8, 8)).round(3)]
                        clicks = np.repeat(rng.random(seconds * 50) < 0.1, RATE // 50)  # what the alignment uses
                        shared = 0.003 * (1 + 30 * clicks) * rng.normal(size=len(t))
                        for a, b in barks:
                            shared += ((t >= a) & (t < b)) * 0.5 * np.sin(2 * np.pi * 500 * t)
                        breath = sum(((t >= a) & (t < b)) for a, b in pants) * 0.02 * np.sin(2 * np.pi * 4000 * t)
                        parts += [shared + breath, 0.001 * rng.normal(size=RATE)]
                        for archive, name, head, rows in (
                                (tables, f"SecondLayer/{stem}.Table", ("tier", "tmin", "text", "tmax"),
                                 [("calls", a, "Pant", b) for a, b in pants]
                                 + [("calls", a, "Bark/yelp", b) for a, b in barks]),
                                (tables, f"FirstLayer/{stem}.Table.1.selections.txt",
                                 ("Begin Time (s)", "End Time (s)", "Annotation"),
                                 [(a, b, "E") for a, b in pants])):
                            text = io.StringIO()
                            csv.writer(text, delimiter="\t").writerows([head, *rows])
                            archive.writestr(name, text.getvalue())
                        sound = io.BytesIO()
                        sf.write(sound, shared, RATE, format="WAV", subtype="FLOAT")
                        audio.writestr(f"{stem}.wav", sound.getvalue())
                        groups.append(Session(day_of[dog], dog, f"{stem}.wav", sorted(
                            (round(a * SECOND), round(b * SECOND)) for a, b in pants), []))
                    sf.write(m1dir / f"P-{dog:02d}-M1.wav", np.concatenate(parts), RATE, subtype="FLOAT")
            with mock.patch.object(cl, "audit", return_value=(dict(test=groups), {})), \
                    mock.patch.object(cl.cm, "read_rows"), \
                    mock.patch.object(cl.cf, "ordered_dogs", return_value=order), \
                    mock.patch.object(cl.cf, "placed_linear", side_effect=lambda c, r: False), \
                    mock.patch.object(cl.cf, "SEEN", dict(dogs=0, sessions=0, pants=0)), \
                    mock.patch.object(cl, "ROUNDS", 5):
                out = cl.score(inputs, m1dir)
        self.assertEqual({k: out["data"][k] for k in cl.EXPECTED}, cl.EXPECTED)
        self.assertEqual(out["data"]["features_per_microphone"], 80)
        self.assertEqual(out["data"]["non_finite_features"], 0)
        self.assertEqual(out["data"]["frames"], 30 * seconds * 50)
        self.assertEqual(out["verdict"], "supported")
        self.assertLess(out["primary"]["room"]["mean"], 0.65)
        self.assertGreater(out["primary"]["collar"]["mean"], 0.9)
        self.assertTrue(out["voiced_control"]["passed"])

    def test_the_wrong_dog_is_never_from_the_same_date(self):
        order = list(range(17))
        day_of = {d: d // 2 for d in order}
        self.assertTrue(all(day_of[a] != day_of[b] for a, b in cf.wrong_dog(order, day_of).items()))


if __name__ == "__main__":
    unittest.main()
