"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'polyalgebra.py', 'reference.py', 'test_polyalgebra.py', 'EXAMPLE.json', 'EXAMPLE-REPORT.json', 'package.py', 'upstream/ATHOS-BoundCheck-Interval-Workshop-v0.2.0.zip', 'upstream/ATHOS-CurveSplit-Polynomial-Identity-Workshop-v0.2.0.zip', 'upstream/ATHOS-SpanProof-Interval-Set-Workshop-v0.2.0-final.zip', 'upstream/curve.py')
PINS={'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-REPORT.json': '6f16cf0e5e6a44066cd087b6f162d0bd0c5adbc1e574cab1c83cc45becd36291', 'upstream/ATHOS-BoundCheck-Interval-Workshop-v0.2.0.zip': '46e4fad36796a4c4578bef82c67ed47510f6b2662f8137f57f9af39f6d950bea', 'upstream/ATHOS-CurveSplit-Polynomial-Identity-Workshop-v0.2.0.zip': 'd71add2b1d98cdb8df45021a695c1c60a0cbf76610caaa0cc993523f8ed728df', 'upstream/ATHOS-SpanProof-Interval-Set-Workshop-v0.2.0-final.zip': '4eaba3060ace8033d8d775f12faf5beed1f4714bbdf145b2570acd891819f68c', 'upstream/curve.py': 'f90e544b6a9a5f8821ba82f78efcea9240625bdc9bdc2126d8d7a906d46aadc3'}
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip" or not dest.parent.is_dir():raise ValueError("fresh .zip destination required")
    if len(set(NAMES))!=len(NAMES):raise ValueError("duplicate allowlist")
    data={}
    for name in NAMES:
        p=ROOT/name
        if p.is_symlink() or any(x.is_symlink() for x in p.parents if x.is_relative_to(ROOT)) or not p.is_file() or not p.resolve().is_relative_to(ROOT):raise ValueError("invalid payload "+name)
        raw=p.read_bytes()
        if name in PINS and sha(raw)!=PINS[name]:raise ValueError("fixed payload pin mismatch "+name)
        data[name]=raw
    data["SHA256SUMS"]="".join(sha(data[n])+"  "+n+"\n" for n in sorted(data)).encode("ascii")
    with zipfile.ZipFile(dest,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for n,raw in sorted(data.items()):
            i=zipfile.ZipInfo(n,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;i.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(i,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    print(sha(dest.read_bytes()),len(data),"members")
if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("Usage: package.py OUTPUT.zip")
    build(Path(sys.argv[1]))
