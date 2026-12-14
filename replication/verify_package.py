"""Verify the actual ZIP and sidecar against this checkout and the pinned paper."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from time import monotonic
from zipfile import BadZipFile, ZipFile

from package.replicate import ROOT as PACKAGE, package_files


REPOSITORY = PACKAGE.parents[1]
FIGURES = ("figure_1_lari_paths.svg", "figure_2_september_coverage.svg")
TABLES = ("table1.md", "table2.md", "table3.md")
OUTPUTS = {*FIGURES, *TABLES, "table1.csv", "monthly.csv", "calculations.json"}
OFFLINE = """
import runpy, sys
def block_socket(event, args):
    if event.startswith("socket."):
        raise RuntimeError("Unexpected network access during offline execution")
sys.addaudithook(block_socket)
sys.argv[0] = "replicate.py"
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def unpack(archive, destination):
    """Check the downloaded pair against trusted files before executing any code."""
    version, names = package_files()
    prefix = f"replication-package-{version}"
    if archive.name != prefix + ".zip":
        raise ValueError("Archive filename differs from the manifest version")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    sidecar = archive.with_suffix(".zip.sha256").read_text(encoding="ascii")
    if sidecar != f"{digest}  {archive.name}\n":
        raise ValueError("ZIP checksum or filename mismatch")
    with ZipFile(archive) as z:
        expected = {f"{prefix}/{name}" for name in names}
        if len(z.infolist()) != len(expected) or set(z.namelist()) != expected:
            raise ValueError("Unexpected, duplicate or missing ZIP entry")
        for name in names:
            item = z.getinfo(f"{prefix}/{name}")
            original = (PACKAGE / name).read_bytes()
            if item.file_size != len(original):
                raise ValueError(f"ZIP size differs from the checkout at {name}")
            data = z.read(item)
            if data != original:
                raise ValueError(f"ZIP differs from the checkout at {name}")
            path = destination / prefix / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    print(f"Verified {len(names)} files against the checkout. SHA-256 {digest}", flush=True)
    return destination / prefix


def pinned_paper(root):
    revision = json.loads((root / "manifest.json").read_text())["manuscript_commit"]
    if not re.fullmatch("[0-9a-f]{40}", revision):
        raise ValueError("Invalid manuscript commit")

    def source(path):
        return subprocess.check_output(["git", "show", f"{revision}:manuscript/{path}"], cwd=REPOSITORY)

    paper = source("PAPER.md").decode("utf-8")
    figures = {name: source("figures/" + name) for name in FIGURES}
    readme = (root / "README.md").read_text(encoding="utf-8")
    if f"/blob/{revision}/manuscript/PAPER.md" not in readme:
        raise ValueError("The package links to a different paper revision")
    manuscript = REPOSITORY / "manuscript"
    if (paper != (manuscript / "PAPER.md").read_text(encoding="utf-8")
            or any(data != (manuscript / "figures" / name).read_bytes() for name, data in figures.items())):
        print("The working paper has changed. This check covers only the pinned revision.", flush=True)
    with (root / "output/exhibits.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    expected = {"Table 1", "Table 2", "Table 3", "Figure 1", "Figure 2"}
    if len(rows) != len(expected) or {r["exhibit"] for r in rows} != expected:
        raise ValueError("Exhibit register is incomplete")
    for r in rows:
        title = f"**{r['exhibit']}. {r['title']}**"
        if r["status"] != "implemented" or paper.count(title) != 1:
            raise ValueError(f"Exhibit differs from pinned manuscript: {title}")
    print(f"Checking manuscript {revision}", flush=True)
    return paper, figures


def run(root, *args, online=False):
    with tempfile.TemporaryDirectory() as home:
        env = dict(os.environ, HOME=home, MPLCONFIGDIR=home, OPENBLAS_NUM_THREADS="1")
        runner = ["replicate.py"] if online else ["-c", OFFLINE]
        start = monotonic()
        subprocess.run([sys.executable, "-I", "-B", *runner, *args], cwd=root, env=env, check=True)
        return monotonic() - start


def verify(archive, inputs):
    with tempfile.TemporaryDirectory() as work:
        root = unpack(archive, Path(work))
        paper, figures = pinned_paper(root)
        run(root, "--prepare", *(inputs or []), online=inputs is None)
        run(root, "--check")
        elapsed = [run(root), run(root)]
        first, second = (root / "results").iterdir()
        for folder in (first, second):
            if {p.name for p in folder.iterdir()} != OUTPUTS:
                raise ValueError("Incomplete or unexpected result files")
        for name in sorted(OUTPUTS):
            data = (first / name).read_bytes()
            if data != (second / name).read_bytes():
                raise ValueError(f"Offline runs disagree on {name}")
            if name in figures and data != figures[name]:
                raise ValueError(f"{name} differs from the pinned paper")
            if name in TABLES:
                body = data.decode("utf-8").replace("\r\n", "\n").split("\n*Source.*")[0]
                if not body.strip() or paper.count(body) != 1:
                    raise ValueError(f"{name} differs from the pinned paper")
        print(f"Tables and figures match. Eight identical outputs in {elapsed[0]:.2f}s and {elapsed[1]:.2f}s.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, help="ZIP with its .zip.sha256 file alongside")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--online", action="store_true", help="contact providers during setup only")
    mode.add_argument("--inputs", type=Path, nargs=2, metavar=("VIX_CSV", "SOFR_JSON"),
                      help="prepare from local files with Python socket access blocked")
    args = parser.parse_args()
    try:
        verify(args.archive, [p.resolve() for p in args.inputs] if args.inputs else None)
    except (BadZipFile, OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
