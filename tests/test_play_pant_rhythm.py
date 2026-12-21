import csv
import json
import math
import random
import tempfile
import sys
import unittest
from multiprocessing import Pool
from pathlib import Path

from experiments import play_pant_rhythm as ppr

P, G = "Pant", "Growl"
# (pants, other dog sounds) per reserved session: published label counts, for simulation only.
COUNTS = (((122, 149),), ((5, 8), (21, 14), (96, 10)), ((54, 53), (56, 11)), ((40, 10), (57, 38)),
          ((16, 17), (76, 43)), ((38, 9), (31, 5)), ((24, 20), (20, 5), (22, 7)), ((57, 21),),
          ((50, 0),), ((19, 5), (12, 9)), ((17, 11), (13, 9)), ((11, 3),))


def synthetic(rng, kind="independent", effect=0.0):
    """One data set with the reserved label counts and the explored dogs' durations and gaps.

    drift: slower phases also have fewer switches. elapsed: a switch grows likelier the longer a
    type has gone on. cut: noise splits 30% of pant bouts into 2-4 pieces with ordinary gaps.
    """
    shape = {"Pant": (0.4, 1.0), "Growl": (-0.6, 0.7), "Grunt": (-0.9, 0.6), "other": (-0.8, 0.8)}
    pause = lambda: 0.2 + math.exp(rng.gauss(0, 1.2))  # silence between two sounds of one type
    dogs = []
    for sessions in COUNTS:
        mix, dog = [rng.random() + 0.1 for _ in range(3)], []
        for pants, others in sessions:
            n, share = pants + others, pants / (pants + others)
            leave = min(0.7 * (1 - share) / share, 0.9)
            trend, phase = rng.gauss(0, 0.5), rng.uniform(0, math.tau)
            now, since, t, events = "Pant", 0.0, 0.0, []
            while len(events) < n:
                u = 2 * len(events) / n - 1
                slow = trend * u + 0.5 * math.sin(math.pi * 1.5 * u + phase) if kind == "drift" else 0
                length = math.exp(rng.gauss(*shape[now]) + (slow if now == "Pant" else 0))
                cuts = [1.0]
                if kind == "cut" and now == "Pant" and rng.random() < 0.3:
                    cuts = sorted(rng.random() for _ in range(rng.randint(1, 3))) + cuts
                for x, y in zip([0.0] + cuts, cuts):
                    events.append((t, t + length * (y - x), now))
                    t = events[-1][1] + (pause() if y < 1 else 0)
                logit = math.log(leave / (1 - leave)) if now == "Pant" and leave else 1.7
                logit -= 1.2 * slow
                if kind == "elapsed":
                    logit += 0.8 * math.log((t - since) / 3)
                if effect and len(events) > 2:
                    a, b, c = (e[0] for e in events[-3:])
                    logit += effect * math.log((b - a) / (c - b))
                if leave and rng.random() < 1 / (1 + math.exp(-logit)):
                    odds = {k: w for k, w in zip((*ppr.TYPES[1:], "other"), mix) if k != now}
                    back = now != "Pant" and rng.random() < 0.8
                    now = "Pant" if back else rng.choices(list(odds), odds.values())[0]
                    t += 0 if rng.random() < 0.55 else math.exp(rng.gauss(-0.9, 1.2) + slow)
                    since = t
                else:
                    t += pause() * math.exp(slow)
            dog.append((events, []))
        dogs.append(dog)
    return dogs


def simulate(kind="independent", effect=0.0, repeats=2000, seed=ppr.SEED):
    """Share of synthetic data sets below 0.05, below 0.01 (worst Holm step), and supported."""
    rng, rows = random.Random(seed), []
    for _ in range(repeats):
        dogs = synthetic(rng, kind, effect)
        test = ppr.compare(dogs)[1]
        gate = (ppr.verdict(test, [ppr.compare(dogs, block=120)[1], ppr.compare(dogs, ppr.merged)[1]])
                if test["p"] <= 0.05 else "")
        rows.append((test["auc"], test["p"], gate == "candidate support",
                     test["information"], test["dogs"]))
    mean = lambda values: round(sum(values) / repeats, 4)
    return {"case": kind, "effect": effect, "mean_auc": mean(r[0] for r in rows),
            "p_below_0.05": mean(r[1] <= 0.05 for r in rows),
            "p_below_0.01": mean(r[1] <= 0.01 for r in rows),
            "candidate_support": mean(r[2] for r in rows), "mean_information": mean(r[3] for r in rows),
            "mean_dogs": mean(r[4] for r in rows)}


def onsets(times, kinds, length=0.1):
    return [(t, t + length, k) for t, k in zip(times, kinds)]


