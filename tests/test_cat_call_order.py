"""Checks for experiments/cat_call_order.py on synthetic calls only.

    python -B -m tests.test_cat_call_order simulate   # the power table of the run record
"""

import json
import sys
import tempfile
import unittest
import wave
from multiprocessing import Pool
from pathlib import Path

from experiments import cat_call_order as order

np = order.np
# Household, then one item per eligible session: situation, number of calls and, after each
# slash, which calls an uncut recording covers (start+length). Counts only; no identities.
LAYOUT = [
    (1, "B5/0+5 B10/3+3/6+3 B11/8+3 I7/2+4 I12/0+8 I7/0+5"), (2, "F3 I10/4+6 I19/0+13/13+4 I11/1+3/4+6 I5/2+3"),
    (0, "B3 F4 I16/0+3/10+5 I16/0+16"), (0, "B4/0+2 B4 B4 F3/0+2 F6 I16/8+5"), (4, "B3 B5 F6 F3 F5"),
    (5, "B3 F4/0+4 F3 I5/0+3 I5/0+4 I5"), (3, "B7 F3 F3 I10"), (0, "B3 F5 F3 F4 I3 I3"),
    (6, "B3 B3 B5 F4/0+3 F3 F3"), (7, "I20/3+9/12+8"), (0, "B4 B3 I4 I6"), (0, "B3 F6/0+6"),
    (0, "F4 I4/0+2 I6"), (8, "B4/2+2 F4 I6"), (0, "I5/0+5 I4"), (0, "B3 B3 I4/0+4"), (0, "B3"),
    (3, "F5"), (0, "B3"), (10, "I3")]


