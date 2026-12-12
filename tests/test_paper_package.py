"""Exercise the distributed files in isolation, without installing any packages."""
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
        run = subprocess.run([sys.executable, "-I", "-S", "-B", "replicate.py", *flags],
                             cwd=self.package, capture_output=True, text=True)
        self.assertEqual(run.returncode == 0, success, run.stdout + run.stderr)
        return run.stdout + run.stderr

    def test_extracts_and_displayed_table(self):
        subprocess.run([sys.executable, str(REPLICATION / "prepare_table1.py")], check=True,
                       capture_output=True, text=True)
        self.invoke("--check")
        self.assertFalse((self.package / "results").exists())
        self.assertIn("Pending", self.invoke("--table", "1"))
        self.invoke("--table", "1")
        first, second = (self.package / "results").iterdir()
        for filename in ("table1.csv", "table1.md"):
            self.assertEqual((first / filename).read_bytes(), (second / filename).read_bytes())
        paper = (ROOT / "manuscript/PAPER.md").read_text(encoding="utf-8")
        table = (first / "table1.md").read_text(encoding="utf-8").split("\n*Source.*")[0]
        start = paper.index("**Table 1.")
        self.assertEqual(table, paper[start:paper.index("\n*Sources.*", start)])

    def test_incomplete_release_does_not_claim_full_replication(self):
        self.assertIn("Full replication is pending", self.invoke(success=False))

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
        path.write_bytes(payload)
        manifest = json.loads(self.manifest.read_text())
        manifest["files"][name] = hashlib.sha256(payload).hexdigest()
        self.manifest.write_text(json.dumps(manifest))
        self.invoke("--check")
        self.assertIn("Table 1 mismatch", self.invoke("--table", "1", success=False))
        self.assertFalse((self.package / "results").exists())
