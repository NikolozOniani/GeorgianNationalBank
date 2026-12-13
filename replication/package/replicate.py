"""Entry point for the working paper package."""
import argparse
import csv
from decimal import InvalidOperation
import hashlib
from importlib import metadata
import json
from pathlib import Path
import re
import sys
import tempfile


ROOT = Path(__file__).resolve().parent


def package_files():
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-dev\.\d+)?", version):
        raise ValueError(f"Invalid package version: {version}")
    files = manifest["files"]
    required = {"README.md", "replicate.py", "requirements.txt", "code/table1.py",
                "data/intervention.csv", "data/reserve_accounts.csv", "data/sources.csv",
                "output/table1.csv", "output/exhibits.csv"}
    required.update("data/" + name for name in (
        "cpi.csv", "gdp.csv", "history.csv", "imports.csv", "liquidity.csv", "market.csv",
        "observations.json", "auctions.csv", "quotes.csv", "global.csv", "payments.csv", "certificates.csv"))
    required.update("code/" + name for name in (
        "exhibits.py", "figures.py", "policy.py", "value.py", "reserves.py", "evidence.py", "rejected.py"))
    required.update(("output/checks.json", "output/paths.csv", "code/README.md"))
    if not isinstance(files, dict) or set(files) != required:
        raise ValueError("Incomplete or invalid package manifest")
    for name, digest in files.items():
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT) or path.relative_to(ROOT).as_posix() != name:
            raise ValueError(f"Invalid package path: {name}")
        if not path.is_file():
            raise ValueError(f"Missing package file: {name}")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Checksum mismatch: {name}")
    return version, ["manifest.json", *files]


def check_environment(table_only):
    problems = []
    if sys.version_info[:2] != (3, 12):
        problems.append("Use Python 3.12")
    if table_only and not problems:
        return
    for line in (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines():
        pin = line.partition("#")[0].strip()
        if not pin:
            continue
        name, expected = pin.split("==")
        try:
            actual = metadata.version(name)
        except metadata.PackageNotFoundError:
            actual = "missing"
        if actual != expected:
            problems.append(f"{pin} required, found {actual}")
    if problems:
        raise SystemExit("\n".join(problems))


def run(table_only):
    # Load the calculation only after checking the package and its inputs.
    sys.path.insert(0, str(ROOT / "code"))
    import table1

    values = table1.calculate(ROOT / "data")
    table1.verify(values, ROOT / "output/table1.csv")
    if not table_only:
        import exhibits
        rows, stats = exhibits.calculate(ROOT / "data", values)
        exhibits.verify(rows, stats, ROOT / "output")
    results = ROOT / "results"
    results.mkdir(exist_ok=True)
    directory = Path(tempfile.mkdtemp(prefix="table1-" if table_only else "paper-", dir=results))
    with (directory / "table1.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("calculation", "value_usdm"))
        writer.writerows(values.items())
    (directory / "table1.md").write_text(table1.render(values), encoding="utf-8")
    if table_only:
        print(f"Table 1 verified before rounding. Results in {directory}")
    else:
        exhibits.write(rows, stats, directory)
        print(f"Verified Tables 1–3, both figure series and text calculations. Results in {directory}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="check files and dependencies")
    mode.add_argument("--table", choices=["1"], help="reproduce Table 1 only")
    args = parser.parse_args()
    try:
        version, _ = package_files()
        check_environment(args.table)
        if args.check:
            print(f"Package {version} setup verified. No analysis was run.")
        else:
            run(args.table)
    except (OSError, ValueError, KeyError, InvalidOperation) as error:
        parser.error(str(error))
