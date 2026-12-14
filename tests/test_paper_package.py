"""Exercise the distributed files in isolation, without installing any packages."""
import csv
from datetime import date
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
                        ignore=shutil.ignore_patterns("results", "__pycache__", ".venv", "local-inputs"))
        cache = source / "package/local-inputs"
        cache.mkdir()
        (cache / "monthly.json").write_text("local use only")
        (source / "package" / "unlisted.txt").write_text("developer only")
        subprocess.run([sys.executable, "-B", "build_package.py"], cwd=source, check=True,
                       capture_output=True, text=True)
        archive, = (source / "local-results").glob("*.zip")
        checksum = archive.with_suffix(".zip.sha256").read_text()
        self.assertEqual(checksum, f"{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n")
        self.package = self.base / archive.stem
        with ZipFile(archive) as z:
            self.assertIsNone(z.testzip())
            z.extractall(self.base)
        self.archive = self.base / archive.name
        self.checksum = self.archive.with_suffix(".zip.sha256")
        shutil.move(archive, self.archive)
        shutil.move(archive.with_suffix(".zip.sha256"), self.checksum)
        shutil.rmtree(source)
        self.manifest = self.package / "manifest.json"
        files = json.loads(self.manifest.read_text())["files"]
        actual = {p.relative_to(self.package).as_posix() for p in self.package.rglob("*") if p.is_file()}
        self.assertEqual(actual, {"manifest.json", *files})
        self.assertNotIn("unlisted.txt", actual)
        self.assertFalse((self.package / "local-inputs").exists())
        self.assertNotIn("sofr_pct", (self.package / "data/market.csv").read_text())
        self.assertNotIn("vix", (self.package / "data/global.csv").read_text())
        self.local = self.package / "local-inputs/monthly.json"

    def invoke(self, *flags, success=True):
        # Disable site packages for the accounting-only mode.
        options = ["-S"] if "--table" in flags else []
        run = subprocess.run([sys.executable, "-I", *options, "-B", "replicate.py", *flags],
                             cwd=self.package, capture_output=True, text=True)
        self.assertEqual(run.returncode == 0, success, run.stdout + run.stderr)
        return run.stdout + run.stderr

    def provider_files(self):
        # Assemble disposable provider-format fixtures from the locked daily research records.
        inputs = ROOT / "data/derived/episode_2026_11_09"
        vix, sofr = self.base / "history.csv", self.base / "rates.json"
        with (inputs / "vix_daily.csv").open() as f, vix.open("w", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(("DATE", "CLOSE"))
            for r in csv.DictReader(f):
                writer.writerow((date.fromisoformat(r["date"]).strftime("%m/%d/%Y"), r["close"]))
        with (inputs / "sofr_daily.csv").open() as f:
            rates = [{"effectiveDate": r["date"], "percentRate": float(r["rate_pct"]), "type": "SOFR"}
                     for r in csv.DictReader(f)]
        sofr.write_text(json.dumps({"refRates": rates[::-1]}))
        return vix, sofr

    def prepare(self):
        self.assertIn("Local inputs verified", self.invoke("--prepare", *self.provider_files()))

    def verify_failure(self, message):
        result = subprocess.run([sys.executable, "-B", str(REPLICATION / "verify_package.py"),
                                 self.archive, "--inputs", self.base / "unused.csv", self.base / "unused.json"],
                                capture_output=True, text=True, cwd=self.base)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(message, result.stderr)
        self.assertNotIn("Checking manuscript", result.stdout)

    def rehash_archive(self):
        digest = hashlib.sha256(self.archive.read_bytes()).hexdigest()
        self.checksum.write_text(f"{digest}  {self.archive.name}\n")

    def test_release_rejects_bad_checksum_or_unlisted_file(self):
        with ZipFile(self.archive, "a") as z:
            z.writestr(f"{self.archive.stem}/local-inputs/monthly.json", b"private")
        self.verify_failure("ZIP checksum or filename mismatch")
        self.rehash_archive()
        self.verify_failure("Unexpected, duplicate or missing ZIP entry")

    def test_release_rejects_replaced_file_even_with_new_hashes(self):
        # A consistent ZIP and sidecar can still differ from the reviewed checkout.
        name = "code/policy.py"
        original = (self.package / name).read_bytes()
        changed = original.replace(b"1.913", b"1.914")
        self.assertNotEqual(original, changed)
        (self.package / name).write_bytes(changed)
        for update_manifest, expected in ((False, name), (True, "manifest.json")):
            with self.subTest(update_manifest=update_manifest):
                if update_manifest:
                    self.change_and_rehash(name, changed)
                with ZipFile(self.archive, "w") as z:
                    for path in self.package.rglob("*"):
                        if path.is_file():
                            z.write(path, path.relative_to(self.base))
                self.rehash_archive()
                self.verify_failure(f"ZIP differs from the checkout at {expected}")

    def test_register_and_local_input_checks(self):
        with (self.package / "data/sources.csv").open(encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(sorted(r["source_id"] for r in rows if r["access"] == "local"), ["sofr", "vix"])
        for r in rows:
            self.assertRegex(r["source_sha256"], r"^[a-f0-9]{64}$")
            self.assertIn(r["access"], {"local", "extract", "parameter"})
            if r["access"] == "local":
                for column in ("daily_sha256", "monthly_sha256"):
                    self.assertRegex(r[column], r"^[a-f0-9]{64}$")
            else:
                self.assertTrue((self.package / "data" / r["input_file"]).is_file())
        self.assertIn("Local series missing", self.invoke("--check", success=False))
        self.assertIn("Local series missing", self.invoke(success=False))
        self.prepare()
        self.invoke("--check")
        series = json.loads(self.local.read_bytes())
        series["sofr"]["2025-03"] += .000000001
        self.local.write_text(json.dumps(series))
        self.assertIn("Local sofr means changed", self.invoke(success=False))
        self.assertFalse((self.package / "results").exists())

    def test_provider_revisions_and_update_failure(self):
        vix, sofr = self.provider_files()
        with vix.open("a") as f:
            f.write("01/01/2030,99.00\n")
        self.invoke("--prepare", vix, sofr)
        prior = self.local.read_bytes()
        rates = json.loads(sofr.read_bytes())
        rates["refRates"] = [x for x in rates["refRates"] if not x["effectiveDate"].startswith("2026-05")]
        sofr.write_text(json.dumps(rates))
        self.assertIn("sofr observations differ", self.invoke("--prepare", vix, sofr, success=False))
        self.assertEqual(prior, self.local.read_bytes())
        self.local.unlink()
        lines = vix.read_text().splitlines()
        lines[1] = lines[1].split(",")[0] + ",98.00"
        vix.write_text("\n".join(lines))
        self.assertIn("vix observations differ", self.invoke("--prepare", vix, sofr, success=False))
        self.assertFalse(self.local.exists())

    def test_extracts_and_displayed_table(self):
        subprocess.run([sys.executable, str(REPLICATION / "prepare_package.py")], check=True,
                       capture_output=True, text=True)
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
        self.prepare()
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
        self.assertTrue({"vix", "sofr"}.isdisjoint(months[0]))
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
        self.manifest.write_text(json.dumps(manifest, indent=2) + "\n")

    def test_changed_quote_survives_hash_check_but_fails_calculation(self):
        self.prepare()
        name = "data/market.csv"
        original = (self.package / name).read_bytes()
        self.change_and_rehash(name, original.replace(b"2.6051,", b"2.605101,"))
        self.invoke("--check")
        self.assertIn("2026-09.observed differs", self.invoke(success=False))
        self.assertFalse((self.package / "results").exists())

    def test_omitted_text_benchmark_is_detected(self):
        self.prepare()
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
        self.prepare()
        name = "data/reserve_accounts.csv"
        path = self.package / name
        # A one-dollar change leaves the printed USD million values unchanged.
        payload = path.read_bytes().replace(b"6159.276627", b"6159.276628")
        self.change_and_rehash(name, payload)
        self.invoke("--check")
        self.assertIn("Table 1 mismatch", self.invoke("--table", "1", success=False))
        self.assertFalse((self.package / "results").exists())
