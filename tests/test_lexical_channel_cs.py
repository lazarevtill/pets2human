import random
import unittest

try:
    import numpy as np
except ModuleNotFoundError as exc:
    if exc.name != "numpy":
        raise
    raise unittest.SkipTest("requires numpy for the canineLexical study") from exc

from experiments import lexical_channel_cs as t
from experiments import lexical_channel_cs_after_check as ac


def analysis2(ws, we, cs, ce, thr1=0.5, thr2=0.3):
    """Literal transcription of the authors' Algorithm 1 for one (word, clip) pair."""
    out = set()
    if ce <= ws:
        return {"before"}
    if we <= cs:
        return {"after"}
    if ws <= cs < ce <= we:
        return {"during"}
    if ws < ce <= we:
        return {"before"} if (ws - cs) / (ce - cs) >= thr1 else {"during"}
    if ws <= cs < we:
        return {"after"} if (ce - we) / (ce - cs) >= thr1 else {"during"}
    if cs <= ws < we <= ce:
        left, right, over = ws - cs, ce - we, we - ws
        fl, fr = left / (ce - cs) >= thr2, right / (ce - cs) >= thr2
        if over >= left and over >= right:
            return {"during"}
        if fl and fr:
            return {"before", "during", "after"}
        if fl:
            return {"before"}
        if fr:
            return {"after"}
    return out


def toy(sentences):
    """Each sentence: (E group, word, class). One clip strictly before one word."""
    n = len(sentences)
    start = np.arange(n) * 20.0
    d = {"names": [f"s{i}" for i in range(n)], "start": start, "end": start + 1,
         "clip_sent": np.arange(n), "clip_s": start - 5, "clip_e": start - 0.5,
         "clip_cls": np.array([c for _, _, c in sentences]),
         "occ_word": np.array([w for _, w, _ in sentences]), "occ_sent": np.arange(n),
         "occ_ws": start + 0.2, "occ_we": start + 0.3}
    grp = np.array([g for g, _, _ in sentences])
    cfg = {"sent_grp": grp, "sent_strat": grp, "n_e": grp.max() + 1, "n_strata": grp.max() + 1,
           "keep_clip": np.ones(n, bool), "mode": "word", "occ_e": np.arange(n),
           "sent_half": np.array(["E"] * n)}
    return d, cfg


def score(d, cfg, loo=False):
    words, dirs, classes = np.array([0]), np.array([0]), np.array([1])
    n, a, b, ga, gt = t.evaluate(d, cfg, words, dirs, classes, t.e_pairs(d, cfg), loo)
    return t.means(n.sum(1), a.sum(1), b.sum(1), ga.sum(1), gt.sum(1))


