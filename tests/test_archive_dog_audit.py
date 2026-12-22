"""Invented records only; no network and no animal data."""
import unittest

from experiments import archive_dog_audit as a


def record(recorder, situation, s1="met", breed="none", distress=False):
    return {"platform": "iNaturalist", "recorder": recorder, "S3": True, "distress": distress, "h": recorder,
            "S1 strict": s1, "S1 licence basis": s1, "situation": situation, "situations": [situation],
            "breed": breed, "reply": False}


class Codebook(unittest.TestCase):
    def test_whole_words_stems_and_ambiguity(self):
        self.assertEqual(a.mark("barking at the cat next door")["situation"], "other animal")
        self.assertEqual(a.mark("a category of cattle dog sounds")["situation"], "none")
        self.assertEqual(a.mark("left alone; howling at a siren")["situation"], "ambiguous")
        self.assertEqual(a.mark("howling")["situation"], "none")  # a call type is not a situation
        self.assertTrue(a.mark("the dog was injured")["distress"])
        self.assertFalse(a.mark("a hurtful remark")["distress"])
        self.assertTrue(a.mark("the neighbour's dog answered")["reply"])

    def test_breeds_named_in_full(self):
        self.assertEqual(a.mark("my French bulldog")["breed"], "French bulldog")
        self.assertEqual(a.mark("Staffordshire bull terrier")["breed"], "staffordshire")
        self.assertEqual(a.mark("a husky and a beagle")["breed"], "two or more")
        self.assertEqual(a.mark("a hound mix")["breed"], "none")


class Terms(unittest.TestCase):
    def test_labels(self):
        self.assertEqual(a.licence_label("http://creativecommons.org/licenses/by-nc-sa/4.0/"), "cc-by-nc-sa")
        self.assertEqual(a.licence_label("CC BY-NC-SA, no commercial use"), "cc-by-nc-sa")
        self.assertEqual(a.licence_label("CC_BY_4_0"), "cc-by")
        self.assertTrue(a.is_open(a.licence_label("cc0")))
        self.assertFalse(a.is_open(a.licence_label("")))

    def test_berlin_conflict_stays_unknown(self):
        berlin = {"platform": "Berlin", "catalog": "X", "file_licences": ["http://creativecommons.org/licenses/by-nc-sa/4.0/"]}
        self.assertEqual(a.s1_marks(berlin, {"X": {"usage_permission": ""}}), ("unknown", "unknown"))
        self.assertEqual(a.s1_marks(berlin, {"X": {"usage_permission": "CC BY-SA"}}), ("unknown", "unknown"))
        self.assertEqual(a.s1_marks(berlin, {"X": {"usage_permission": "CC BY-NC-SA, no commercial use"}}),
                         ("met", "met"))

    def test_only_the_file_licence_counts(self):
        gbif = {"platform": "GBIF other", "file_licences": [], "record_licence": "CC_BY_4_0"}
        self.assertEqual(a.s1_marks(gbif, {}), ("not met", "not met"))
        inat = {"platform": "iNaturalist", "file_licences": [""], "record_licence": "cc-by"}
        self.assertEqual(a.s1_marks(inat, {}), ("not met", "not met"))


class Floors(unittest.TestCase):
    def test_h1_floor_needs_two_situations_with_ten_recorders(self):
        rs = [record(f"a{i}", "alone") for i in range(10)] + [record(f"p{i}", "play") for i in range(10)]
        self.assertEqual(a.verdicts(rs, "S1 strict", {})["H1 floor"], "could")
        self.assertEqual(a.verdicts(rs[1:], "S1 strict", {})["H1 floor"], "cannot")
        rs[0]["S1 strict"] = "unknown"
        self.assertEqual(a.verdicts(rs, "S1 strict", {})["H1 floor"], "unknown")

    def test_one_recorder_counts_once_and_distress_is_never_used(self):
        rs = [record("same", "alone") for _ in range(12)] + [record(f"d{i}", "play", distress=True) for i in range(12)]
        situations = a.floors(rs, "S1 strict", {})[0]
        self.assertEqual(situations, {"alone": 1})
        self.assertEqual(a.floors(rs, "S1 strict", {}, use_distress=True)[0], {"alone": 1, "play": 12})

    def test_reading_replaces_rule_marks(self):
        rs = [record(f"a{i}", "alone") for i in range(10)] + [record(f"p{i}", "play") for i in range(10)]
        reading = {"a0": {"situation": "none", "breed": "none", "reply": "False", "distress": "False"}}
        self.assertEqual(a.verdicts(rs, "S1 strict", reading)["H1 floor"], "cannot")

    def test_two_names_of_one_person_count_once(self):
        rs = [record("name one", "play"), record("name two", "play"), record("someone else", "play")]
        lines = [f"{a.hkey('name one')} {a.hkey('name two')}", ""]
        self.assertEqual(a.merge_recorders(rs, lines), 2)
        self.assertEqual(a.floors(rs, "S1 strict", {})[0], {"play": 2})

    def test_kappa(self):
        self.assertEqual(a.kappa([("x", "x"), ("y", "y")]), 1.0)
        self.assertEqual(a.kappa([("x", "y"), ("y", "x")]), -1.0)


if __name__ == "__main__":
    unittest.main()
