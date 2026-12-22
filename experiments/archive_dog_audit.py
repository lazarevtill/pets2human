"""Can sound archives and citizen-science platforms carry a waiting dog test? (T-19 follow-up)

    python -I experiments/archive_dog_audit.py fetch SCRATCH     # public metadata, about 1 request per second
    python -I experiments/archive_dog_audit.py sample SCRATCH    # blind sheet for the re-mark, seed 20261222
    python -I experiments/archive_dog_audit.py summary SCRATCH > research/runs/2026-12-22-ext-dog-archive-audit.json

Only metadata is read; no sound file is fetched. SCRATCH holds the raw replies (raw/), the owner's Commons first look
(commons_keep.txt, one hashed key per kept file), the owner's marks (reading.csv: h, pass, situation, breed, distress,
reply) and, since the independent check, recorder_aliases.txt (one line of hashed recorder names per person). It is
private: it holds record IDs, recorder names and descriptions. The summary prints counts only.
The codebook is the one frozen in research/runs/2026-12-22-ext-dog-archive-audit.md (plan commit 6e565d6).
"""
import collections
import csv
import hashlib
import io
import json
import math
import pathlib
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

GBIF = "https://api.gbif.org/v1/occurrence/search"
BERLIN = "b7ec1bf8-819b-11e2-bad2-00145eb45e9a"
INAT_GBIF = "50c9509d-22c7-4a22-a47d-8c48425ef4a7"  # iNaturalist research-grade observations on GBIF
DOG_GBIF, DOG_INAT, DINGO_INAT = 6164210, 47144, 924041
INAT = "https://api.inaturalist.org/v1/observations"
COMMONS = "https://commons.wikimedia.org/w/api.php"
ARCHIVE_CSV = ("https://suche.tierstimmenarchiv.de/search/query.csv?"
               "species=Canis%20lupus%20f.%20familiaris&show_not_downloadable=on")  # the archive's own export
COMMONS_QUERIES = ["dog", "dogs", "barking", "bark", "puppy", "howling", '"Canis familiaris"',
                   '"Canis lupus familiaris"', "Hund", "perro", "chien"]
SEED, SHARE, MIN_DRAW = 20261222, 0.2, 20
FLOOR = 10

SITUATIONS = {
    "alone": "alone, left home, home alone, separation, owner left, owner away, crate, crated, locked in, locked up, "
             "allein, solo en casa, solo, sola, seul, seule, sozinho, sozinha, da solo, alleen",
    "kennel or shelter": "kennel, shelter, pound, rescue centre, rescue center, boarding, tierheim, zwinger, perrera, "
                         "refugio, chenil, refuge, canil, canile, asiel",
    "sound trigger": "siren, ambulance, fire truck, fire engine, police car, music, piano, singing, harmonica, bell, "
                     "bells, train, horn, sirene, sirena, musik, música, musique, campana, glocke",
    "stranger or passer-by": "stranger, strangers, visitor, doorbell, door bell, knock, mailman, postman, delivery, "
                             "passer, passing, passersby, jogger, cyclist, intruder, at me, at us, at the observer, "
                             "fremde, besucher, klingel, postbote, extraño, desconocido, cartero, visiteur, inconnu, "
                             "facteur, estranho, carteiro",
    "other dog": "another dog, other dog, other dogs, dog park, each other, anderen hund, andere hunde, otro perro, "
                 "otros perros, autre chien, autres chiens, outro cão, outro cachorro, altro cane, andere hond",
    "other animal": "cat, cats, squirrel, squirrels, bird, birds, deer, fox, coyote, coyotes, wolf, wolves, jackal, bear, "
                    "raccoon, possum, opossum, cow, cows, horse, horses, sheep, goat, monkey, monkeys, wildlife, katze, "
                    "fuchs, reh, gato, zorro, ciervo, chat, renard, gatto, volpe, kat, vos",
    "play": "play, playing, plays, toy, ball, fetch, tug, spiel, spielen, jugando, juego, joue, jouer, brincando, gioca",
    "food": "food, feeding, fed, dinner, breakfast, treat, treats, eating, bone, begging, futter, fressen, comida, "
            "nourriture, ração, cibo",
    "greeting": "greeting, greets, welcome, came home, comes home, owner returns, owner returned, begrüß*, saludo, "
                "saluda, accueil",
    "working": "hunting, hunt, hound pack, herding, sled, sledge, mushing, guard dog, guarding, police dog, "
               "livestock guardian, jagd, jagdhund, caza, chasse, caça, caccia",
}
DISTRESS = ("pain, injur*, hurt, wound*, bleed*, fight, fighting, attack, attacked, bite, bitten, kill, killed, dead, "
            "dying, sick, ill, vet, veterinary, surgery, beaten, beating, abuse, abused, trap, trapped, hit by, run over, "
            "scream, screaming, yelp, yelping, fireworks, firework, thunder, storm, fear, scared, frightened, terrified, "
            "panic, experiment*, schmerz*, verletz*, kampf*, beißen, versuch*, tierversuch*, feuerwerk*, gewitter, angst, "
            "dolor, herido, pelea, miedo, petardos, douleur, blessé, peur, dor, ferido, medo")
