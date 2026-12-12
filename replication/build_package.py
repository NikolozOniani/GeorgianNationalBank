"""Build a local preview ZIP from the paper package's explicit file list."""
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from package.replicate import ROOT, package_files


def main():
    version, files = package_files()
    folder = f"replication-package-{version}"
    destination = Path(__file__).resolve().parent / "local-results" / f"{folder}.zip"
    destination.parent.mkdir(exist_ok=True)
    with ZipFile(destination, "w") as archive:
        for name in files:
            entry = ZipInfo(f"{folder}/{name}")
            archive.writestr(entry, (ROOT / name).read_bytes(), compress_type=ZIP_DEFLATED)
    print(destination)


if __name__ == "__main__":
    main()
