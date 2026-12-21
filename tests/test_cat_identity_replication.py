"""Invented names and hashes; no animal data."""
import json
import unittest

from experiments.cat_identity_replication import FOLDER, audit, load

NAMES = [
    "5Y-900A-F1-01.wav", "5Y-900A-F1-02.wav", "5Y-900A-F2-ZZ-01.wav", "5Y-900A-F2-ZZ-02.wav",
    "2.5Y-900B-M1-01.wav", "2.5Y-900B-M3.wav",            # same contributor, second cat
    "7Y-901A-X1-01.wav", "8Y-901A-X1-02.wav",             # one recording, two ages
    "4Y-902A-M-01.wav", "4Y-902A-M.wav",                  # sex without a recording number
    "0Y-3month-903A-01 2.wav",                            # no sex field
    "8Y-904AB-M1-01.wav", "8Y-904AB-M2-01.wav",           # two cats not told apart
    "0Y-5wks-905A-X1-01.wav", "0Y-5wks-905A-X2-01.wav",   # kittens
    "3Y-906A_M1-01.wav",                                  # underscore variant
]


def listing(names=NAMES, **extra):
    blobs = [{"type": "blob", "path": FOLDER + n, "size": 1000 + i, "sha": f"{i:040d}"}
             for i, n in enumerate(names)]
    blobs.append({"type": "blob", "path": "dataset/raw_audio/AudioLoopedPerch/5Y-900A-F1-01-500.1.wav",
                  "size": 9, "sha": "f" * 40})
    blobs.append({"type": "tree", "path": FOLDER.rstrip("/"), "sha": "e" * 40})
    return {"truncated": False, "tree": blobs, **extra}


class CatIdentityReplicationAudit(unittest.TestCase):
    def test_counts(self):
        result = audit(load(listing()))
        expected = {
            "clips": 16, "cat_codes": 8, "contributor_numbers": 7,
            "clips_without_recording_number": 3, "cat_codes_without_any_recording_number": 2,
            "cat_codes_with_2_or_more_recordings": 4, "excluded_unseparated_pairs": 1,
            "excluded_kitten_codes": 1, "usable_cats": 2, "usable_clips": 6, "usable_recordings": 4,
            "usable_contributors": 1, "contributors_with_2_or_more_usable_cats": 1,
            "usable_cats_with_2_clips_in_each_of_2_recordings": 1,
            "identical_files_under_two_cat_codes": 0, "cat_codes_with_two_ages": 1}
        self.assertEqual({key: result[key] for key in expected}, expected)
        self.assertEqual(result["usable_cat_table"],
                         {"C01": {"clips": 4, "recordings": 2}, "C02": {"clips": 2, "recordings": 2}})

    def test_same_file_under_two_cats_is_flagged(self):
        tree = listing()
        tree["tree"][8]["sha"] = tree["tree"][0]["sha"]
        self.assertEqual(audit(load(tree))["identical_files_under_two_cat_codes"], 1)

    def test_same_file_twice_for_one_cat_is_not_flagged(self):
        tree = listing()
        tree["tree"][1]["sha"] = tree["tree"][0]["sha"]
        self.assertEqual(audit(load(tree))["identical_files_under_two_cat_codes"], 0)

    def test_output_names_no_file_or_cat(self):
        text = json.dumps(audit(load(listing())))
        for private in ("900A", "904AB", ".wav", "ZZ"):
            self.assertNotIn(private, text)

    def test_listing_order_does_not_matter(self):
        tree = listing()
        before = audit(load(tree))
        tree["tree"].reverse()
        self.assertEqual(audit(load(tree)), before)

    def test_bad_listings_are_refused(self):
        for tree, message in ((listing(truncated=True), "truncated"),
                              (listing(["recording 7.wav"]), "documented pattern"),
                              (listing([]), "no cropped clips")):
            with self.subTest(message), self.assertRaisesRegex(ValueError, message):
                load(tree)


if __name__ == "__main__":
    unittest.main()
