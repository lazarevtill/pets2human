"""Tests, plus the false-positive and power simulation reported in the run record:

    python -m tests.test_cat_identity_other_homes --simulate 1000
"""

import json
import sys
import tempfile
import unittest
import wave
from functools import partial
from multiprocessing import Pool
from pathlib import Path

from experiments import cat_identity_one_household as t9
from experiments import cat_identity_other_homes as study
from tests.test_cat_identity_one_household import OTHERS, SCENARIOS, SHARED

np = study.np
# T-9's file-name counts with the roles swapped: cats outside the ten-cat home seen under >= 2 session numbers.
TEST = [row for row in OTHERS if len({cell[1] for cell, n in zip(t9.CELLS, row) if n}) >= 2]
BLOCKS = [(c, *cell) for c, row in enumerate(TEST) for cell, n in zip(t9.CELLS, row) if n]


def simulated(seed, scenario, permutations=1000, dims=26, rank=5, block_sd=.7):
    """T-9's synthetic study with the cohorts swapped: TEST cats are scored, the ten-cat home scales."""
    rng = np.random.default_rng([t9.SEED, seed])
    voice, background, through = SCENARIOS[scenario]
    size = np.array([n for row in TEST + SHARED for n in row if n])
    cat = np.array([c for c, row in enumerate(TEST + SHARED) for n in row if n])
    clip_cat = np.repeat(cat, size)
    metric = clip_cat >= len(TEST)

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
        z = clips @ t9.whitener(clips[metric], clip_cat[metric])
        means.append((np.add.reduceat(z, np.r_[0, size.cumsum()[:-1]]) / size[:, None])[:len(BLOCKS)])
    out = t9.compare(*means, t9.shuffles(BLOCKS, permutations, rng), t9.matchings(BLOCKS))
    return [out["vocal"]["estimate"], out["handles"]["estimate"], out["p_primary"], *out["vocal"]["ci95"],
            *out["delta"]["ci95"]]


def simulate(studies, scenario, mapper=map):
    a = np.array(list(mapper(partial(simulated, scenario=scenario), range(studies))))
    rule = [study.verdict(p, (v0, v1), (d0, d1)) for _, _, p, v0, v1, d0, d1 in a]
    return t9.tidy({"vocal": a[:, 0].mean(), "handles": a[:, 1].mean(), "p<=0.05": (a[:, 2] <= .05).mean(),
                    "p<=0.01": (a[:, 2] <= .01).mean(),
                    "supported": np.mean([v.startswith("supported") for v in rule]),
                    "contradicted": np.mean([v == "contradicted" for v in rule])})


class LayoutTest(unittest.TestCase):
    def test_cohorts_swap_and_single_session_cats_are_left_out(self):
        names = [f"B_SHR0{c}_MC_FN_OWN01_{s}01.wav" for c in range(3) for s in (1, 2)]
        names += ["B_AWAY1_EU_FN_OWN02_101.wav", "I_AWAY1_EU_FN_OWN02_201.wav", "B_ONCE1_EU_MN_OWN03_101.wav"]
        test, metric, unused = study.cohorts(t9.admit(names)[0])
        self.assertEqual(({r[2] for r in test}, len(metric), {r[2] for r in unused}), ({"AWAY1"}, 6, {"ONCE1"}))

    def test_counts_in_the_plan(self):
        self.assertEqual((len(TEST), sum(map(sum, TEST)), len(BLOCKS)), (8, 213, 47))
        self.assertEqual(sorted(map(sum, TEST), reverse=True), [54, 48, 27, 27, 26, 21, 5, 5])
        rows = t9.matchings(BLOCKS)
        self.assertEqual((len(rows), len({r[:2] for r in rows}), len({c for r in rows for c in r[:2]})), (128, 24, 8))
        strict = t9.matchings(BLOCKS, cross_situation=True)
        self.assertEqual((len(strict), len({r[:2] for r in strict}), len({c for r in strict for c in r[:2]})),
                         (74, 22, 8))

    def test_verdict(self):
        self.assertEqual(study.verdict(.01, (.6, .9), (.01, .4)), "supported within scope")
        self.assertEqual(study.verdict(.01, (.6, .9), (-.01, .4)), "inconclusive")  # needs the delta interval too
        self.assertEqual(study.verdict(.03, (.6, .9), (.1, .4)), "inconclusive")
        self.assertEqual(study.verdict(.3, (.4, .8), (-.1, .4)), "inconclusive")
        self.assertEqual(study.verdict(.3, (.4, .7), (-.1, .4)), "contradicted")
        self.assertEqual(study.verdict(.3, (.4, .8), (-.4, -.1)), "contradicted")
        self.assertEqual(study.verdict(.04, (.4, .7), (-.4, -.1)), "inconclusive")

    def test_wording(self):
        def arm(p, ci):
            return {"p": p, "ci95": ci}
        home = {"vocal": arm(.001, (.7, .95)), "delta": arm(.2, (-.1, .3)), "p_primary": .2}
        voice = {"vocal": arm(.001, (.7, .95)), "delta": arm(.001, (.1, .3)), "p_primary": .001}
        self.assertEqual(study.wording(home, voice), "cat plus home, not voice")
        self.assertEqual(study.wording(voice, home), None)
        self.assertEqual(study.wording(voice, {"vocal": arm(.3, (.3, .7))}), "cat plus headset or home, not voice")


