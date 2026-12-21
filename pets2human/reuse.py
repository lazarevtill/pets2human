"""Look up a release and prior project uses offline. This inventory grants no permissions."""

import argparse
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Example:
    pr: int
    subset: str
    purpose: str


@dataclass(frozen=True)
class Source:
    revision: str
    credit: str
    url: str
    license: str
    examples: tuple[Example, ...]
    notes: str


REPO = "https://github.com/lazarevtill/pets2human"
SOURCES = {
    "S01": Source(
        "34c9047dcff6744700ce772d6acb313884ba8b14", "Lekhak, Wang, Dang and Zhu, DogSpeak",
        "https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset", "by-nc-sa",
        (Example(6, "Release metadata and checksums for 77,202 clips", "Duplicate audit"),
         Example(6, "2,520 bark clips in the T-6 sample", "Breed and sex split comparison")),
        "See the existing project decision in PR #17 for local noncommercial work. "
        "The published sources do not document permission from the video owners. "
        "Credit the authors and S12 (https://doi.org/10.1145/3746027.3758298).",
    ),
    "S02": Source(
        "10.5281/zenodo.23806945", "Cuaya and coauthors, Dog play pant",
        "https://doi.org/10.5281/zenodo.23806945", "by",
        (Example(3, "03 audio, 04 annotations, 05 metadata and 07 readme", "D01 pant boundaries"),
         Example(7, "04 annotations and 05 metadata", "B01 human response during play")),
        "See SOURCES.md for collection, annotation and review credits. "
        "These examples exclude video.",
    ),
    "S03": Source(
        "1.0.2", "Ludovico, Presti, Cannas, Battini and Mattiello, CatMeows",
        "https://doi.org/10.5281/zenodo.4008297", "by-nc",
        (Example(1, "dataset.zip", "C01 household-held-out context and background comparison"),
         Example(8, "dataset.zip and extras.zip", "T-8 call order and duration"),
         Example(9, "dataset.zip", "T-9 identity comparison across sessions")),
        "The archive specifies noncommercial scientific research. See SOURCES.md for "
        "acknowledgments and publication citations. Keep household and pet codes private.",
    ),
    "S30": Source(
        "10.1038/s41598-026-46906-y", "Faragó and coauthors, Dogs’ reactions to motivations "
        "and emotions in conspecific and heterospecific vocalizations",
        "https://doi.org/10.1038/s41598-026-46906-y", "by",
        (Example(10, "Supplementary table 1 with references 3 and 4",
                 "B01 reanalysis of listener reactions from published trial counts"),),
        "The reanalysis reduced rows to counts. Keep named rows private. "
        "The cited record supplies no training or playback audio decision.",
    ),
    "S45": Source(
        "3d02295bef1500d2b2500a124596f77010181391",
        "van Toor, Qazi and Paladini, Feline age prediction",
        "https://github.com/aster-droide/feline-age-prediction", "by",
        (Example(12, "Public Git tree listing", "Recount of files for a T-9 source audit"),),
        "Owner consent and Freesound origins remain unresolved for audio reuse.",
    ),
}


def lookup(source_id, revision):
    """Return bibliographic information and past examples, never a use decision."""
    source = SOURCES.get(source_id)
    result = {
        "inventory_only": True,
        "found": source is not None and source.revision == revision,
        "notice": "Check the exact input, purpose and output against primary terms and "
                  "project policy. This record does not authorize use.",
        "ledger": f"{REPO}/blob/main/SOURCES.md",
    }
    if result["found"]:
        result.update(
            source=source_id, revision=source.revision, credit=source.credit, url=source.url,
            license=f"https://creativecommons.org/licenses/{source.license}/4.0/",
            notes=source.notes,
            prior_uses=[{"subset": item.subset, "purpose": item.purpose,
                         "pr": f"{REPO}/pull/{item.pr}"} for item in source.examples],
        )
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Exit 0 if the record exists, 1 if absent, 2 for invalid syntax. "
               "No exit code authorizes an action.",
    )
    parser.add_argument("source", help="ID from SOURCES.md")
    parser.add_argument("revision", help="Exact version, DOI or commit in the dataset guide")
    args = parser.parse_args(argv)
    result = lookup(args.source, args.revision)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["found"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
