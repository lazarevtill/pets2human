"""How often does the frozen B01 rule give each verdict when the truth is known?

Usage: python -m experiments.b01_human_response_check.known_truth DIR SHARE SEED RUNS
Pairs each dog track with the human track of another dog's session, so no response is possible,
then plants a human sound 0.5 to 1.5 s after the given share of calls that start in silence.
"""

import random
import sys
from collections import Counter
from pathlib import Path

from experiments import b01_human_response as b01


def world(sessions, share, rng):
    others = sessions[:]
    while any(s["dog"] == o["dog"] for s, o in zip(sessions, others)):
        rng.shuffle(others)
    out = []
    for s, o in zip(sessions, others):
        n = min(s["n"], o["n"])
        inside = (1 << n) - 1
        dog, human = s["dog_bits"] & inside, o["human"] & inside
        starts = dog & ~b01.around(dog, -b01.QUIET, -1) & ~b01.around(human, -b01.QUIET, b01.GAP)
        for k in range(n - 40):
            if starts >> k & 1 and rng.random() < share:
                human |= 0b11111 << k + rng.randint(5, 15)
        out.append({**s, "n": n, "dog_bits": dog, "pant": s["pant"] & inside, "human": human})
    return out


def main(root, share, seed, runs):
    sessions, rng, verdicts = b01.load(root), random.Random(seed), Counter()
    for _ in range(runs):
        fake = world(sessions, share, rng)
        values, primary = b01.estimate(fake, draws=100)
        before, _ = b01.estimate(fake, draws=100, lead=b01.LEAD)
        verdicts[b01.verdict(primary, b01.contrast(values, before),
                             b01.omit_largest(values, b01.run(fake)))] += 1
    print(share, dict(sorted(verdicts.items())))


if __name__ == "__main__":
    main(Path(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
