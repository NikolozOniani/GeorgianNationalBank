"""Entry point for the working paper package. Only setup checks are available."""
import argparse
from importlib import metadata
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parent


def package_files():
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    version = manifest["version"]
    if not re.fullmatch(r"\d+\.\d+\.\d+(?:-dev\.\d+)?", version):
        raise ValueError(f"Invalid package version: {version}")
    files = ["manifest.json", *manifest["files"]]
    if len(files) != len(set(files)):
        raise ValueError("Duplicate package file")
    for name in files:
        path = (ROOT / name).resolve()
        if not path.is_relative_to(ROOT) or path.relative_to(ROOT).as_posix() != name:
            raise ValueError(f"Invalid package path: {name}")
        if not path.is_file():
            raise ValueError(f"Missing package file: {name}")
    return version, files


def check_environment():
    problems = []
    if sys.version_info[:2] != (3, 12):
        problems.append("Use Python 3.12")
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check files and dependencies")
    if not parser.parse_args().check:
        parser.error("Numerical replication is pending. Use --check to verify setup.")
    try:
        version, _ = package_files()
    except (OSError, ValueError, KeyError) as error:
        parser.error(str(error))
    check_environment()
    print(f"Package {version} setup verified. No analysis was run.")