REPLY = ("answer, answered, answering, reply, replied, respond, responded, responding, response, react, reacted, "
         "reaction, antwort*, reagier*, responde, respondió, répond, réagit")
BREEDS = {
    "chihuahua": "chihuahua", "German shepherd": "german shepherd, schäferhund, pastor alemán, berger allemand",
    "husky": "husky", "malamute": "malamute", "labrador": "labrador", "golden retriever": "golden retriever",
    "beagle": "beagle", "basset": "basset", "bloodhound": "bloodhound", "coonhound": "coonhound",
    "foxhound": "foxhound", "pit bull": "pit bull, pitbull", "staffordshire": "staffordshire",
    "rottweiler": "rottweiler", "doberman": "doberman", "boxer": "boxer", "bulldog": "bulldog",
    "French bulldog": "french bulldog", "pug": "pug", "poodle": "poodle", "dachshund": "dachshund, dackel, teckel",
    "Jack Russell": "jack russell", "Yorkshire": "yorkshire, yorkie", "maltese": "maltese", "shih tzu": "shih tzu",
    "pomeranian": "pomeranian", "corgi": "corgi", "border collie": "border collie",
    "Australian shepherd": "australian shepherd", "shiba": "shiba", "akita": "akita", "samoyed": "samoyed",
    "Great Dane": "great dane", "mastiff": "mastiff", "Saint Bernard": "saint bernard", "Bernese": "bernese",
    "Newfoundland": "newfoundland", "greyhound": "greyhound", "galgo": "galgo", "whippet": "whippet",
    "basenji": "basenji", "schnauzer": "schnauzer", "cocker": "cocker", "pointer": "pointer",
    "weimaraner": "weimaraner", "vizsla": "vizsla", "dalmatian": "dalmatian", "chow chow": "chow chow",
    "sheltie": "sheltie, shetland", "cattle dog": "cattle dog, heeler", "malinois": "malinois", "kelpie": "kelpie",
    "podenco": "podenco", "kangal": "kangal", "Anatolian": "anatolian", "Great Pyrenees": "great pyrenees",
    "havanese": "havanese", "bichon": "bichon", "lhasa": "lhasa", "papillon": "papillon", "cavalier": "cavalier",
    "Boston terrier": "boston terrier", "bull terrier": "bull terrier", "westie": "westie", "airedale": "airedale",
    "labradoodle": "labradoodle", "goldendoodle": "goldendoodle", "cockapoo": "cockapoo", "laika": "laika",
}
# Nested names: the longer name wins, so "French bulldog" or "Staffordshire bull terrier" is one breed, not two.
NESTED = [("French bulldog", "bulldog"), ("staffordshire", "bull terrier"), ("pit bull", "bull terrier")]


