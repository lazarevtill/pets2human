"""Synthetic check of the B01 test: how often is a rival explanation, or a planted dog reply,
called an effect, and how many dogs would be enough? No recording is read.

    python -m experiments.b01_vocal_contingency_simulation 1200
"""

import json
import os
import sys
from multiprocessing import Pool

from experiments.b01_vocal_contingency import DEAD, END, SEED, bouts, flip_test, np, table

# Seconds, human and dog label counts of the 12 reserved dogs' sessions
# (published counts, no timing); event structure is calibrated on the explored dogs only.
SESSIONS = [[(110, 20, 33), (507, 44, 119)], [(34, 0, 13), (178, 14, 35), (594, 43, 106)],
            [(209, 12, 107), (222, 37, 67)], [(116, 23, 44), (144, 5, 25), (139, 8, 29)],
            [(135, 6, 24), (156, 18, 21)], [(438, 21, 14)], [(199, 15, 47), (166, 4, 36)],
            [(148, 16, 28), (203, 1, 22)], [(390, 16, 271)], [(143, 8, 50), (235, 8, 95)],
            [(250, 5, 50)], [(251, 4, 78)]]
BOTH = {"human_mood": 0.7, "dog_mood": 0.7}
NULLS = {
    "independent": {}, "shared_excitement_10s": {**BOTH, "tau": 10},
    "shared_excitement_20s_strong": {"human_mood": 1.2, "dog_mood": 1.2, "tau": 20},
    "human_talks_when_dog_is_idle_20s": {"human_mood": 0.7, "dog_mood": -0.7, "tau": 20},
    "human_answers_dog": {"human_reply": 3}, "human_speaks_as_dog_falls_quiet": {"prompt": 3},
    "masked_and_cut_dog_bouts": {"mask": 0.6},
    "all_of_these": {**BOTH, "tau": 20, "human_reply": 2, "prompt": 2, "mask": 0.6}}
BEYOND = {"shared_excitement_5s": {**BOTH, "tau": 5}, "shared_play_events": {"events": 0.08}}
EFFECTS = {f"dog_rate_x{r}": {"dog_reply": r, "human_mood": .5, "dog_mood": .5, "spread": .2}
           for r in (0.2, 0.33, 0.5, 1.5, 2, 3, 4)}