def write(folder, name, x):
    with wave.open(str(Path(folder) / name), "wb") as audio:
        audio.setparams((1, 2, 8000, 0, "NONE", "not compressed"))
        audio.writeframes(np.clip(x, -32768, 32767).astype("<i2").tobytes())


@unittest.skipIf(np is None, "needs experiments/cat_identity_one_household_requirements.txt")
class SyntheticTest(unittest.TestCase):
    def test_audit_finds_a_copy_across_sessions_only(self):
        rng = np.random.default_rng(5)
        clips = [rng.normal(0, 100, 9000) for _ in range(4)]
        clips[0][3000:5000] += rng.normal(0, 3000, 2000)
        self.assertEqual(study.echoes(clips, np.array([1, 2, 2, 3])), {"comparisons": 10, "matches": 0})
        clips[2][6000:8500] = clips[0][2800:5300] * .5 + rng.normal(0, 30, 2500)  # quieter, shifted copy
        self.assertEqual(study.echoes(clips, np.array([1, 2, 2, 3]))["matches"], 2)  # found in both directions
        self.assertEqual(study.echoes(clips, np.array([1, 2, 1, 3]))["matches"], 0)  # same session is not audited

    def clips(self, stable, test_cats=6):
        """Six cats in one home set the scale; the others each live alone. The stable cue is the voice or a home hum."""
        rng, t = np.random.default_rng(3), np.arange(14000) / 8000
        with tempfile.TemporaryDirectory() as folder:
            for cat in range(6 + test_cats):
                voice, hum = 350 * 1.12 ** (cat % 6), 500 + 550 * (cat % 6)
                for cell in ("B1", "B2", "I1", "I3"):
                    for clip in range(3):
                        f0 = voice * rng.normal(1, .02) if stable == "voice" else rng.uniform(350, 700)
                        walk = np.cumsum(rng.normal(size=6000))  # wandering pitch, so no two meows repeat
                        phase = np.cumsum(f0 * (1 + .05 * (walk - walk.mean()) / walk.std())) / 8000
                        x = rng.normal(0, 20, 14000)
                        x[4000:-4000] += sum(1500 / h * np.sin(2 * np.pi * h * phase + rng.uniform(0, 2 * np.pi))
                                             for h in (1, 2, 3))
                        x += 60 * np.sin(2 * np.pi * (hum if stable == "hum" else rng.uniform(300, 3500)) * t)
                        home = 0 if cat < 6 else cat
                        write(folder, f"{cell[0]}_CAT{cat:02d}_EU_F{'NI'[cat % 2]}_OWN{home:02d}_{cell[1]}{clip:02d}.wav", x)
            return study.evaluate(folder, permutations=2000)

    def test_voice_is_found_and_a_home_hum_is_not_called_voice(self):
        found = self.clips("voice")
        self.assertEqual((found["test"], found["metric_from"]["cats"]), ({"clips": 72, "cats": 6, "homes": 6}, 6))
        self.assertEqual(found["shared_audio_audit"]["matches"], 0)
        self.assertEqual(found["verdict"], "supported within scope")
        self.assertGreater(found["secondary"]["pitch_and_duration_as_vocal_arm"]["vocal"]["estimate"], .9)
        self.assertNotRegex(json.dumps(found), "OWN|CAT")
        rival = self.clips("hum")
        self.assertGreater(rival["primary_other_session"]["handles"]["estimate"], .9)
        self.assertNotEqual(rival["verdict"], "supported within scope")

    def test_too_few_test_cats_stop_before_scoring(self):
        stopped = self.clips("voice", test_cats=4)
        self.assertEqual(stopped["verdict"], "stopped: underpowered, fewer than 5 test cats")
        self.assertNotIn("primary_other_session", stopped)

    def test_false_positive_rate(self):
        for rival in ("nothing stable", "background 0.5"):
            self.assertLess(simulate(200, rival)["supported"], .04, rival)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--simulate"]:
        with Pool(2) as pool:
            table = {s: simulate(int(sys.argv[2]), s, partial(pool.map, chunksize=8)) for s in SCENARIOS}
        print(json.dumps(table, indent=1))
    else:
        unittest.main()