def pattern(words):
    """Whole words or phrases, case-insensitive; an entry ending in * is a word prefix."""
    parts = []
    for w in (x.strip() for x in words.split(",")):
        parts.append(re.escape(w[:-1]) + r"\w*" if w.endswith("*") else re.escape(w))
    return re.compile(r"(?<!\w)(?:" + "|".join(parts) + r")(?!\w)", re.I)


SITUATION_RE = {k: pattern(v) for k, v in SITUATIONS.items()}
DISTRESS_RE, REPLY_RE = pattern(DISTRESS), pattern(REPLY)
BREED_RE = {k: pattern(v) for k, v in BREEDS.items()}


def mark(text):
    """Codebook marks for one record's own text."""
    situations = sorted(k for k, r in SITUATION_RE.items() if r.search(text))
    breeds = {k for k, r in BREED_RE.items() if r.search(text)}
    for longer, shorter in NESTED:
        if longer in breeds:
            breeds.discard(shorter)
    situation = situations[0] if len(situations) == 1 else ("ambiguous" if situations else "none")
    breed = next(iter(breeds)) if len(breeds) == 1 else ("two or more" if breeds else "none")
    return {"situation": situation, "situations": situations, "breed": breed,
            "distress": bool(DISTRESS_RE.search(text)), "reply": bool(REPLY_RE.search(text))}


def licence_label(name):
    """Short, comparable licence name: cc-by-nc 4.0 and CC_BY_NC_4_0 both become cc-by-nc."""
    n = (name or "").strip().lower().replace("_", "-")
    m = re.search(r"licenses/([a-z-]+)/", n)
    if m:
        return "cc-" + m.group(1)
    if "publicdomain/zero" in n or n.startswith("cc0"):
        return "cc0"
    if "publicdomain/mark" in n or n.startswith("pd") or "public domain" in n:
        return "public domain"
    m = re.match(r"(cc[ -]by(?:[ -]nc)?(?:[ -]sa|[ -]nd)?)", n)
    return m.group(1).replace(" ", "-") if m else (n or "none")


def is_open(label):
    """Plan S1: CC0, public domain mark or any CC BY licence (NC, SA and ND included) allows research analysis."""
    return label in ("cc0", "public domain") or label.startswith("cc-by")


# ---------- fetch ----------

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None  # only the address that was built here is ever read


OPENER = urllib.request.build_opener(NoRedirect)


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "pets2human-source-audit/1.0"})
    for attempt in range(10):
        try:
            with OPENER.open(request, timeout=60) as reply:
                body = reply.read()
            time.sleep(1.0)
            return body
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 9:
                raise
            time.sleep(int(e.headers.get("Retry-After") or 60))


def fetch_gbif(params, save):
    rows, offset = [], 0
    while True:
        body = get(GBIF + "?" + urllib.parse.urlencode({**params, "limit": 300, "offset": offset}))
        save(body)
        page = json.loads(body)
        rows += page["results"]
        offset += len(page["results"])
        if page["endOfRecords"] or not page["results"]:
            return rows, page["count"]


def fetch_inat(save, taxa=None):
    rows, above = [], 0
    taxa = taxa or {"taxon_id": DOG_INAT, "without_taxon_id": DINGO_INAT}
    while True:
        body = get(INAT + "?" + urllib.parse.urlencode(
            {**taxa, "sounds": "true", "created_d2": "2026-12-22",
             "per_page": 200, "order_by": "id", "order": "asc", "id_above": above}))
        save(body)
        page = json.loads(body)
        if not page["results"]:
            return rows, page["total_results"]
        rows += page["results"]
        above = page["results"][-1]["id"]


