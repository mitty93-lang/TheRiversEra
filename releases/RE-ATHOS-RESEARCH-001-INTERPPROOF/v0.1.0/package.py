"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'interpproof.py', 'reference.py', 'test_interpproof.py', 'EXAMPLE.json', 'EXAMPLE-REPORT.json', 'package.py', 'upstream/ATHOS-MatrixRelations-Workbook-v0.2.0.zip', 'upstream/ATHOS-Numerical-Methods-Workbook-v0.2.0.zip', 'upstream/matrixlab.py')
PINS={'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-REPORT.json': 'f6a3c0b4e792627010586a462dceb689bbb71ccb01d4e3f1ed93a6f0fd5df7ff', 'upstream/ATHOS-MatrixRelations-Workbook-v0.2.0.zip': 'f457b999023617bf206ea3cd974edd5815b86ac59657d35a1f4d052817a59879', 'upstream/ATHOS-Numerical-Methods-Workbook-v0.2.0.zip': '95a7c4f96520901fbd4acb77c4e23ca50fe9366a1397e538cd19ef81f8542fed', 'upstream/matrixlab.py': '87017188c7f8ad4a6cdf599328c3ab0583135ce691674a67a658cbb21bed3d42'}
REQUIRED=frozenset(('CITATION.cff', 'EXAMPLE-REPORT.json', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'interpproof.py', 'package.py', 'reference.py', 'test_interpproof.py', 'upstream/ATHOS-MatrixRelations-Workbook-v0.2.0.zip', 'upstream/ATHOS-Numerical-Methods-Workbook-v0.2.0.zip', 'upstream/matrixlab.py'))
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip" or not dest.parent.is_dir():raise ValueError("fresh .zip destination required")
    if len(NAMES)!=16 or set(NAMES)!=REQUIRED or not set(PINS)<=set(NAMES):raise ValueError("invalid manifest allowlist")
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