class Statistic(unittest.TestCase):
    def test_ratio_uses_only_the_two_completed_intervals(self):
        for last in (3.5, 9.0):  # when the next sound starts must not matter
            (key, switch, ratio), = ppr.points(onsets([0, 2, 3, last], [P, P, P, G]), 0)
            self.assertEqual(key[:4], (0, P, P, P))
            self.assertTrue(switch)
            self.assertAlmostEqual(ratio, 2 / 3)

    def test_excluded_points(self):
        self.assertEqual(ppr.points(onsets([0, 2, 3, 14], [P] * 4), 0), [])        # long silence
        self.assertEqual(ppr.points(onsets([0, 2, 3, 4], [G, P, P, P]), 0), [])    # run began at b
        self.assertEqual(len(ppr.points(onsets([0, 2, 3, 4], [P, G, P, P]), 0)), 1)
        near, far = [(2.5, 2.8)], [(8, 9)]
        self.assertEqual(ppr.points(onsets([0, 2, 3, 4], [P] * 4), 0, human=near), [])
        self.assertEqual(len(ppr.points(onsets([0, 2, 3, 4], [P] * 4), 0, human=far)), 1)

    def test_tempo_and_swap(self):
        ratio = lambda times: ppr.points(onsets(times, [P] * 4, 0.01), 0)[0][2]
        self.assertAlmostEqual(ratio([0, 1, 3, 4]), ratio([0, 2, 6, 8]))      # tempo cancels
        self.assertAlmostEqual(ratio([0, 1, 3, 4]) + ratio([0, 2, 3, 4]), 1)  # swap mirrors

    def test_concordance_is_stratified(self):
        rows = [("s", False, 0.1), ("s", False, 0.2), ("s", True, 0.3), ("alone", True, 0.0)]
        value, info = ppr.concordance(rows)
        self.assertEqual((value, info), (0.5, 2 / 4))
        self.assertEqual(ppr.concordance([("s", False, 0.4), ("s", True, 0.4)])[0], 0)

    def test_group_test_is_exact_and_matches_its_interval(self):
        self.assertEqual(ppr.group_test([(0.1, 3)] * 6)["p"], 2 / 64)
        rng = random.Random(1)
        for _ in range(200):
            result = ppr.group_test([(rng.gauss(0.07, 0.1), rng.uniform(2, 20)) for _ in range(8)])
            low, high = result["ci95"]
            if abs(low - 0.5) > 1e-3 and abs(high - 0.5) > 1e-3:  # rounding aside
                self.assertEqual(result["p"] <= 0.05, low > 0.5 or high < 0.5)

    def test_merge_and_verdict(self):
        self.assertEqual(ppr.merged([(0, 1, P), (1.5, 2, P), (2, 3, G), (5, 6, G)]),
                         [(0, 2, P), (2, 3, G), (5, 6, G)])
        good, bad, weak = {"auc": .6, "p": .01}, {"auc": .45, "p": .6}, {"auc": .6, "p": .2}
        self.assertEqual(ppr.verdict(good, [good, weak]), "candidate support")
        self.assertEqual(ppr.verdict(good, [good, bad]), "not separated from a rival")
        self.assertEqual(ppr.verdict(good, [None]), "not separated from a rival")
        self.assertEqual(ppr.verdict(weak, [good]), "inconclusive")


class Simulation(unittest.TestCase):
    def test_planted_effect_is_found_in_both_directions(self):
        for effect, side in ((0.6, 1), (-0.6, -1)):
            result = simulate(effect=effect, repeats=80)
            self.assertGreater(result["p_below_0.05"], 0.8)
            self.assertGreater(side * (result["mean_auc"] - 0.5), 0.1)

    def test_rivals_alone_are_not_called_an_effect(self):
        for kind in ("independent", "drift", "elapsed", "cut"):
            with self.subTest(kind):  # 400 sets: 0.05 has a standard error of 0.011
                self.assertLess(simulate(kind, repeats=400)["p_below_0.05"], 0.095)


class Files(unittest.TestCase):
    def test_scores_a_synthetic_release_and_prints_no_identifier(self):
        rng, letters = random.Random(3), {P: "E", G: "A", "Grunt": "H", "other": "I"}
        with tempfile.TemporaryDirectory() as folder:
            root, rows = Path(folder), []
            for layer in ("FirstLayer", "SecondLayer"):
                (root / layer).mkdir()
            dogs = synthetic(rng) + synthetic(rng)[:5]
            for d, sessions in enumerate(dogs):
                for k, (events, _) in enumerate(sessions):
                    stem = f"SECRET-{d:02d}-{k}"
                    rows.append({"Audio_file": stem + ".wav", "ID_dog": f"SECRET{d}",
                                 "Recording_date": f"2001-01-{d % 11 + 1:02d}"})
                    with open(root / "FirstLayer" / f"{stem}.Table.1.selections.txt", "w") as out:
                        out.write("Selection\tBegin Time (s)\tEnd Time (s)\tAnnotation\n1\t0\t0.1\tL\n")
                        out.writelines(f"1\t{s}\t{e}\t{letters[x]}\n" for s, e, x in events)
                    with open(root / "SecondLayer" / f"{stem}.Table.1.selections_2nd.txt", "w") as out:
                        out.write("tmin\ttier\ttext\ttmax\n0\tnoise\tHuman\t0.1\n")
                        out.writelines(f"{s}\tcalls\t{x if x != 'other' else 'Sneeze'}\t{e}\n"
                                       for s, e, x in events)
            with open(root / "meta.csv", "w", newline="") as out:
                table = csv.DictWriter(out, list(rows[0]), delimiter=";")
                table.writeheader()
                table.writerows(rows)
            with self.assertRaisesRegex(ValueError, "differ from Zenodo"):
                ppr.require_release(root / "meta.csv", root)
            explored = ppr.load(root / "meta.csv", root, "explore")
            result = ppr.score(root / "meta.csv", root)
            text = json.dumps([result, ppr.audit(explored)])
        self.assertEqual(result["primary"]["dogs"] + result["dogs_without_enough_information"]
                         + len(explored), len(dogs))
        self.assertEqual(result["primary"], result["secondary"]["S4_first_annotation_layer"])
        self.assertTrue(math.isfinite(result["primary"]["p"]))
        for private in ("SECRET", "2001"):
            self.assertNotIn(private, text)


if __name__ == "__main__":
    if "--simulate" in sys.argv:
        cases = [(kind,) for kind in ("independent", "drift", "elapsed", "cut")]
        cases += [("independent", e) for e in (0.2, 0.3, 0.4, 0.5, 0.6, -0.3)]
        with Pool(4) as pool:
            print(json.dumps(pool.starmap(simulate, cases, 1), indent=1))
    else:
        unittest.main()