def fetch_commons(save):
    titles = collections.OrderedDict()
    for q in COMMONS_QUERIES:
        offset = 0
        while offset is not None:
            url = COMMONS + "?" + urllib.parse.urlencode(
                {"action": "query", "list": "search", "srnamespace": 6, "srsearch": "filetype:audio " + q,
                 "srlimit": 500, "sroffset": offset, "format": "json"})
            for wait in [15] * 40 + [0]:  # the search cluster often answers "too busy"; a later retry passes
                page = json.loads(body := get(url))
                if "query" in page or not wait:
                    break
                time.sleep(wait)
            save(body)
            for hit in page["query"]["search"]:
                titles.setdefault(hit["title"], []).append(q)
            offset = page.get("continue", {}).get("sroffset")
    infos = []
    names = list(titles)
    for i in range(0, len(names), 50):
        body = get(COMMONS + "?" + urllib.parse.urlencode(
            {"action": "query", "titles": "|".join(names[i:i + 50]), "prop": "imageinfo|categories",
             "iiprop": "extmetadata|mime|url|user|timestamp", "cllimit": "max", "format": "json"}))
        save(body)
        infos += json.loads(body)["query"]["pages"].values()
    return infos, {t: q for t, q in titles.items()}


def strip_html(text):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", text or "")).strip()


def gbif_record(r, platform):
    sounds = [m for m in r.get("media", []) if m.get("type") == "Sound"]
    text = [str(r[k]) for k in ("occurrenceRemarks", "behavior", "fieldNotes", "eventRemarks", "habitat",
                                "dynamicProperties") if r.get(k)]
    text += [strip_html(m.get(k)) for m in sounds for k in ("title", "description") if m.get(k)]
    return {"platform": platform, "key": f"gbif:{r['key']}", "catalog": str(r.get("catalogNumber") or ""),
            "dataset": r.get("datasetKey"), "recorder": r.get("recordedBy") or "", "date": r.get("eventDate") or "",
            "name": r.get("scientificName") or "", "sound": any(m.get("identifier") for m in sounds),
            "file_licences": sorted({m.get("license") or "" for m in sounds}), "record_licence": r.get("license") or "",
            "text": " | ".join(text)}


def inat_record(o):
    text = [strip_html(o.get("description"))] + [f"{f.get('name')}: {f.get('value')}" for f in o.get("ofvs") or []]
    text += o.get("tags") or []
    sounds = o.get("sounds") or []
    return {"platform": "iNaturalist", "key": f"inat:{o['id']}", "catalog": str(o["id"]), "dataset": "",
            "recorder": str((o.get("user") or {}).get("id") or ""), "date": o.get("observed_on") or "",
            "name": (o.get("taxon") or {}).get("name") or "", "sound": any(s.get("file_url") for s in sounds),
            "file_licences": sorted({s.get("license_code") or "" for s in sounds}),
            "record_licence": o.get("license_code") or "", "text": " | ".join(t for t in text if t)}


def commons_record(p):
    info = (p.get("imageinfo") or [{}])[0]
    meta = {k: strip_html(str(v.get("value"))) for k, v in (info.get("extmetadata") or {}).items()}
    text = [p.get("title", "")[5:], meta.get("ImageDescription"), meta.get("Credit"), meta.get("Categories")]
    return {"platform": "Commons", "key": f"commons:{p.get('pageid')}", "catalog": "", "dataset": "",
            "recorder": meta.get("Artist") or info.get("user") or "",
            "date": meta.get("DateTimeOriginal") or meta.get("DateTime") or "", "name": "",
            "sound": str(info.get("mime", "")).startswith(("audio", "application/ogg")),
            "file_licences": [meta.get("LicenseShortName") or ""], "record_licence": "", "mime": info.get("mime"),
            "text": " | ".join(t for t in text if t)}


