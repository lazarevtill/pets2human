"""Offline checks of documented project uses and the files selected for publication."""

import contextlib
import io
import itertools
import json
from pathlib import Path
import subprocess
import tomllib
import unittest

from pets2human import reuse

ROOT = Path(__file__).resolve().parents[1]


def research_payload(path):
    p = Path(path.lower().replace("%20", " "))
    suffixes = {".wav", ".flac", ".mp3", ".m4a", ".ogg", ".mp4", ".mov", ".webm",
                ".zip", ".parquet", ".npy", ".npz", ".pt", ".pth", ".onnx", ".safetensors",
                ".pkl", ".joblib", ".ckpt", ".table"}
    private = {"manifest.csv", "metadata.csv", "meta.csv", "files.csv", "private.csv",
               "predictions.csv", "05 metadata.csv", "07 readme.txt", "03", "04", "05", "07"}
    return (p.suffix in suffixes or p.name in private or p.name.endswith("moesm1_esm.csv")
            or p.parts[0] in {"runs", "data"} or "04 annotations" in p.parts)


class ReuseTest(unittest.TestCase):
    def decision(self, source, material, action, commercial=False):
        argv = [source, reuse.SOURCES[source].revision, material, action]
        if commercial:
            argv.append("--commercial")
        with contextlib.redirect_stdout(io.StringIO()) as out:
            status = reuse.main(argv)
        record = json.loads(out.getvalue())
        self.assertEqual(status, 0 if record["covered"] else 1)
        self.assertEqual(record["commercial"], commercial)
        self.assertTrue(record["reason"])
        return record

    def test_local_research_and_attribution(self):
        for source, material in (("S01", "audio"), ("S02", "tables"), ("S02", "audio"),
                                 ("S03", "audio"), ("S30", "tables")):
            for action in ("analyze", "train", "publish-summary"):
                with self.subTest(source=source, material=material, action=action):
                    record = self.decision(source, material, action)
                    self.assertTrue(record["covered"])
                    for key in ("credit", "license", "scope", "conditions", "url"):
                        self.assertTrue(record[key])
        self.assertIn("video owners", self.decision("S01", "audio", "train")["scope"])
        self.assertIn("10.3390/ani9080543", self.decision("S03", "audio", "publish-summary")["scope"])

    def test_material_and_purpose_matrix(self):
        # Expected subsets from the primary terms and use log, independent of the lookup.
        research = {"S01": {"audio", "tables"}, "S02": {"audio", "tables"},
                    "S03": {"audio"}, "S30": {"tables"}, "S45": set()}
        materials = ("listing", "audio", "tables", "video")
        for key, material, action, commercial in itertools.product(
                research, materials, reuse.ACTIONS, (False, True)):
            with self.subTest(key=key, material=material, action=action, commercial=commercial):
                listing = material == "listing" and action in ("audit", "publish-summary")
                local = material in research[key] and action in (
                    "audit", "analyze", "train", "publish-summary")
                purpose = not commercial or key not in ("S01", "S03")
                result = reuse.check(key, reuse.SOURCES[key].revision, material, action,
                                     commercial=commercial)
                self.assertEqual(result["covered"], purpose and (listing or local))

    def test_cli_reports_holds(self):
        self.assertFalse(self.decision("S01", "audio", "train", commercial=True)["covered"])
        self.assertFalse(self.decision("S45", "audio", "analyze")["covered"])

    def test_source_release_and_use_must_match(self):
        for source in ("S04", "unknown"):
            self.assertFalse(reuse.check(source, "1.0.2", "audio", "train")["covered"])
        for source, item in reuse.SOURCES.items():
            material = item.materials[-1]
            self.assertFalse(reuse.check(source, "latest", material, "audit")["covered"])
            for action in ("publish-data", "publish-features", "publish-model", "unknown"):
                self.assertFalse(reuse.check(source, item.revision, material, action)["covered"])


class PublicationTest(unittest.TestCase):
    def test_software_license(self):
        config = tomllib.loads((ROOT / "pyproject.toml").read_text())
        self.assertEqual(config["project"]["license"], "MIT")
        self.assertEqual(config["project"]["license-files"], ["LICENSE"])
        self.assertIn("license: MIT", (ROOT / "CITATION.cff").read_text().splitlines())
        self.assertTrue((ROOT / "LICENSE").read_text().startswith("MIT License\n"))

    def test_lookup_matches_ledger_and_guide(self):
        ledger = (ROOT / "SOURCES.md").read_text().splitlines()
        guide = (ROOT / "docs/datasets.md").read_text().splitlines()
        for key, item in reuse.SOURCES.items():
            with self.subTest(source=key):
                row, = (line for line in ledger if line.startswith(f"| {key} |"))
                entry, = (line for line in guide if line.startswith(f"| [{key} "))
                self.assertIn(item.url, row)
                self.assertIn(item.revision, row)
                self.assertIn(item.revision, entry)
                self.assertIn(f"CC {item.license.upper()} 4.0", row)
                for material in item.materials:
                    self.assertIn(f"`{material}`", entry)

    @unittest.skipUnless((ROOT / ".git").exists(), "needs a Git checkout")
    def test_source_download_names(self):
        # Synthetic paths outside the usual data directories. No files are created.
        samples = ("03 Play session recordings.zip", "04 Annotations.zip", "05 Metadata.csv",
                   "05%20Metadata.csv", "07 Readme.txt", "04 Annotations/FirstLayer/x.txt",
                   "example.Table", "03", "04", "05", "07", "PRIVATE.csv", "METADATA.csv")
        paths = [f"scratch/{sample}" for sample in samples]
        for path in paths:
            self.assertTrue(research_payload(path), path)
        self.assertFalse(research_payload("research/runs/2026-12-21-d01-pant-boundaries.md"))
        ignored = subprocess.check_output(
            ["git", "-c", "core.ignorecase=false", "check-ignore", "--no-index", "--stdin"],
            input="\n".join(paths) + "\n", text=True, cwd=ROOT)
        self.assertCountEqual(paths, ignored.splitlines())

    @unittest.skipUnless((ROOT / ".git").exists(), "needs a Git checkout")
    def test_no_tracked_research_payloads(self):
        # Inspect staged names only. Never read media or print private file names in CI.
        names = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).split(b"\0")
        found = sum(research_payload(name.decode(errors="surrogateescape")) for name in names if name)
        self.assertEqual(found, 0, "inspect tracked inputs locally and remove private payloads")
