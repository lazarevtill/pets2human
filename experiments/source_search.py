"""List public recording sets returned by a fixed set of registry searches.

    python -m experiments.source_search cats > hits.json

DataCite indexes Zenodo, Figshare, Dryad, OSF, Mendeley Data and most university archives.
Hugging Face is searched separately. Only public metadata is read; no recording is fetched.
Results change as registries grow, so each audit stores the list it screened.
"""
import datetime
import json
import sys
import time
import urllib.parse
import urllib.request

SOUND = "(vocalization* OR vocalisation* OR meow* OR purr* OR bark* OR growl* OR whine* OR pant* OR " \
        "acoustic* OR audio OR sound OR sounds OR recordings OR bioacoustic*)"
ANIMAL = {"cats": '(cat OR cats OR kitten* OR feline* OR "Felis catus")',
          "dogs": '(dog OR dogs OR puppy OR puppies OR canine* OR "Canis familiaris")'}
HUB = {"cats": ["cat sound", "cat audio", "meow", "purr", "feline", "kitten", "pet sound", "animal sound"],
       "dogs": ["dog sound", "dog audio", "bark", "growl", "canine", "puppy", "pet sound", "animal sound"]}
TYPES = ("dataset", "collection", "audiovisual", "sound")
DATACITE = "https://api.datacite.org/dois"
PAGES = 100  # per record type; 200 records each, far above any audit so far


def datacite_query(species):
    return f"titles.title:{ANIMAL[species]} AND (titles.title:{SOUND} OR descriptions.description:{SOUND})"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None  # urllib then raises HTTPError, so only the address that was checked is ever read


OPENER = urllib.request.build_opener(NoRedirect)


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "source-search"})
    with OPENER.open(request, timeout=60) as reply:
        return json.load(reply)


def datacite_row(item):
    a = item["attributes"]
    return {"id": "doi:" + a["doi"].lower(), "title": (a.get("titles") or [{}])[0].get("title"),
            "publisher": a.get("publisher"), "year": a.get("publicationYear"),
            "license": sorted({r.get("rightsUri") or r.get("rights") or "" for r in a.get("rightsList") or []}),
            "newer_version_or_parent": sorted(r["relatedIdentifier"].lower() for r in a.get("relatedIdentifiers") or []
                                              if r.get("relationType") in ("IsVersionOf", "IsPartOf")
                                              and r.get("relatedIdentifier"))}


def hub_row(item):
    tags = item.get("tags") or []
    return {"id": "hf:" + item["id"], "title": item["id"], "publisher": "Hugging Face",
            "year": (item.get("createdAt") or "")[:4], "newer_version_or_parent": [],
            "license": [t[8:] for t in tags if t.startswith("license:")]}


def merge(batches):
    """One row per id, remembering every query that found it."""
    rows = {}
    for query, items in batches:
        for item in items:
            rows.setdefault(item["id"], {**item, "found_by": []})["found_by"].append(query)
    return sorted(rows.values(), key=lambda r: r["id"])


def datacite_pages(url, fetch):
    """Follow DataCite's own next links only; a foreign link, a repeat or too many pages is an error."""
    seen = set()
    while url:
        if url.split("?")[0] != DATACITE:
            raise ValueError(f"next link leaves {DATACITE}: {url}")
        if url in seen or len(seen) == PAGES:
            raise ValueError(f"repeated page or more than {PAGES} pages: {url}")
        seen.add(url)
        page = fetch(url)
        yield page
        url = page.get("links", {}).get("next") if page["data"] else None


def search(species, fetch=get):
    batches, counts = [], {}
    for kind in TYPES:
        name = f"datacite:{kind}"
        url = DATACITE + "?" + urllib.parse.urlencode(
            {"query": datacite_query(species), "resource-type-id": kind, "page[size]": 200, "page[cursor]": 1})
        items = []
        for page in datacite_pages(url, fetch):
            items += [datacite_row(i) for i in page["data"]]
            time.sleep(0.2)
        counts[name] = {"total": page["meta"]["total"] if not items else len(items)}
        batches.append((name, items))
    for text in HUB[species]:
        name = f"hub:{text}"
        page = fetch("https://huggingface.co/api/datasets?" + urllib.parse.urlencode(
            {"search": text, "limit": 500, "full": "true"}))
        counts[name] = {"total": len(page)}
        batches.append((name, [hub_row(i) for i in page]))
    rows = merge(batches)
    return {"species": species, "date": datetime.date.today().isoformat(),
            "datacite_query": datacite_query(species), "counts": counts, "unique": len(rows), "rows": rows}


if __name__ == "__main__":
    json.dump(search(sys.argv[1]), sys.stdout, indent=1, ensure_ascii=False)
