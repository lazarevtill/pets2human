"""Synthetic checks of the dog settings and check 5 of the iNaturalist recorder-background test. No animal evidence."""

import unittest
from unittest import mock

from experiments.inat_dog_sounds_fetch import eligible

try:
    from experiments import inat_dog_background_recorder as dog
except ImportError:  # the offline CI has no third-party packages
    dog = None


class Fetch(unittest.TestCase):
    def test_only_open_licences_with_a_file_and_each_sound_once(self):
        sound = {"id": 9, "license_code": "cc-by-nc", "file_url": "https://static.example/sounds/9.m4a?1"}
        obs = [{"id": 5, "user": {"login": "u"}, "observed_on": "2020-01-02",
                "sounds": [sound, {"id": 10, "license_code": "cc-by-nc-nd", "file_url": "https://a/10.mp3"},
                           {"id": 11, "license_code": None, "file_url": "https://a/11.mp3"},
                           {"id": 12, "license_code": "cc0", "file_url": None},
                           {"id": 13, "license_code": "cc0", "file_url": "http://a/13.wav"}]},
               {"id": 6, "user": {"login": "v"}, "sounds": [sound]}]
        rows = eligible(obs)
        self.assertEqual([(r["sound_id"], r["sound_file"], r["observation_id"]) for r in rows],
                         [(9, "sounds/9.m4a", 5)])


@unittest.skipIf(dog is None, "needs numpy and scipy")
class DogSettings(unittest.TestCase):
    def test_settings_apply_inside_the_run_and_are_restored(self):
        h = dog.harness
        cat = (list(h.CAT), h.SEED, h.MANIFEST_SHA, h._load)
        seen = {}

        def fake_run(*args):
            seen.update(CAT=list(h.CAT), CAT_ONLY=list(h.CAT_ONLY), SEED=h.SEED, load=h._load)
            raise RuntimeError("stop")

        with mock.patch.object(h, "run", fake_run), self.assertRaises(RuntimeError):
            dog.run("cache", "yamnet", "out")
        self.assertEqual(seen, {"CAT": list(range(67, 76)), "CAT_ONLY": list(range(69, 76)), "SEED": 20261223,
                                "load": dog._init})
        self.assertEqual((list(h.CAT), h.SEED, h.MANIFEST_SHA, h._load), cat)

    def test_worker_initializer_sets_dog_classes(self):
        h = dog.harness
        with mock.patch.multiple(h, CAT=h.CAT, CAT_ONLY=h.CAT_ONLY, SEED=h.SEED, MANIFEST_SHA=h.MANIFEST_SHA), \
                mock.patch.object(dog, "_cat_load") as load:
            dog._init("folder")
            self.assertEqual((h.CAT, h.CAT_ONLY), (dog.DOG, dog.DOG_ONLY))
        load.assert_called_once_with("folder")

    def test_strict_gate_drops_frames_near_flagged_windows(self):
        np = dog.np
        x = np.r_[np.random.default_rng(5).normal(0, 10, 16000), np.random.default_rng(6).normal(0, 1000, 16000)]
        clean = np.zeros((21, 3))
        background, _ = dog.harness.masks(x, clean)
        strict, thinned = dog.strict_masks(x, clean, 1)
        self.assertTrue((strict == background).all() and (thinned == background).all())
        weak = clean.copy()
        weak[:, 0] = .07  # passes the harness gate (0.1), fails the strict one (0.05)
        strict, thinned = dog.strict_masks(x, weak, 1)
        self.assertEqual((strict.sum(), thinned.sum()), (0, 0))
        self.assertGreater(dog.harness.masks(x, weak)[0].sum(), 50)
        near = clean.copy()
        near[3, 2] = .2  # voice in one window: its neighbours' frames go too
        strict, thinned = dog.strict_masks(x, near, 1)
        window = np.minimum(np.rint((80 * np.arange(len(strict)) + 100) / 1600).astype(int), 20)
        self.assertFalse(strict[np.isin(window, [2, 3, 4])].any())
        self.assertTrue(strict[window == 6].any())
        self.assertFalse((strict & ~dog.harness.masks(x, near)[0]).any())
        self.assertEqual(thinned.sum(), strict.sum())
        self.assertFalse((thinned & ~dog.harness.masks(x, near)[0]).any())

    @mock.patch.multiple("experiments.inat_background_recorder", ORDERS=200, DRAWS=400)
    def test_strict_check_finds_a_planted_signature_in_the_strict_arm_only(self):
        np = dog.np
        rng = np.random.default_rng(3)
        sig = rng.normal(size=(12, 25))
        records = [{"observer": o, "day": d, "background": rng.normal(size=25), "thinned": rng.normal(size=25),
                    "strict": rng.normal(size=25) + 2 * sig[o]} for o in range(12) for d in (1, 5, 9)]
        metric = [{a: rng.normal(size=25) for a in ("background", "thinned", "strict")} for _ in range(60)]
        out = dog.strict_check(records, metric)
        self.assertEqual((out["recorders"], out["blocks"]), (12, 36))
        self.assertGreater(out["strict"]["estimate"], .8)
        self.assertLess(abs(out["thinned"]["estimate"] - .5), .1)
        self.assertGreater(out["strict_minus_thinned"]["ci95"][0], 0)
        self.assertFalse(dog.strict_check(records[:6], metric)["estimable"])

    @mock.patch.multiple("experiments.inat_background_recorder", ORDERS=50)
    def test_format_stratified_shuffles_stay_within_their_format(self):
        from experiments.inat_dog_background_recorder_explore import stratified
        strata = [("aac",), ("wav",), ("aac",), ("aac", "wav"), ("wav",), ("aac",)]
        order = stratified(strata, dog.np.random.default_rng(1))
        self.assertTrue((order[0] == dog.np.arange(6)).all())
        self.assertTrue(all(strata[k] == strata[j] for row in order for j, k in enumerate(row)))
        self.assertGreater(len({tuple(row) for row in order}), 1)

    def test_format_stratified_shuffles_do_not_depend_on_the_hash_seed(self):
        import os
        import subprocess
        import sys
        code = ("import numpy as np; from experiments.inat_dog_background_recorder_explore import stratified; "
                "print(stratified([('aac',), ('wav',), ('mp3',), ('aac',), ('wav',), ('mp3',)] * 2, "
                "np.random.default_rng(1)).sum(0).tolist())")
        out = {subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True,
                              env={**os.environ, "PYTHONHASHSEED": str(s)}).stdout for s in range(4)}
        self.assertEqual(len(out), 1)


if __name__ == "__main__":
    unittest.main()