def play(n, rng, scale, human_mood=0, dog_mood=0, tau=20, human_reply=1, dog_reply=1, spread=0,
         prompt=1, mask=0, events=0):
    """n replicates of every session in 0.05 s steps: two alternating silent/sounding partners.

    Onset hazard depends on own time since last offset (measured on explored dogs), on a slow
    mood process, and on planted replies. mask: chance that a dog bout starting under the voice
    is labelled only from the voice offset, or that a running one is cut in two by the voice.
    """
    size, step = (n, len(scale[0])), 0.05
    owner = np.repeat(np.arange(len(SESSIONS)), [len(d) for d in SESSIONS])
    seconds = np.array([s[0] for d in SESSIONS for s in d], float)
    dog_reply = np.exp(np.log(dog_reply) + spread * rng.standard_normal((n, len(SESSIONS))))[:, owner]
    age, rate = [np.array(a) for a in ((0, .5, 1, 2, 4, 8, 16), (0, .448, .294, .188, .151, .091, .089))]
    dog_age, dog_rate = [np.array(a) for a in ((0, .5, 1, 2, 4), (0, .75, .5, .3, .2))]
    mood, shared = rng.standard_normal(size), np.full(size, -9.0)
    quiet = [rng.exponential(2, size) + 0.5 for _ in "hd"]
    until, on = [np.zeros(size) for _ in "hd"], [np.zeros(size, bool) for _ in "hd"]
    hidden, heard, log = np.zeros(size, bool), np.full(size, -9.0), []

    def note(k, who, edge, where):
        log.append((k, who, edge, *np.nonzero(where & (seconds > k * step))))

    for k in range(int(seconds.max() / step)):
        t, keep = k * step, np.exp(-step / tau)
        mood = keep * mood + np.sqrt(1 - keep ** 2) * rng.standard_normal(size)
        shared = np.where(rng.random(size) < events * step, t, shared)
        burst = np.where((t - shared >= 0.2) & (t - shared < 1.2), 15.0, 1.0)
        stop = [o & (t >= u) for o, u in zip(on, until)]
        note(k, 0, 1, stop[0])
        note(k, 1, 0, stop[0] & hidden & on[1] & ~stop[1])
        note(k, 1, 1, stop[1] & ~hidden)
        hidden &= ~stop[0] & ~stop[1]
        on = [o & ~s for o, s in zip(on, stop)]
        quiet = [np.where(s, 0, q + step * ~o) for s, q, o in zip(stop, quiet, on)]
        within = lambda x: (x > DEAD) & (x <= END)
        h = (rate[np.searchsorted(age, quiet[0], side="right") - 1] * scale[0] * burst
             * np.exp(human_mood * mood) * np.where(within(t - heard), human_reply, 1)
             * np.where(~on[1] & (quiet[1] > 0.5) & (quiet[1] <= 2.5), prompt, 1))
        d = (dog_rate[np.searchsorted(dog_age, quiet[1], side="right") - 1] * scale[1] * burst
             * np.exp(dog_mood * mood) * np.where(~on[0] & within(quiet[0]), dog_reply, 1))
        new = [~o & (rng.random(size) < x * step) for o, x in zip(on, (h, d))]
        cover = rng.random(size) < mask
        note(k, 0, 0, new[0])
        note(k, 1, 1, new[0] & on[1] & ~hidden & cover)
        hidden |= (new[0] | on[0] & new[1]) & (on[1] | new[1]) & cover
        note(k, 1, 0, new[1] & ~hidden)
        heard = np.where(new[1], t, heard)
        length = [np.clip(np.exp(m + s * rng.standard_normal(size)), 0.1, 40)
                  for m, s in ((-.36, 1.14), (1.01, 1.41))]
        until = [np.where(a, t + b, u) for a, b, u in zip(new, length, until)]
        on = [o | a for o, a in zip(on, new)]
    edges = [[[[[], []], [[], []]] for _ in seconds] for _ in range(n)]
    for k, who, edge, rep, ses in log:
        for r, s in zip(rep, ses):
            edges[r][s][who][edge].append((k + rng.random()) * step)
    pair = lambda e, end: bouts((a, max(a, b)) for a, b in zip(e[0], e[1] + [end]))
    made = [[(pair(s[0], end), pair(s[1], end), end) for s, end in zip(e, seconds)] for e in edges]
    return [[[m[j] for j in np.nonzero(owner == i)[0]] for i in range(len(SESSIONS))] for m in made]


def simulate(task):
    """Share of synthetic studies called an effect, with bout counts matched to the real sessions."""
    name, options, studies, index = task
    rng = np.random.default_rng([SEED, index])
    want = np.array([(max(s[1], .3), max(.41 * s[2], 2)) for d in SESSIONS for s in d]).T
    scale = np.ones_like(want)
    for _ in range(4):
        made = [[s for d in study for s in d] for study in play(30, rng, scale, **options)]
        got = np.array([[(len(s[0]), len(s[1])) for s in study] for study in made]).mean(0).T
        scale *= np.clip(want / np.maximum(got, .2), 1 / 3, 3)
    rows = np.array([table(study) for done in range(0, studies, 300)
                     for study in play(min(300, studies - done), rng, scale, **options)])
    out = {"mean_usable_cues": round(float(rows[..., 4].sum(1).mean()), 1)}
    for copies in (1, 2, 4, 6) if name in ("independent", "dog_rate_x0.5", "dog_rate_x2") else (1,):
        many = rows[:studies // copies * copies].reshape(-1, copies * len(SESSIONS), 5)
        tests = [flip_test(r) for r in many]
        p = np.array([t["p"] for t in tests])
        out[f"{copies * len(SESSIONS)}_dogs"] = {
            "called_at_0.05": round(float((p < .05).mean()), 3),
            "called_at_0.01": round(float((p < .01).mean()), 3),
            "median_ratio": round(float(np.median([t["ratio"] or 1 for t in tests])), 2)}
    return name, out


if __name__ == "__main__":
    studies, every = int(sys.argv[1]), {**NULLS, **BEYOND, **EFFECTS}
    with Pool(min(4, os.cpu_count() or 1)) as pool:
        tasks = [(k, v, studies, i) for i, (k, v) in enumerate(every.items())]
        print(json.dumps(dict(pool.imap(simulate, tasks)), indent=1))
