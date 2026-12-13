"""Exercise the distributed files in isolation, without installing any packages."""
import csv
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
REPLICATION = ROOT / "replication"


class PaperPackage(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        # Build away from the repository so the tests cannot change a local preview.
        source = self.base / "source"
        source.mkdir()
        shutil.copy(REPLICATION / "build_package.py", source)
        shutil.copytree(REPLICATION / "package", source / "package",
                        ignore=shutil.ignore_patterns("results", "__pycache__", ".venv"))
        (source / "package" / "unlisted.txt").write_text("developer only")
        subprocess.run([sys.executable, "-B", "build_package.py"], cwd=source, check=True,
                       capture_output=True, text=True)
        archive, = (source / "local-results").glob("*.zip")
        self.package = self.base / archive.stem
        with ZipFile(archive) as z:
            self.assertIsNone(z.testzip())
            z.extractall(self.base)
        shutil.rmtree(source)
        self.manifest = self.package / "manifest.json"
        files = json.loads(self.manifest.read_text())["files"]
        actual = {p.relative_to(self.package).as_posix() for p in self.package.rglob("*") if p.is_file()}
        self.assertEqual(actual, {"manifest.json", *files})
        self.assertNotIn("unlisted.txt", actual)

    def invoke(self, *flags, success=True):
        # Disable site packages for the accounting-only mode.
        options = ["-S"] if "--table" in flags else []
        run = subprocess.run([sys.executable, "-I", *options, "-B", "replicate.py", *flags],
                             cwd=self.package, capture_output=True, text=True)
        self.assertEqual(run.returncode == 0, success, run.stdout + run.stderr)
        return run.stdout + run.stderr

    def test_extracts_and_displayed_table(self):
        subprocess.run([sys.executable, str(REPLICATION / "prepare_package.py")], check=True,
                       capture_output=True, text=True)
        self.invoke("--check")
        self.assertFalse((self.package / "results").exists())
        self.assertIn("Table 1 verified", self.invoke("--table", "1"))
        self.invoke("--table", "1")
        first, second = (self.package / "results").iterdir()
        for filename in ("table1.csv", "table1.md"):
            self.assertEqual((first / filename).read_bytes(), (second / filename).read_bytes())
        paper = (ROOT / "manuscript/PAPER.md").read_text(encoding="utf-8")
        table = (first / "table1.md").read_text(encoding="utf-8").split("\n*Source.*")[0]
        start = paper.index("**Table 1.")
        self.assertEqual(table, paper[start:paper.index("\n*Sources.*", start)])

    def test_full_run_from_extracted_archive(self):
        self.assertIn("Verified Tables", self.invoke())
        folder, = (self.package / "results").iterdir()
        self.assertEqual({p.name for p in folder.iterdir()},
                         {"table1.csv", "table1.md", "table2.md", "table3.md", "monthly.csv",
                          "calculations.json", "figure_1_lari_paths.svg", "figure_2_september_coverage.svg"})
        paper = (ROOT / "manuscript/PAPER.md").read_text(encoding="utf-8")
        for i in (1, 2, 3):
            body = (folder / f"table{i}.md").read_text(encoding="utf-8").split("\n*Source.*")[0]
            self.assertIn(body, paper)
        for plot in folder.glob("*.svg"):
            self.assertEqual(plot.read_bytes(), (ROOT / "manuscript/figures" / plot.name).read_bytes())
        with (folder / "monthly.csv").open() as f:
            months = list(csv.DictReader(f))
        self.assertEqual(len(months), 21)
        report = json.loads((folder / "calculations.json").read_text())
        with (folder / "table1.csv").open() as f:
            count = len(list(csv.DictReader(f))) + 1  # 2025 net flow repeats in panel B
        count += sum(map(len, report["timing"].values()))
        count += sum(len(row) for panel in report["financing"].values() for row in panel)
        self.assertEqual(count, 64)
        self.assertEqual(len(report["evidence"]["rejected"]["classifications"]), 199)
        self.assertEqual(report["coverage"]["closed"], 8)
        self.assertEqual(report["coverage"]["narrowed"], 3)

    def change_and_rehash(self, name, payload):
        (self.package / name).write_bytes(payload)
        manifest = json.loads(self.manifest.read_text())
        manifest["files"][name] = hashlib.sha256(payload).hexdigest()
        self.manifest.write_text(json.dumps(manifest))

    def test_changed_quote_survives_hash_check_but_fails_calculation(self):
        name = "data/market.csv"
        original = (self.package / name).read_bytes()
        self.change_and_rehash(name, original.replace(b"2.6051,", b"2.605101,"))
        self.invoke("--check")
        self.assertIn("2026-09.observed differs", self.invoke(success=False))
        self.assertFalse((self.package / "results").exists())

    def test_omitted_text_benchmark_is_detected(self):
        name = "output/checks.json"
        checks = json.loads((self.package / name).read_bytes())
        del checks["evidence"]["rejected"]
        self.change_and_rehash(name, json.dumps(checks).encode())
        self.assertIn("results.evidence fields differ", self.invoke(success=False))
        self.assertFalse((self.package / "results").exists())

    def test_missing_or_changed_input(self):
        path = self.package / "data/intervention.csv"
        path.write_bytes(path.read_bytes() + b"\n")
        self.assertIn("Checksum mismatch", self.invoke("--table", "1", success=False))
        path.unlink()
        self.assertIn("Missing package file", self.invoke("--check", success=False))
        self.assertFalse((self.package / "results").exists())

    def test_unrounded_comparison_is_independent_of_input_hash(self):
        name = "data/reserve_accounts.csv"
        path = self.package / name
        # A one-dollar change leaves the printed USD million values unchanged.
        payload = path.read_bytes().replace(b"6159.276627", b"6159.276628")
        self.change_and_rehash(name, payload)
        self.invoke("--check")
        self.assertIn("Table 1 mismatch", self.invoke("--table", "1", success=False))
        self.assertFalse((self.package / "results").exists())
