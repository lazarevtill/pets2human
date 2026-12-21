"""Tests, plus the false-positive and power simulation reported in the plan:

    python -m tests.test_cat_identity_one_household --simulate 2000
"""

import json
import sys
import tempfile
import unittest
import wave
from functools import partial
from multiprocessing import Pool
from pathlib import Path

from experiments import cat_identity_one_household as study

np = study.np
# Clips per cat in the order of study.CELLS, counted from file names; no audio was used.
SHARED = [(1, 0, 3, 0, 0, 4, 16, 0, 16, 0), (4, 4, 4, 3, 0, 6, 16, 1, 1, 0), (3, 1, 2, 5, 3, 4, 3, 0, 3, 0),
          (4, 0, 3, 0, 0, 2, 4, 0, 6, 0), (2, 2, 3, 6, 2, 0, 0, 0, 0, 0), (1, 1, 2, 0, 0, 0, 1, 5, 4, 0),
          (0, 0, 0, 0, 0, 4, 4, 0, 6, 0), (3, 0, 3, 0, 0, 0, 4, 0, 0, 0), (3, 2, 2, 0, 0, 0, 0, 0, 0, 0),
          (3, 1, 0, 0, 0, 0, 0, 1, 0, 0)]
OTHERS = [(5, 10, 11, 0, 2, 0, 7, 12, 7, 0), (0, 0, 0, 3, 0, 0, 10, 19, 11, 5), (3, 5, 2, 6, 3, 5, 1, 2, 0, 0),
          (3, 0, 1, 4, 3, 1, 5, 5, 5, 0), (2, 7, 1, 3, 0, 3, 0, 10, 0, 0), (3, 3, 5, 4, 3, 3, 0, 0, 0, 0),
          (0, 0, 0, 0, 0, 0, 20, 0, 0, 0), (4, 0, 0, 4, 0, 0, 6, 0, 0, 0), (2, 1, 0, 0, 1, 0, 0, 1, 0, 0),
          (0, 1, 1, 0, 0, 0, 0, 3, 0, 0), (0, 0, 0, 5, 0, 0, 0, 0, 0, 0)]
BLOCKS = [(c, *cell) for c, row in enumerate(SHARED) for cell, n in zip(study.CELLS, row) if n]
SCENARIOS = {  # strength of a stable voice, of a stable background, and how much of it the meow lets through
    "nothing stable": (0, 0, 1), "background 0.3": (0, .3, 1), "background 0.5": (0, .5, 1),
    "background 0.5, half masked": (0, .5, .5), "background in two cats": (0, 1, 1),
    "voice 0.3": (.3, 0, 1), "voice 0.4": (.4, 0, 1), "voice 0.5": (.5, 0, 1), "voice 0.6": (.6, 0, 1),
    "voice 0.7": (.7, 0, 1), "voice 0.6, background 0.3": (.6, .3, 1)}


def simulated(seed, scenario, permutations=1000, dims=26, rank=5, block_sd=.7):
    """One synthetic study on the real clip counts. Clip noise has SD 1; every cat x situation x
    session block has its own offset, half of its variance common to both arms."""
    rng = np.random.default_rng([study.SEED, seed])
    voice, background, through = SCENARIOS[scenario]
    size = np.array([n for row in SHARED + OTHERS for n in row if n])
    cat = np.array([c for c, row in enumerate(SHARED + OTHERS) for n in row if n])
    clip_cat = np.repeat(cat, size)
    away = clip_cat >= len(SHARED)

    def stable(strength):  # one vector per cat inside a random low-rank subspace
        base = np.linalg.qr(rng.normal(size=(dims, dims)))[0][:, :rank] * np.sqrt(dims / rank)
        return strength * rng.normal(size=(cat.max() + 1, rank)) @ base.T
    place, common, means = stable(background), rng.normal(size=(len(cat), dims)), []
    if scenario == "background in two cats":
        place[2:] = 0
    for effect in (stable(voice) + through * place, place):
        centre = effect[cat] + block_sd * np.sqrt(.5) * (common + rng.normal(size=common.shape))
        clips = np.repeat(centre, size, 0) + rng.normal(size=(size.sum(), dims))
        clips = clips * np.exp(rng.normal(0, .7, dims)) @ np.linalg.qr(rng.normal(size=(dims, dims)))[0]
        z = clips @ study.whitener(clips[away], clip_cat[away])
        means.append((np.add.reduceat(z, np.r_[0, size.cumsum()[:-1]]) / size[:, None])[:len(BLOCKS)])
    out = study.compare(*means, study.shuffles(BLOCKS, permutations, rng), study.matchings(BLOCKS))
    return [out["vocal"]["estimate"], out["handles"]["estimate"], out["p_primary"], *out["delta"]["ci95"]]


def simulate(studies, scenario, mapper=map):
    a = np.array(list(mapper(partial(simulated, scenario=scenario), range(studies))))
    truth = (a[:, 0] - a[:, 1]).mean()
    return study.tidy({"vocal": a[:, 0].mean(), "handles": a[:, 1].mean(), "p<=0.05": (a[:, 2] <= .05).mean(),
                       "p<=0.01": (a[:, 2] <= .01).mean(),
                       "delta_ci_covers": ((a[:, 3] <= truth) & (truth <= a[:, 4])).mean()})


