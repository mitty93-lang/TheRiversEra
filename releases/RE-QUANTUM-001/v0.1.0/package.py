#!/usr/bin/env python3
"""Write a reproducible StateRelay distribution ZIP without dependencies."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

FILES = ("LICENSE", "PROVENANCE.md", "README.md", "example-report.json",
         "package.py", "staterelay.py", "test_staterelay.py")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    output = parser.parse_args().output
    source = Path(__file__).resolve().parent
    if output.resolve() in {source / name for name in FILES}:
        parser.error("output cannot overwrite a source file")
    with ZipFile(output, "x") as archive:
        for name in sorted(FILES):
            info = ZipInfo(name, date_time=(2026, 12, 13, 0, 0, 0))
            info.compress_type = ZIP_STORED
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, (source / name).read_bytes())
    print(f"{hashlib.sha256(output.read_bytes()).hexdigest()}  {output.name}")


if __name__ == "__main__":
    main()
