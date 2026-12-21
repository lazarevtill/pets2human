"""Invented registry replies; no network and no animal data."""
import unittest

from experiments.source_search import DATACITE, HUB, PAGES, TYPES, datacite_pages, search


def doi(name, **attributes):
    return {"attributes": {"doi": name, "titles": [{"title": name}], **attributes}}


class SourceSearch(unittest.TestCase):
    def test_pages_are_followed_and_repeats_merged(self):
        calls = []

        def fetch(url):
            calls.append(url)
            if url == DATACITE + "?page=2":
                return {"data": [doi("10.1/B")], "links": {}, "meta": {"total": 2}}
            if "datacite" in url and url.endswith("cursor%5D=1") and "resource-type-id=dataset" in url:
                return {"data": [doi("10.1/A", rightsList=[{"rightsUri": "cc0"}])],
                        "links": {"next": DATACITE + "?page=2"}, "meta": {"total": 2}}
            if "datacite" in url:
                return {"data": [], "links": {}, "meta": {"total": 0}}
            return [{"id": "x/meows", "createdAt": "2025-01-01", "tags": ["license:mit", "audio"]}]

        result = search("cats", fetch)
        rows = {row["id"]: row for row in result["rows"]}
        self.assertEqual(set(rows), {"doi:10.1/a", "doi:10.1/b", "hf:x/meows"})
        self.assertEqual(rows["doi:10.1/a"]["license"], ["cc0"])
        self.assertEqual(rows["hf:x/meows"]["license"], ["mit"])
        self.assertEqual(len(rows["hf:x/meows"]["found_by"]), len(HUB["cats"]))
        self.assertEqual(result["counts"]["datacite:dataset"], {"total": 2})
        self.assertEqual(len(calls), len(TYPES) + 1 + len(HUB["cats"]))

    def test_foreign_repeated_and_endless_links_stop_the_walk(self):
        def walk(following):
            asked = []

            def fetch(url):
                asked.append(url)
                return {"data": [doi("10.1/A")], "links": {"next": following(len(asked))}}

            with self.assertRaises(ValueError):
                list(datacite_pages(DATACITE + "?page=0", fetch))
            return asked

        for link in ("https://evil.example/dois?page=1", "http://api.datacite.org/dois?page=1",
                     "https://api.datacite.org.evil.example/dois?page=1", "https://api.datacite.org/clients?page=1",
                     "https://user@evil.example/https://api.datacite.org/dois?page=1"):
            self.assertEqual(walk(lambda n: link), [DATACITE + "?page=0"])
        self.assertEqual(len(walk(lambda n: DATACITE + "?page=1")), 2)
        self.assertEqual(len(walk(lambda n: f"{DATACITE}?page={n}")), PAGES)


if __name__ == "__main__":
    unittest.main()
