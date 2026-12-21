"""Look up a documented project use without opening any dataset or making a network request."""

import argparse
import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Source:
    revision: str
    credit: str
    url: str
    license: str
    materials: tuple[str, ...]
    scope: str


# Each row describes only the subset reviewed in SOURCES.md. A listing is the public
# catalog of files, never embedded tags, file headers or the contents of those files.
SOURCES = {
    "S01": Source(
        "34c9047dcff6744700ce772d6acb313884ba8b14", "Lekhak, Wang, Dang and Zhu, DogSpeak",
        "https://huggingface.co/datasets/ArlingtonCL2/DogSpeak_Dataset", "by-nc-sa",
        ("listing", "tables", "audio"),
        "Local noncommercial work on DogSpeak metadata and released bark clips only. "
        "Cite S12 (https://doi.org/10.1145/3746027.3758298) and disclose that the "
        "published sources do not document permission from the video owners. "
        "ShareAlike applies to shared adaptations. See the S01 conditions in SOURCES.md.",
    ),
    "S02": Source(
        "10.5281/zenodo.23806945", "Cuaya and coauthors, Dog play pant",
        "https://doi.org/10.5281/zenodo.23806945", "by",
        ("listing", "tables", "audio"),
        "Play session audio 03, annotations 04 and metadata 05 only. Include the "
        "collection, annotation and review credits in SOURCES.md. Exclude video.",
    ),
    "S03": Source(
        "1.0.2", "Ludovico, Presti, Cannas, Battini and Mattiello, CatMeows",
        "https://doi.org/10.5281/zenodo.4008297", "by-nc",
        ("listing", "audio"),
        "Noncommercial scientific research on dataset.zip and extras.zip only. "
        "Acknowledge the authors. For scientific publication cite the relevant paper "
        "(https://doi.org/10.1007/978-3-030-67835-7_20 or https://doi.org/10.3390/ani9080543). "
        "Keep household and pet codes private.",
    ),
    "S30": Source(
        "10.1038/s41598-026-46906-y", "Faragó and coauthors, Dogs’ reactions to motivations "
        "and emotions in conspecific and heterospecific vocalizations",
        "https://doi.org/10.1038/s41598-026-46906-y", "by",
        ("listing", "tables"),
        "Supplementary table 1 with references 3 and 4 only. Verify the hashes in "
        "the B01 run record. Exclude playback audio and keep the named rows private.",
    ),
    "S45": Source(
        "3d02295bef1500d2b2500a124596f77010181391",
        "van Toor, Qazi and Paladini, Feline age prediction",
        "https://github.com/aster-droide/feline-age-prediction", "by",
        ("listing",),
        "Public Git tree counts only. Owner consent and Freesound origins remain "
        "unresolved for audio reuse, despite the repository license.",
    ),
}

ACTIONS = ("audit", "analyze", "train", "publish-summary", "publish-data", "publish-features",
           "publish-model")
NOTICE = ("Credit the creators, link the source and terms, retain supplied notices and describe "
          "changes. Verify the input digests, consent, privacy and any additional terms. "
          "Publish only original code and non-identifying aggregate findings.")


def check(source_id, revision, material, action, *, commercial=False):
    """Return whether the existing record covers this request, plus the applicable limits."""
    source = SOURCES.get(source_id)
    if source is None or source.revision != revision:
        return {"covered": False, "reason": "No matching release. Check and record its terms first."}

    if material not in source.materials:
        reason = "This material is outside the documented subset."
    elif commercial and source.license != "by":
        reason = "The recorded noncommercial license does not cover commercial use."
    elif action in ("publish-data", "publish-features", "publish-model"):
        reason = "The project does not authorize releasing this artifact under this record."
    elif material == "listing" and action not in ("audit", "publish-summary"):
        reason = "The listing is covered only for a source audit and aggregate counts."
    elif action not in ("audit", "analyze", "train", "publish-summary"):
        reason = "Unrecognized use. Check the source terms and document a basis first."
    else:
        reason = None

    return {
        "covered": reason is None, "reason": reason or "Covered subject to the listed conditions.",
        "source": source_id, "revision": source.revision, "material": material, "use": action,
        "commercial": commercial, "credit": source.credit, "url": source.url,
        "license": f"https://creativecommons.org/licenses/{source.license}/4.0/",
        "scope": source.scope, "conditions": NOTICE,
        "ledger": "https://github.com/lazarevtill/pets2human/blob/main/SOURCES.md",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Default: local noncommercial research. Exit 0 if covered under the printed "
               "conditions, 1 if outside the record. Check every input and output separately.",
    )
    parser.add_argument("source", help="ID from SOURCES.md")
    parser.add_argument("revision", help="Exact version, DOI or commit in the dataset guide")
    parser.add_argument("material", choices=("listing", "audio", "tables", "video"))
    parser.add_argument("action", choices=ACTIONS)
    parser.add_argument("--commercial", action="store_true", help="Check a commercial purpose")
    args = parser.parse_args(argv)
    result = check(args.source, args.revision, args.material, args.action, commercial=args.commercial)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["covered"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