def simulate(rng, change=0.0, cat_sd=0.1, home_sd=0.0, drift=0.0, late=0.0):
    """One data set with the real session sizes and order-free spread of the real clips.

    change: shared log-change of the call from first to last; cat_sd, home_sd: unshared trends;
    drift: dB rise of the background over a session, which cuts call edges shorter;
    late: share of unchecked sessions whose last numbers went to overlooked, 40% shorter calls.
    """
    sessions, uncut = [], []
    home_trend = rng.normal(0, home_sd, 11)
    for cat, (home, items) in enumerate(LAYOUT):
        trend = change + home_trend[home] + rng.normal(0, cat_sd)
        for item in items.split():
            head, *covered = item.split("/")
            n = int(head[1:])
            x, noise = np.linspace(-0.5, 0.5, n), rng.normal(size=n)
            for i in range(1, n):  # neighbouring calls resemble each other
                noise[i] = 0.3 * noise[i - 1] + 0.91 ** 0.5 * noise[i]
            body = 0.5 * np.exp(0.38 * noise)
            if not covered and n > 4 and rng.random() < late:
                body[-(n // 5):] *= 0.6
            stretch = np.exp(trend * x)
            background = 21 + drift * x + rng.normal(0, 1.9, n)
            gap = 57 + rng.normal(0, 8) + rng.normal(0, 4.4, n) - background
            values = {"duration": (body + 0.009 * np.maximum(gap, 5)) * stretch,
                      "loud": (body + 0.009 * order.DROP_DB) * stretch * np.exp(rng.normal(0, 0.2, n)),
                      "background": background}
            who = {"cat": cat, "home": home, "label": head[0]}
            sessions.append({**who, **values, "loud": values["loud"][gap >= order.GAP_DB]})
            for part in covered:
                start, length = map(int, part.split("+"))
                uncut.append({**who, "duration": values["duration"][start:start + length]})
    return sessions, uncut


def rates(repeats, seed=20261221, cats=False, **world):
    """How often each test and each verdict comes up."""
    rng, out = np.random.default_rng(seed), []
    for _ in range(repeats):
        sessions, uncut = simulate(rng, **world)
        primary, loud = order.trend(sessions, "duration"), order.trend(sessions, "loud")
        word = order.verdict(primary, loud, order.trend(uncut, "duration"))
        low, high = primary["ci95"]
        row = [primary["estimate"], primary["p"] <= 0.05, primary["p"] <= order.FIRST_STEP,
               word.startswith("supported"), word == "supported within scope",
               word.startswith("no shared"), order.trend(sessions, "background")["p"] <= 0.05,
               (high - low) / 2]
        if cats:  # random instead of all flips, for speed
            x, n = np.array(list(order.unit_values(sessions, "duration", unit="cat").values())).T
            flips = np.abs(rng.choice([-1, 1], (999, len(x))) @ (x * n ** 0.5))
            row.append((1 + np.sum(flips >= abs(x @ n ** 0.5) - 1e-9)) / 1000 <= 0.05)
        out.append(row)
    names = ("mean_tau", "p<=.05", "p<=.01", "supported_at_.05", "supported_at_.01",
             "no_shared_change", "background_p<=.05", "ci_half_width", "cat_flip_p<=.05")
    return {k: round(float(v), 3) for k, v in zip(names, np.mean(out, 0))}


def table_row(world):
    return json.dumps({"world": world, **rates(1000, cats=True, **world)})


class OfflineTest(unittest.TestCase):
    def test_sessions_follow_the_counter_and_drop_the_miscoded_clip(self):
        names = ["I_AAA01_MC_FN_OWN01_103.wav", "I_AAA01_MC_FN_OWN01_101.wav",
                 "I_AAA01_MC_FN_OWN10_101.wav", "I_AAA01_MC_FN_OWN01_201.wav"]
        sessions, dropped = order.admit(names)
        self.assertEqual(dropped, 1)
        self.assertEqual([s["names"] for s in sessions], [[names[1], names[0]], [names[3]]])
        with self.assertRaisesRegex(ValueError, "unexpected clip name"):
            order.admit(["X_AAA01_MC_FN_OWN01_101.wav"])

    def test_late_numbers_return_to_their_place_in_that_session_only(self):
        def numbers(label, kept):
            names = [f"{label}_AAA01_EU_FN_OWN01_1{n:02d}.wav" for n in kept]
            return [int(name[-6:-4]) for name in order.admit(names)[0][0]["names"]]
        kept = [n for n in range(1, 22) if n != 8]
        self.assertEqual(numbers("I", kept), [1, 2, 3, 4, 5, 6, 7, 18, 9, 10, 11, 12, 13, 14,
                                              15, 19, 16, 20, 17, 21])
        self.assertEqual(numbers("B", kept), kept)

    def test_any_input_but_the_pinned_release_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "440"):
                order.run(folder, folder)
            with self.assertRaisesRegex(ValueError, "extras.zip"):
                order.require_sequences(folder)

    def test_verdict_needs_every_gate(self):
        def result(estimate, p, ci=(-.5, .5)):
            return {"estimate": estimate, "p": p, "ci95": list(ci)}
        good = result(.2, .01)
        self.assertEqual(order.verdict(good, good, good), "supported within scope")
        self.assertEqual(order.verdict(result(.2, .03), good, good), "supported only if Holm passes")
        for loud, uncut in ((result(.2, .2), good), (result(-.2, .01), good), (good, result(-.1, .5))):
            self.assertIn("not excluded", order.verdict(good, loud, uncut))
        self.assertEqual(order.verdict(result(.1, .2), good, good), "inconclusive")
        self.assertEqual(order.verdict(result(0, .9, (-.2, .1)), good, good),
                         "no shared change of 25%")


@unittest.skipIf(np is None, "needs experiments/cat_call_order_requirements.txt")
class SyntheticTest(unittest.TestCase):
    def test_flip_test_and_its_interval_agree(self):
        x, w = np.array([.3, .1, .4, -.1, .2, .5, .25, .05]), np.array([1, 2, 1, 3, 1, 2, 1, 1.])
        result = order.flip_test(x, w)
        signs = np.array(np.meshgrid(*[[1, -1]] * 8)).reshape(8, -1).T
        brute = np.mean(np.abs(signs @ (w * x)) >= abs(w @ x) - 1e-9)
        self.assertAlmostEqual(result["p"], brute)
        for end, outward in zip(result["ci95"], (-1, 1)):
            self.assertGreater(order.flip_test(x - end + outward * 1e-6, w)["p"], 0.05)
            self.assertLessEqual(order.flip_test(x - end - outward * 1e-6, w)["p"], 0.05)

    def test_planted_change_is_found_in_both_directions(self):
        for change in (0.45, -0.45):
            found = rates(150, change=change)
            self.assertGreater(found["supported_at_.05"], 0.9)
            self.assertGreater(found["mean_tau"] * change, 0)

    def test_no_shared_change_stays_near_five_percent(self):
        for world in ({}, {"home_sd": 0.2, "cat_sd": 0.2}, {"late": 0.2}):
            found = rates(600, **world)
            self.assertLess(found["p<=.05"], 0.08)
            self.assertLess(found["supported_at_.05"], 0.06)

    def test_background_drift_alone_is_not_called_an_effect(self):
        found = rates(400, drift=20.0)
        self.assertGreater(found["p<=.05"], 0.2)  # the confound does move the cut edges
        self.assertGreater(found["background_p<=.05"], 0.95)  # the control sees it
        self.assertLess(found["supported_at_.05"], 0.06)

    def test_run_reads_audio_and_survives_a_volume_change(self):
        rng = np.random.default_rng(3)

        def write(path, x):
            with wave.open(str(path), "wb") as audio:
                audio.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
                audio.writeframes(x.astype("<i2").tobytes())

        def clip(length, gain):
            x = rng.normal(0, 8, 8000 + length)
            shape = np.sin(np.pi * np.arange(length) / length) ** 0.5
            x[4000:-4000] += gain * shape * rng.normal(0, 3000, length)
            return x
        with tempfile.TemporaryDirectory() as clips, tempfile.TemporaryDirectory() as sequences:
            for home in range(9):
                parts = [clip(3000 + 500 * i, 1 / (1 + i)) for i in range(4)]
                for i, x in enumerate(parts):
                    write(Path(clips) / f"I_CAT{home:02d}_EU_FN_OWN{home:02d}_1{i + 1:02d}.wav", x)
                write(Path(sequences) / f"I_CAT{home:02d}_EU_FN_OWN{home:02d}_1SEQ1.wav", np.concatenate(parts))
            result = order.evaluate(clips, sequences)
            audit = order.evaluate(clips, sequences, audit=True)
        self.assertEqual(result["order_steps_confirmed_in_uncut_audio"], [27, 27])
        self.assertAlmostEqual(result["primary_duration"]["estimate"], 1.0)
        self.assertEqual(result["primary_duration"]["p"], 2 / 2 ** 9)
        self.assertGreater(result["check_time_within_15db_of_peak"]["estimate"], 0.9)
        self.assertEqual(result["verdict"], "supported within scope")
        self.assertIsNone(result["check_isolation_minus_home"])  # no home situation to compare
        self.assertNotIn("OWN", str(result))
        self.assertNotIn("primary_duration", audit)


if __name__ == "__main__":
    if sys.argv[1:] == ["simulate"]:
        worlds = [{}, {"cat_sd": 0.2, "home_sd": 0.2}, {"late": 0.2}, {"late": 1.0},
                  {"drift": 10.0}, {"drift": 20.0},
                  *({"change": c} for c in (0.1, 0.15, 0.2, 0.22, 0.25, 0.3, 0.35, 0.4)),
                  {"change": 0.3, "cat_sd": 0.2, "home_sd": 0.1}]
        with Pool(4) as pool:
            for line in pool.imap(table_row, worlds):
                print(line, flush=True)
    else:
        unittest.main()