def fetch(scratch):
    """Save every reply unchanged; all parsing happens later in load()."""
    raw = pathlib.Path(scratch) / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    steps = {"archive": lambda save: save(get(ARCHIVE_CSV)),
             "berlin": lambda save: fetch_gbif({"datasetKey": BERLIN, "taxonKey": DOG_GBIF}, save),
             "gbifsound": lambda save: fetch_gbif({"taxonKey": DOG_GBIF, "mediaType": "Sound"}, save),
             "inat": fetch_inat, "commons": fetch_commons,
             # added after the independent check: publishes the one extra request behind the 27 dropped GBIF copies
             "dingo": lambda save: fetch_inat(save, {"taxon_id": DINGO_INAT})}
    for tag, step in steps.items():  # a finished source is never fetched again, so a retry keeps one snapshot
        if (raw / f"{tag}.done").exists():
            continue
        for old in raw.glob(f"{tag}-*"):
            old.unlink()
        counter = iter(range(10**6))
        step(lambda body: (raw / f"{tag}-{next(counter):04d}.{'csv' if tag == 'archive' else 'json'}").write_bytes(body))
        (raw / f"{tag}.done").touch()
    print(json.dumps(digests(scratch), indent=1))


def digests(scratch):
    files = sorted(p for p in (pathlib.Path(scratch) / "raw").iterdir() if p.suffix != ".done")
    each = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    return {"replies": len(each), "archive_csv_sha256": each.get("archive-0000.csv"),
            "all_replies_sha256": hashlib.sha256("".join(f"{k} {v}\n" for k, v in each.items()).encode()).hexdigest()}


# ---------- load: first look, duplicates and needs ----------

def hkey(key):
    return hashlib.sha256(key.encode()).hexdigest()[:16]


def s1_marks(r, archive):
    """(strict, licence basis) for one record, following the frozen plan. Only the sound file's own licence counts."""
    files = [licence_label(x) for x in r["file_licences"] if x]
    if r["platform"] == "Berlin":
        site = archive.get(r["catalog"])
        if not site or not files:
            return ("unknown", "unknown") if files else ("not met", "not met")
        same = {licence_label(site["usage_permission"])} == set(files) and site["usage_permission"]
        return ("met", "met") if same and all(map(is_open, files)) else ("unknown", "unknown")
    m = "met" if any(map(is_open, files)) else "not met"
    return m, m  # the plan reads licence basis "as strict": a record licence never stands in for the file's


def merge_recorders(records, lines):
    """Owner's private list: each line holds the hashed names one person uses; all count as the first."""
    first = {h: line.split()[0] for line in lines if line.strip() for h in line.split()}
    merged = 0
    for r in records:
        if hkey(r["recorder"]) in first:
            r["recorder"], merged = first[hkey(r["recorder"])], merged + 1
    return merged


