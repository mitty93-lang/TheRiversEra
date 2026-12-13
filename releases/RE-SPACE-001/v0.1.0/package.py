# SPDX-License-Identifier: MIT
# Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC
"""Rebuild the versioned TetherForge archive from its checksum manifest."""
import argparse,hashlib,re
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo
ROOT=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def build(out):
    sums=(ROOT/"SHA256SUMS").read_bytes()
    items={"SHA256SUMS":sums}
    for line in sums.decode("ascii").splitlines():
        digest,name=line.split("  ",1)
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*",name) or name in items:
            raise ValueError("invalid or repeated package member")
        p=ROOT/name
        if p.is_symlink():raise ValueError("package member cannot be a symlink")
        b=p.read_bytes()
        if sha(b)!=digest:raise ValueError(f"bad digest: {name}")
        items[name]=b
    with ZipFile(out,"x",compression=ZIP_DEFLATED,compresslevel=9) as z:
        for n,b in sorted(items.items()):
            i=ZipInfo(n,(2026,12,13,0,0,0));i.create_system=3;i.external_attr=0o100644<<16
            z.writestr(i,b,compress_type=ZIP_DEFLATED,compresslevel=9)
    return sha(out.read_bytes())
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("output",type=Path);a=p.parse_args()
    try:print(build(a.output))
    except (ValueError,OSError) as e:p.exit(2,f"TetherForge package: {e}\n")
