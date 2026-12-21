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


class InventoryTest(unittest.TestCase):
    def query(self, source, revision):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            status = reuse.main([source, revision])
        record = json.loads(out.getvalue())
        self.assertEqual(status, 0 if record["found"] else 1)
        self.assertTrue(record["inventory_only"])
        self.assertNotIn("covered", record)
        self.assertIn("does not authorize", record["notice"])
        return record

    def test_release_and_prior_use_references(self):
        ledger = (ROOT / "SOURCES.md").read_text()
        examples = {"S01": [6, 6], "S02": [3, 7], "S03": [1, 8, 9], "S30": [10], "S45": [12]}
        for key, prs in examples.items():
            record = self.query(key, reuse.SOURCES[key].revision)
            for field in ("credit", "url", "license", "notes", "ledger"):
                self.assertTrue(record[field])
            self.assertEqual([example["pr"] for example in record["prior_uses"]],
                             [f"https://github.com/lazarevtill/pets2human/pull/{pr}" for pr in prs])
            for example in record["prior_uses"]:
                self.assertIn(example["pr"] + ")", ledger)
                self.assertTrue(example["subset"] and example["purpose"])
        self.assertIn("video owners", reuse.SOURCES["S01"].notes)
        self.assertIn("unresolved", reuse.SOURCES["S45"].notes)

    def test_s30_records_only_the_cited_reanalysis(self):
        record = self.query("S30", "10.1038/s41598-026-46906-y")
        example, = record["prior_uses"]
        self.assertEqual(example["subset"], "Supplementary table 1 with references 3 and 4")
        self.assertIn("reanalysis", example["purpose"])
        self.assertNotIn("train", example["purpose"])

    def test_no_action_interface(self):
        materials = ("listing", "audio", "tables", "video")
        actions = ("audit", "analyze", "train", "publish-summary", "publish-data",
                   "publish-features", "publish-model")
        for key, material, action, commercial in itertools.product(
                reuse.SOURCES, materials, actions, (False, True)):
            argv = [key, reuse.SOURCES[key].revision, material, action]
            if commercial:
                argv.append("--commercial")
            with self.subTest(argv=argv), contextlib.redirect_stdout(io.StringIO()) as out, \
                    contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as error:
                reuse.main(argv)
            self.assertEqual(error.exception.code, 2)
            self.assertEqual(out.getvalue(), "")

    def test_missing_source_or_release_has_no_examples(self):
        for key in (*reuse.SOURCES, "unknown"):
            record = self.query(key, "latest" if key in reuse.SOURCES else "1.0.2")
            self.assertFalse(record["found"])
            self.assertNotIn("prior_uses", record)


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
