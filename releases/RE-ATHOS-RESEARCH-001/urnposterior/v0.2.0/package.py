# SPDX-License-Identifier: MIT
"""Construct a deterministic UrnPosterior Workbook ZIP from the release manifest."""
import argparse
import hashlib
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

def build(destination):
    root = Path(__file__).resolve().parent
    manifest = (root/"SHA256SUMS").read_bytes()
    files = {"SHA256SUMS": manifest}
    for line in manifest.decode("ascii").splitlines():
        digest, name = line.split("  ",1)
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*",name) or name in files:
            raise ValueError("invalid manifest member")
        path = root/name
        if not path.is_file() or path.is_symlink():
            raise ValueError("expected regular release member")
        payload = path.read_bytes()
        if hashlib.sha256(payload).hexdigest() != digest:
            raise ValueError("release manifest mismatch")
        files[name] = payload
    with ZipFile(destination,"x") as z:
        for name, payload in sorted(files.items()):
            info = ZipInfo(name,(2026,12,13,0,0,0))
            info.create_system=3
            info.external_attr=0o100644<<16
            z.writestr(info,payload,compress_type=ZIP_DEFLATED,compresslevel=9)
    print(hashlib.sha256(destination.read_bytes()).hexdigest())

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination",type=Path)
    try:
        build(parser.parse_args().destination)
    except (ValueError,OSError) as exc:
        parser.exit(2,f"package failed: {exc}\n")
