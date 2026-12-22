"""Self-check of the decisive numbers by a second route: regex XML parsing and numpy.
Same agent as the analyst, so this is a self-check, not an independent replay.

    python experiments/kitten_arousal_cat_level_check/selfcheck.py XLSX
"""
import itertools, json, re, sys, zipfile
import numpy as np

z = zipfile.ZipFile(sys.argv[1])
ss = [re.sub(r"<[^>]+>", "", s) for s in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)]
wb = z.read("xl/workbook.xml").decode()
rels = {}
for m in re.finditer(r"<Relationship ([^>]+)/>", z.read("xl/_rels/workbook.xml.rels").decode()):
    a = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
    rels[a["Id"]] = a["Target"]
sheets = {}
for name, rid in re.findall(r'<sheet name="([^"]+)"[^>]*r:id="([^"]+)"', wb):
    xml = z.read("xl/" + rels[rid].replace("/xl/", "")).decode()
    rows = []
    for row in re.findall(r"<row[^>]*>(.*?)</row>", xml, re.S):
        cells = {}
        for ref, attrs, body in re.findall(r'<c r="([A-Z]+)\d+"([^>]*?)(?:/>|>(.*?)</c>)', row, re.S):
            v = re.search(r"<v>(.*?)</v>", body or "")
            if not v:
                continue
            val = ss[int(v.group(1))] if 't="s"' in attrs else v.group(1)
            cells[ord(ref[0]) - 65] = val
        rows.append(cells)
    sheets[name.lower()] = rows

gee = sheets["raw data_gee"]
data = [r for r in gee[1:] if 0 in r]
cat = np.array([r[0] for r in data]); sex = np.array([float(r[1]) for r in data])
high = np.array([float(r[3]) == 2 for r in data]); lat = np.array([min(float(r[5]), 1.0) for r in data])
cats = sorted(set(cat))
d = np.array([lat[(cat == c) & ~high].mean() - lat[(cat == c) & high].mean() for c in cats])
fem = np.array([sex[cat == c][0] == 2 for c in cats])
obs = d[fem].mean() - d[~fem].mean()
combos = np.array(list(itertools.combinations(range(17), 8)))
sf = d[combos].sum(1)
perm = sf / 8 - (d.sum() - sf) / 9
hits = int((np.abs(perm) >= abs(obs) - 1e-12).sum())
flips = np.array(list(itertools.product((1, -1), repeat=8)))
fd = (flips * d[fem]).mean(1)

ac = sheets["raw data_acoustic analysis"]
pairs = {}
for r in ac[1:]:
    if 0 in r and 2 in r:
        pairs.setdefault(r[0], {})[r[1]] = float(r[2])
s = np.array([v["low"] - v["high"] for v in pairs.values()])
cf = (np.array(list(itertools.product((1, -1), repeat=7))) * s).mean(1)

print(json.dumps({
    "rows": len(data), "oriented_inside_1s": int((lat < 1).sum()), "cats": len(cats), "female": int(fem.sum()),
    "D": obs, "exact_hits": hits, "labelings": len(combos), "p_two_sided": hits / len(combos),
    "female_mean": d[fem].mean(), "female_positive": int((d[fem] > 0).sum()),
    "female_signflip_p": float((fd >= d[fem].mean() - 1e-12).mean()),
    "male_mean": d[~fem].mean(),
    "caller_female_low_minus_high_sorted": sorted(np.round(s, 4).tolist()),
    "caller_signflip_p": float((cf >= s.mean() - 1e-12).mean()),
    "female_high_over_low_mean_ratio": lat[high & (sex == 2)].mean() / lat[~high & (sex == 2)].mean(),
}, indent=1))