def load(scratch, archive_text=False):
    scratch = pathlib.Path(scratch)
    raw = scratch / "raw"
    pages = lambda tag: [json.loads(p.read_bytes()) for p in sorted(raw.glob(f"{tag}-*.json"))]
    text = (raw / "archive-0000.csv").read_bytes().decode("latin-1")  # the export is ISO-8859-1
    archive = {a["unique_identifier"]: a for a in csv.DictReader(io.StringIO(text), delimiter=";")}
    log = collections.Counter()
    berlin = [gbif_record(r, "Berlin") for p in pages("berlin") for r in p["results"]]
    inat = [inat_record(o) for p in pages("inat") for o in p["results"]]
    gsound = [r for p in pages("gbifsound") for r in p["results"]]
    commons = [commons_record(pg) for p in pages("commons") if "pages" in p.get("query", {})
               for pg in p["query"]["pages"].values()]
    log.update({"archive export rows": len(archive), "Berlin GBIF records": len(berlin),
                "Berlin GBIF records with sound": sum(r["sound"] for r in berlin),
                "Berlin with sound matched to the archive export": sum(r["sound"] and r["catalog"] in archive
                                                                       for r in berlin),
                "GBIF sound records": len(gsound), "iNaturalist observations": len(inat),
                "Commons files found by the queries": len(commons)})
    inat_ids = {r["catalog"] for r in inat}
    dingo_ids = {str(o["id"]) for p in pages("dingo") for o in p["results"]}
    if dingo_ids:
        log["iNaturalist dingo observations with sound"] = len(dingo_ids)
    other = []
    for r in gsound:
        if r.get("datasetKey") == BERLIN:
            log["GBIF sound: Berlin, already counted"] += 1
        elif r.get("datasetKey") == INAT_GBIF:  # on 2026-12-22 every unmatched copy was an iNaturalist dingo
            c = str(r.get("catalogNumber"))
            log["GBIF sound: copy of a kept iNaturalist observation" if c in inat_ids else
                "GBIF sound: copy of an iNaturalist dingo observation" if c in dingo_ids else
                "GBIF sound: copy of an iNaturalist observation outside the query"] += 1
        else:
            other.append(gbif_record(r, "GBIF other"))
    for r in berlin if archive_text else []:  # exploratory: the plan reads the archive's own export for terms only
        a = archive.get(r["catalog"]) or {}
        r["text"] = " | ".join(t for t in [r["text"]] + [a.get(k, "") for k in ("description", "description_en",
                                                                                 "notes", "sound_type")] if t)
    keep_file = scratch / "commons_keep.txt"
    keep = set(keep_file.read_text().split()) if keep_file.exists() else None
    kept_commons = []
    for r in commons:
        if keep is None or hkey(r["key"]) not in keep:
            log["Commons: not a domestic dog sound (owner's first look)"] += 1
        elif re.search(r"inaturalist", r["text"], re.I):
            log["Commons: copy of an iNaturalist file"] += 1
        elif re.search(r"tierstimmenarchiv|naturkunde", r["text"], re.I):
            log["Commons: copy of a Berlin archive file"] += 1
        else:
            kept_commons.append(r)
    alias_file = scratch / "recorder_aliases.txt"
    if alias_file.exists():
        log["records whose recorder name was merged with another name of the same person"] = merge_recorders(
            berlin + other + inat + kept_commons, alias_file.read_text().splitlines())
    records = []
    for r in berlin + other + inat + kept_commons:
        if re.search(r"dingo|hallstromi", r["name"], re.I):
            log["dropped: dingo or New Guinea singing dog"] += 1
            continue
        if not r["sound"]:
            log[f"dropped: {r['platform']} without a sound file"] += 1
            continue
        strict, basis = s1_marks(r, archive)
        records.append({**r, **mark(r["text"]), "h": hkey(r["key"]), "S1 strict": strict, "S1 licence basis": basis,
                        "S3": bool(r["recorder"] and r["date"]), "licence": ", ".join(
                            sorted({licence_label(x) for x in r["file_licences"] if x}) or ["none"])})
    return records, dict(log), keep is not None


# ---------- blind sample ----------

def draw(records):
    pool = sorted((r for r in records if r["text"].strip()), key=lambda r: (r["platform"], r["h"]))
    n = max(MIN_DRAW, math.ceil(SHARE * len(pool)))
    return random.Random(SEED).sample(pool, min(n, len(pool))), len(pool)


def sample(scratch):
    records, _, _ = load(scratch)
    drawn, pool = draw(records)
    with open(pathlib.Path(scratch) / "blind_sheet.tsv", "w", encoding="utf-8") as f:
        f.write("h\tplatform\ttext\n")
        for r in drawn:
            f.write(f"{r['h']}\t{r['platform']}\t{r['text'].replace(chr(9), ' ').replace(chr(10), ' ')}\n")
    print(f"drew {len(drawn)} of {pool} text-bearing records; marks are not on the sheet")


# ---------- summary ----------

def kappa(pairs):
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in ca) / n / n
    return None if pe == 1 else round((po - pe) / (1 - pe), 3)


