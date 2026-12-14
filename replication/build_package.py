"""Build a reproducible ZIP and standalone SHA-256 checksum from the package manifest."""
from hashlib import sha256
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
    digest = sha256(destination.read_bytes()).hexdigest()
    checksum = destination.with_suffix(".zip.sha256")
    checksum.write_text(f"{digest}  {destination.name}\n", encoding="ascii", newline="\n")
    print(destination)
    print(checksum)


if __name__ == "__main__":
    main()