class LayoutTest(unittest.TestCase):
    def test_miscoded_owner_is_dropped_and_unknown_name_refused(self):
        names = ["B_AAA01_MC_FN_OWN01_101.wav", "F_AAA01_MC_FN_OWN01_201.wav", "F_AAA01_MC_FN_OWN10_201.wav"]
        rows, dropped = study.admit(names)
        self.assertEqual((len(rows), dropped, {r[4] for r in rows}), (2, 1, {"OWN01"}))
        with self.assertRaisesRegex(ValueError, "unexpected clip name"):
            study.admit(["X_AAA01_MC_FN_OWN01_101.wav"])

    def test_any_input_but_the_pinned_release_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaisesRegex(ValueError, "440"):
                study.run(folder)

    def test_counts_in_the_plan(self):
        self.assertEqual((sum(map(sum, SHARED)), sum(map(sum, OTHERS)), len(BLOCKS)), (187, 252, 49))
        rows = study.matchings(BLOCKS)
        self.assertEqual((len(rows), len({r[:2] for r in rows}), len({c for r in rows for c in r[:2]})), (133, 38, 10))
        strict = study.matchings(BLOCKS, cross_situation=True)
        self.assertEqual((len(strict), len({r[:2] for r in strict})), (61, 23))

    def test_a_session_never_meets_itself_and_cells_are_matched(self):
        for strict in (False, True):
            for i, j, iu, iv, ju, jv in study.matchings(BLOCKS, cross_situation=strict):
                self.assertNotEqual(BLOCKS[iu][2], BLOCKS[iv][2])
                self.assertEqual((BLOCKS[iu][1:], BLOCKS[iv][1:]), (BLOCKS[ju][1:], BLOCKS[jv][1:]))
                self.assertEqual((BLOCKS[iu][0], BLOCKS[iv][0], BLOCKS[ju][0], BLOCKS[jv][0]), (i, i, j, j))
                self.assertFalse(strict and BLOCKS[iu][1] == BLOCKS[iv][1])

    def test_verdict(self):
        self.assertEqual(study.verdict(.01, (.6, .9), (.1, .4)), "supported within scope")
        self.assertEqual(study.verdict(.03, (.6, .9), (.1, .4)), "decided by Holm across the five tests")
        self.assertEqual(study.verdict(.3, (.4, .8), (-.1, .4)), "inconclusive")
        self.assertEqual(study.verdict(.3, (.4, .7), (-.1, .4)), "contradicted")
        self.assertEqual(study.verdict(.3, (.4, .8), (-.4, -.1)), "contradicted")


@unittest.skipIf(np is None, "needs experiments/cat_identity_one_household_requirements.txt")
class SyntheticTest(unittest.TestCase):
    def test_pitch_ignores_filtering(self):
        t = np.arange(6000) / 8000
        for f0 in (300, 620, 1100):
            parts = [np.sin(2 * np.pi * f0 * h * t) for h in range(1, 4)]
            for tilt in (1, .3, 3):  # the same voice through three different headset fits
                got = study.pitch(sum(900 * tilt ** h * p for h, p in enumerate(parts)))[0]
                self.assertAlmostEqual(got, np.log2(f0), delta=.04)

    def test_shuffles_stay_inside_cells(self):
        order = study.shuffles(BLOCKS, 50, np.random.default_rng(1))
        self.assertTrue((order[0] == np.arange(len(BLOCKS))).all())
        self.assertTrue(all(BLOCKS[a][1:] == BLOCKS[b][1:] for row in order for a, b in enumerate(row)))

    def clips(self, stable):
        """Six cats in one home and four elsewhere: the stable cue is the voice or a background hum."""
        rng, t = np.random.default_rng(3), np.arange(14000) / 8000
        with tempfile.TemporaryDirectory() as folder:
            for cat in range(10):
                voice, hum = 350 * 1.12 ** (cat % 6), 500 + 550 * (cat % 6)
                for cell in ("B1", "B2", "I1", "I3"):
                    for clip in range(3):
                        f0 = voice * rng.normal(1, .02) if stable == "voice" else rng.uniform(350, 700)
                        x = rng.normal(0, 20, 14000)
                        x[4000:-4000] += sum(1500 / h * np.sin(2 * np.pi * f0 * h * t[4000:-4000]) for h in (1, 2, 3))
                        x += 60 * np.sin(2 * np.pi * (hum if stable == "hum" else rng.uniform(300, 3500)) * t)
                        home = 0 if cat < 6 else cat
                        name = f"{cell[0]}_CAT{cat:02d}_EU_F{'NI'[cat % 2]}_OWN{home:02d}_{cell[1]}{clip:02d}.wav"
                        with wave.open(str(Path(folder) / name), "wb") as audio:
                            audio.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
                            audio.writeframes(x.astype("<i2").tobytes())
            return study.evaluate(folder, permutations=2000)

    def test_voice_is_found_and_background_is_not_called_voice(self):
        found = self.clips("voice")
        self.assertEqual(found["verdict"], "supported within scope")
        self.assertGreater(found["primary_other_session"]["vocal"]["estimate"], .9)
        self.assertGreater(found["secondary"]["pitch_and_duration_as_vocal_arm"]["vocal"]["estimate"], .9)
        self.assertNotRegex(json.dumps(found), "OWN|CAT")
        rival = self.clips("hum")
        self.assertGreater(rival["primary_other_session"]["handles"]["estimate"], .9)
        self.assertGreater(rival["primary_other_session"]["p_primary"], .05)

    def test_false_positive_rate_and_power(self):
        for rival in ("nothing stable", "background 0.3", "background 0.5"):
            result = simulate(400, rival)
            self.assertLess(result["p<=0.05"], .083, rival)  # 0.05 plus three standard errors
        self.assertGreater(result["handles"], .7)  # that background does identify the cats
        self.assertGreater(simulate(200, "voice 0.7")["p<=0.05"], .85)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--simulate"]:
        with Pool(4) as pool:
            table = {s: simulate(int(sys.argv[2]), s, partial(pool.map, chunksize=8)) for s in SCENARIOS}
        print(json.dumps(table, indent=1))
    else:
        unittest.main()
