"""Do the 12 reserved S02 dogs make enough voiced sounds to compare what they do next with what follows a pant?

    python -m experiments.s02_movement_power METADATA.csv ANNOTATIONS.zip

Reads the sound labels of the five explored dogs only and subtracts them from the totals printed in the
data paper (Table 2, second layer). No label of a reserved dog is read and no movement is measured; the
power figures are simulated. Standard library only.
"""
import csv
import hashlib
import io
import json
import random
import sys
import zipfile
from collections import Counter
from pathlib import Path

SEED = 20261221
PINS = ("20cab75f0109f846555cb395f4b485fba70c33d3c006b492fc3dbdea8888546e",
        "01ba1940480263c3ebf11c692e59e68cbfa63c7b0f5469a0e616e51b7067cdb5")
PUBLISHED = {"Pant": (1294, 17), "Growl": (198, 10), "Bark/yelp": (48, 5), "Grunt": (163, 13), "Moan": (33, 5)}  # events, dogs
CONTRASTS = {"growl and bark": ("Growl", "Bark/yelp"), "all voiced": ("Growl", "Bark/yelp", "Grunt", "Moan")}
RESERVED, LEAST = 12, 4  # dogs; usable sounds of each kind a dog needs


def explored(meta, archive):
    """Events and dogs per sound type on the first four shuffled dates, as in T-11."""
    rows = list(csv.DictReader(io.StringIO(meta.decode("utf-8-sig")), delimiter=";"))
    days = sorted({r["Recording_date"] for r in rows})
    random.Random(SEED).shuffle(days)
    events, dogs = Counter(), {}
    with zipfile.ZipFile(io.BytesIO(archive)) as files:
        for r in (r for r in rows if r["Recording_date"] in days[:4]):
            name, = [n for n in files.namelist() if f"/SecondLayer/{Path(r['Audio_file']).stem}." in n and "__MACOSX" not in n]
            for row in csv.DictReader(io.StringIO(files.read(name).decode("utf-8-sig")), delimiter="\t"):
                events[row["text"].strip()] += 1
                dogs.setdefault(row["text"].strip(), set()).add(r["ID_dog"])
    return {k: (events[k], len(dogs.get(k, ()))) for k in PUBLISHED}


def signflip(values, weights):
    """Exact two-sided p: share of all sign patterns at least as far from zero as the data."""
    sums = [0.0]
    for v, w in zip(values, weights):
        sums = [s + sign * v * w for s in sums for sign in (1, -1)]
    return sum(abs(s) >= abs(sums[0]) - 1e-9 for s in sums) / len(sums)


def spread_out(rng, count, dogs, skew):
    shares = [rng.gammavariate(skew, 1) for _ in range(dogs)]
    return Counter(rng.choices(rng.sample(range(RESERVED), dogs), shares, k=count))


def study(rng, left, kinds, usable, skew, effect, between=.3):
    """One simulated study: number of dogs that can be scored, and the p value over dogs."""
    voiced = sum((spread_out(rng, *left[k], skew) for k in kinds), Counter())
    pants = spread_out(rng, *left["Pant"], 3)
    values, weights = [], []
    for dog in range(RESERVED):
        a, b = (sum(rng.random() < usable for _ in range(c[dog])) for c in (voiced, pants))
        if min(a, b) >= LEAST:
            noise = 1 / a + 1 / b
            values.append(rng.gauss(effect, between) + rng.gauss(0, noise ** .5))
            weights.append(1 / (noise + between ** 2))
    return len(values), signflip(values, weights)


def main(meta, archive, runs=400):
    meta, archive = Path(meta).read_bytes(), Path(archive).read_bytes()
    assert (hashlib.sha256(meta).hexdigest(), hashlib.sha256(archive).hexdigest()) == PINS, "other release"
    seen = explored(meta, archive)
    left = {k: (n - seen[k][0], d - seen[k][1]) for k, (n, d) in PUBLISHED.items()}
    out = {"explored_events_and_dogs": seen, "reserved_events_and_dogs": left, "power": []}
    for name, kinds in CONTRASTS.items():
        for usable in (.35, .5):
            for skew in (.5, 2):
                for effect in (0, .5):
                    done = [study(random.Random(f"{SEED}{name}{usable}{skew}{effect}{i}"), left, kinds, usable, skew, effect)
                            for i in range(runs)]
                    out["power"].append({"contrast": name, "usable_share": usable, "skew": skew, "true_difference_sd": effect,
                                         "median_dogs": sorted(n for n, _ in done)[runs // 2],
                                         "p_below_.05": sum(p < .05 for _, p in done) / runs,
                                         "p_below_.01": sum(p < .01 for _, p in done) / runs})
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:3])