def agreement(records, reading):
    by_h = {r["h"]: r for r in records}
    rows = [(by_h[x["h"]], x) for x in reading if x["pass"] == "sample" and x["h"] in by_h]
    out = {"records": len(rows)}
    for field in ("situation", "breed", "distress", "reply"):
        pairs = [(str(r[field]), x[field]) for r, x in rows]
        out[field] = {"agree": sum(a == b for a, b in pairs), "of": len(pairs),
                      "rule coded, reading none": sum(a not in ("none", "False") and b in ("none", "False")
                                                      for a, b in pairs),
                      "rule none, reading coded": sum(a in ("none", "False") and b not in ("none", "False")
                                                      for a, b in pairs),
                      "both coded, different": sum(a != b and "none" not in (a, b) and "False" not in (a, b)
                                                   for a, b in pairs)}
        coded = [(a, b) for a, b in pairs if b not in ("none", "False", "ambiguous", "two or more")]
        out[field]["rule recall of reading's codes"] = round(sum(a == b for a, b in coded) / len(coded), 3) \
            if coded else None
    out["situation"]["kappa"] = kappa([(str(r["situation"]), x["situation"]) for r, x in rows])
    return out


def floors(records, reading_of, reading, count_ambiguous=False, use_distress=False):
    """Recorders per situation and per breed among eligible records; reading marks replace rule marks if given."""
    sit, breed, plays, replies = collections.defaultdict(set), collections.defaultdict(set), set(), 0
    for r in records:
        x = reading.get(r["h"], r)
        if r[reading_of] != "met" or not r["S3"] or (str(x["distress"]) == "True" and not use_distress):
            continue
        for s in (x["situations"] if count_ambiguous and "situations" in x else [x["situation"]]):
            if s not in ("none", "ambiguous"):
                sit[s].add(r["recorder"])
        if x["breed"] not in ("none", "two or more"):
            breed[x["breed"]].add(r["recorder"])
        plays |= {r["recorder"]} if x["situation"] == "play" else set()
        replies += str(x["reply"]) == "True"
    return ({k: len(v) for k, v in sorted(sit.items())}, {k: len(v) for k, v in sorted(breed.items())},
            len(plays), replies)


def verdicts(records, reading_of, reading, **kw):
    """could / unknown / cannot per test; unknown = passes only if records with S1 'unknown' were usable."""
    loose = [{**r, reading_of: "met" if r[reading_of] == "unknown" else r[reading_of]} for r in records]
    (sit, breeds, _, _), (sit_maybe, breeds_maybe, _, _) = (floors(records, reading_of, reading, **kw),
                                                           floors(loose, reading_of, reading, **kw))
    two = lambda counts: sum(v >= FLOOR for v in counts.values()) >= 2  # G2's size match is checked by hand if met
    tri = lambda ok, ok_maybe: "could" if ok else ("unknown" if ok_maybe else "cannot")
    return {"G1": "cannot", "G3": "cannot", "G4": "cannot",  # no time-aligned annotations or coded listener behaviour
            "H1 floor": tri(two(sit), two(sit_maybe)), "G2 and size-matched breeds": tri(two(breeds), two(breeds_maybe))}