class LexicalChannelTest(unittest.TestCase):
    def test_algorithm1_matches_a_literal_transcription(self):
        rng = random.Random(1)
        for _ in range(4000):
            ws = rng.choice(range(0, 20)) / 2
            we = ws + rng.choice(range(0, 8)) / 2
            cs = rng.choice(range(-4, 24)) / 2
            ce = cs + rng.choice(range(1, 30)) / 2
            b, du, a = t.algorithm1([ws], [we], [cs], [ce])
            got = {k for k, f in (("before", b), ("during", du), ("after", a)) if f[0]}
            self.assertEqual(got, analysis2(ws, we, cs, ce), (ws, we, cs, ce))

    def test_long_clip_counts_before_and_after(self):
        b, du, a = t.algorithm1([5.0], [5.1], [0.0], [10.0])
        self.assertTrue(b[0] and a[0] and du[0])

    def test_pure_channel_composition_has_no_within_channel_link(self):
        # Channels 0 and 1 only say word 0 and only do class 1; channels 2 and 3 say word 1, class 2.
        rows = [(g, 0 if g < 2 else 1, 1 if g < 2 else 2) for g in range(4) for _ in range(5)]
        within, pooled, n = score(*toy(rows))
        self.assertEqual(n, 1)
        self.assertAlmostEqual(pooled, 0.5)
        self.assertAlmostEqual(within, 0.0)

    def test_one_channel_within_equals_pooled(self):
        rows = [(0, 0, 1)] * 4 + [(0, 0, 2)] + [(0, 1, 2)] * 5
        within, pooled, _ = score(*toy(rows))
        self.assertAlmostEqual(within, pooled)
        self.assertAlmostEqual(pooled, 0.8 - 0.4)

    def test_leave_word_out_removes_self_dilution(self):
        rows = [(0, 0, 1)] * 2 + [(0, 1, 2)] * 2
        within, _, _ = score(*toy(rows))
        loo, _, _ = score(*toy(rows), loo=True)
        self.assertAlmostEqual(within, 0.5)
        self.assertAlmostEqual(loo, 1.0)

    def test_permutation_stays_inside_groups(self):
        rows = [(g, 0 if g < 2 else 1, 1 if g < 2 else 2) for g in range(4) for _ in range(5)]
        d, cfg = toy(rows)
        res = t.permutation(d, cfg, (np.array([0]), np.array([0]), np.array([1])), 0.0, 20)
        self.assertEqual(res["null_mean"], 0.0)  # contexts never leave their channel
        rows = [(g, w, 1 + w) for g in range(4) for w in (0, 1) for _ in range(5)]
        d, cfg = toy(rows)
        observed = score(d, cfg)[0]
        res = t.permutation(d, cfg, (np.array([0]), np.array([0]), np.array([1])), observed, 50)
        self.assertAlmostEqual(observed, 0.5)
        self.assertLess(res["null_mean"], observed)
        self.assertLess(res["p_one_sided"], 0.1)

    def test_bootstrap_brackets_a_constant_effect(self):
        rows = [(g, w, 1 + w) for g in range(6) for w in (0, 1) for _ in range(3)]
        d, cfg = toy(rows)
        words, dirs, classes = np.array([0]), np.array([0]), np.array([1])
        ci = t.bootstrap(*t.evaluate(d, cfg, words, dirs, classes, t.e_pairs(d, cfg)), draws=50)
        self.assertEqual(ci["m_within"], [0.5, 0.5])
        self.assertEqual(ci["r"], [1.0, 1.0])

    def test_group_parsing(self):
        self.assertEqual(t.parse_group("[UCa_b-c]_[v_1-x]_00001_00002"),
                         ("channel", "channel:UCa_b-c", "video:UCa_b-c/v_1-x"))
        self.assertEqual(t.parse_group("Some_Dog_video12_00003_00000"),
                         ("account", "account:Some_Dog", "video:Some_Dog/12"))
        self.assertEqual(t.parse_group("ab_cd-EF123_00000_00001"),
                         ("audioset", "audioset:ab_cd-EF123", "audioset:ab_cd-EF123"))
        self.assertEqual(t.parse_group("unknown"), (None, None, None))

    def test_split_is_fixed_and_roughly_balanced(self):
        self.assertEqual(t.half("channel:x"), t.half("channel:x"))
        s = sum(t.half(f"channel:{i}") == "S" for i in range(2000))
        self.assertTrue(900 < s < 1100)

    def test_whole_pipeline_on_synthetic_files(self):
        import contextlib, csv, gzip, io, json, tempfile
        from pathlib import Path
        from unittest import mock
        rng = random.Random(7)
        words = [f"{i}-{i + 1}" for i in range(140, 220)]
        acts, occ, audio = [], [], []
        for c in range(60):
            for s in range(15):
                name = f"[UC{c}]_[v{s % 3}]_{s:05d}_00000"
                t0 = 100.0 + s * 30
                clips = [{"start": t0 - 5 + 2 * k, "end": t0 - 3 + 2 * k, "class_id": (c + k) % 16,
                          "class_label": f"class {(c + k) % 16}" if (c + k) % 16 != 7 else "No dog"}
                         for k in range(6)]
                acts.append({"name": name, "start": t0, "end": t0 + 2, "clips": clips,
                             "video": f"[UC{c}]_[v{s % 3}].mp4"})
                audio.append(f"/x/{name}.wav")
                for k in range(8):
                    occ.append((rng.choice(words), f"{name}.wav", k * 0.25, k * 0.25 + 0.2))
        acts.append({"name": "abcdefghijk_00000_00001", "start": 1.0, "end": 2.0, "clips": [],
                     "video": "abcdefghijk.mp4"})
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "activity").mkdir()
            (root / "words").mkdir()
            (root / "activity/train_activity.jsonlines").write_text(
                "".join(json.dumps(a) + "\n" for a in acts))
            with gzip.open(root / "words/word_occurrences.csv.gz", "wt", newline="") as f:
                w = csv.writer(f)
                w.writerow(["word", "filename", "start_time", "end_time"])
                w.writerows(occ + [("1-2", "missing.wav", 0.0, 0.1)])
            (root / "words/train_audio.dat").write_text("\n".join(audio) + "\n")
            pins = {rel: t.sha256(root / rel) for rel in t.PINNED}
            with mock.patch.dict(t.PINNED, pins), mock.patch.object(t, "N_C1", 20), \
                    contextlib.redirect_stdout(io.StringIO()):
                t.main([str(root), str(root / "out.json"), "--permutations", "5"])
            out = json.loads((root / "out.json").read_text())
        self.assertEqual(out["counts"]["occurrences_without_activity_row"], 1)
        self.assertEqual(out["parse"]["sentences_by_kind"], {"channel": 900, "audioset": 1})
        self.assertEqual(out["parse"]["video_field_agrees"]["channel"], "900/900")
        self.assertEqual(len(out["primary_words"]), 35)
        self.assertEqual(out["primary"]["groups_s"] + out["primary"]["groups_e"], 60)
        self.assertEqual(len(out["controls"]), 7)
        self.assertLess(abs(out["primary"]["m_within_e"]), 0.1)  # no within-channel link built in

    def test_split_cfg_reproduces_the_primary_halves(self):
        names = [f"[UC{c}]_[v{v}]_{s:05d}_00000" for c in range(40) for v in range(2) for s in range(2)]
        names += ["Some_Dog_video3_00001_00000", "abcdefghijk_00000_00001"]
        d = {"names": names, "clip_s": np.zeros(1), "occ_sent": np.arange(len(names))}
        base = t.setup(d)
        cfg = ac.channel_split(d, base, t.SEED)
        self.assertEqual(cfg["sent_half"].tolist(), base["sent_half"].tolist())
        self.assertEqual(cfg["sent_grp"].tolist(), base["sent_grp"].tolist())
        self.assertEqual(cfg["sent_strat"].tolist(), base["sent_strat"].tolist())
        self.assertEqual((cfg["n_s"], cfg["n_e"], cfg["n_strata"]), (base["n_s"], base["n_e"], base["n_strata"]))
        self.assertEqual(cfg["occ_e"].tolist(), base["occ_e"].tolist())
        videos = ac.video_split(d, base, 1)
        s_rows = base["sent_half"] == "S"
        self.assertTrue((videos["sent_half"][~s_rows] == "").all())  # E and AudioSet never enter
        same = {}
        for n, h in zip(names, videos["sent_half"]):
            if h:
                self.assertEqual(same.setdefault(t.parse_group(n)[2], h), h)  # a video stays whole

    def test_concentration(self):
        cfg = {"occ_s": np.arange(4), "sent_grp": np.array([0, 0, 1, 2])}
        c = ac.concentration({"occ_sent": np.arange(4)}, cfg, "S")
        self.assertEqual(c["groups_with_words"], 3)
        self.assertEqual(c["effective_groups"], round(1 / (0.25 + 0.0625 + 0.0625), 1))

    def test_noise_filter_and_verdict(self):
        self.assertTrue(t.is_noisy("4-10-5"))
        self.assertFalse(t.is_noisy("4-5-6"))
        self.assertEqual(t.verdict(35, [0.03, 0.06], 0.6, [0.4, 0.9]), "supported within scope")
        self.assertEqual(t.verdict(35, [0.03, 0.06], 0.4, [0.3, 0.9]), "inconclusive")
        self.assertEqual(t.verdict(35, [0.0, 0.019], 0.6, None), "contradicted within scope")
        self.assertEqual(t.verdict(35, [0.0, 0.05], 0.3, [0.1, 0.24]), "contradicted within scope")
        self.assertEqual(t.verdict(19, [0.03, 0.06], 0.9, None), "inconclusive by support")


if __name__ == "__main__":
    unittest.main()