def describe(rs, reading):
    per_rec = collections.Counter(collections.Counter(r["recorder"] for r in rs).values())
    sit, breeds, plays, replies = floors(rs, "S1 strict", {})
    d = {"records": len(rs), "recorders": len({r["recorder"] for r in rs}),
         "records with text": sum(bool(r["text"].strip()) for r in rs),
         "records per recorder": {str(k): per_rec[k] for k in sorted(per_rec)},
         "licences": dict(collections.Counter(r["licence"] for r in rs).most_common()),
         "S1": dict(collections.Counter(r["S1 strict"] for r in rs)),
         "S1 licence basis same as strict": all(r["S1 strict"] == r["S1 licence basis"] for r in rs),
         "S3 met": sum(r["S3"] for r in rs), "distress flagged": sum(r["distress"] for r in rs),
         "reply mentioned": sum(r["reply"] for r in rs),
         "situation records, all kept (rules)": dict(collections.Counter(r["situation"] for r in rs).most_common()),
         "eligible records": sum(r["S1 strict"] == "met" and r["S3"] and not r["distress"] for r in rs),
         "eligible if S1 unknown were met": sum(r["S1 strict"] != "not met" and r["S3"] and not r["distress"]
                                                for r in rs),
         "eligible recorders": len({r["recorder"] for r in rs if r["S1 strict"] == "met" and r["S3"] and not r["distress"]}),
         "eligible recorders with text": len({r["recorder"] for r in rs if r["S1 strict"] == "met" and r["S3"]
                                              and not r["distress"] and r["text"].strip()}),
         "recorders per situation (rules)": sit, "recorders per breed (rules)": breeds,
         "exploratory: recorders per situation, any licence (rules)": floors(
             [{**r, "S1 strict": "met"} for r in rs], "S1 strict", {})[0],
         "play recorders (rules)": plays, "reply records (rules)": replies,
         "verdicts (rules)": verdicts(rs, "S1 strict", {})}
    if reading:
        d["recorders per situation (owner's reading where read)"] = floors(rs, "S1 strict", reading)[0]
        d["recorders per breed (owner's reading where read)"] = floors(rs, "S1 strict", reading)[1]
        d["verdicts (owner's reading where read)"] = verdicts(rs, "S1 strict", reading)
    # the reading gave one situation per record, so (a) can only move records that were not read
    d["robustness: ambiguous counted for each match"] = verdicts(rs, "S1 strict", reading, count_ambiguous=True)
    d["robustness: recorders per situation, ambiguous counted for each match (rules)"] = floors(
        rs, "S1 strict", {}, count_ambiguous=True)[0]
    d["robustness: distress-flagged included"] = verdicts(rs, "S1 strict", reading, use_distress=True)
    return d


def summary(scratch):
    scratch = pathlib.Path(scratch)
    records, log, commons_read = load(scratch)
    if not commons_read:
        sys.exit("commons_keep.txt is missing: the owner's first look on Commons comes first")
    path = scratch / "reading.csv"
    reading_rows = list(csv.DictReader(path.open(encoding="utf-8"))) if path.exists() else []
    reading = {x["h"]: x for x in reading_rows}
    platforms = ("Berlin", "GBIF other", "iNaturalist", "Commons")
    out = {"plan_commit": "6e565d6", "inputs": digests(scratch), "first_look": log,
           "subsets": {**{p: describe([r for r in records if r["platform"] == p], reading) for p in platforms},
                       "union": describe(records, reading)}}
    drawn, pool = draw(records)
    out["blind check"] = {"text-bearing records": pool, "drawn": len(drawn), "seed": SEED,
                          "agreement": agreement(records, reading_rows) if reading_rows else None,
                          "records read in full outside the draw": sum(x["pass"] == "full" for x in reading_rows)}
    read = {x["h"] for x in reading_rows}
    for p in ("iNaturalist", "Commons", "GBIF other"):
        rs = [r for r in records if r["platform"] == p and r["text"].strip()]
        ok = [r for r in rs if r["S1 strict"] == "met" and r["S3"]]
        out["blind check"][f"coverage, {p}"] = {
            "records with text, open licence, recorder and date": len(ok), "of these read": sum(r["h"] in read for r in ok),
            "of these with a distress flag (rules)": sum(r["distress"] for r in ok),
            "of these flagged and read": sum(r["distress"] and r["h"] in read for r in ok),
            "read records without open licence, recorder or date": sum(r["h"] in read for r in rs) - sum(
                r["h"] in read for r in ok)}
    extra, _, _ = load(scratch, archive_text=True)
    out["exploratory: Berlin text from the archive's own export"] = {
        "Berlin": describe([r for r in extra if r["platform"] == "Berlin"], reading), "union": describe(extra, reading)}
    json.dump(out, sys.stdout, indent=1, ensure_ascii=False)
    print()


if __name__ == "__main__":
    {"fetch": fetch, "sample": sample, "summary": summary}[sys.argv[1]](*sys.argv[2:])
