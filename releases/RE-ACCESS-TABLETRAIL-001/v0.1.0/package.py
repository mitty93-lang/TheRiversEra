"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'tabletrail.py', 'reference.py', 'test_tabletrail.py', 'EXAMPLE.csv', 'EXAMPLE-META.json', 'EXAMPLE-RECORD.json', 'EXAMPLE-SWITCHES.txt', 'package.py', 'upstream/ChartTeller-Revision-Review-Workshop-v0.2.0-final.zip', 'upstream/ReadingChoice-Studio-v0.1.0.zip', 'upstream/chartteller.py', 'upstream/textdraft.py')
PINS={'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-RECORD.json': '9f3933f733844d2cb138324daf80353e203a1f4448065e217d70e3826f10c28c', 'upstream/ChartTeller-Revision-Review-Workshop-v0.2.0-final.zip': '3c70ae1dc250d5da4e3b8c6d42cfa723d164ec43b16d8cdffc5c5c7060958cb9', 'upstream/ReadingChoice-Studio-v0.1.0.zip': 'ccfdb23c97f94b8ee2c94c145efd0fb994022057b4551ed5063c3b5fcc9cd817', 'upstream/chartteller.py': '9addac48819623fb1a74b3b83c249c965a9951c9d129b4f9b6cc53b2029384bd', 'upstream/textdraft.py': 'dc45fc6f6704cecca07caa976443120848f4a584d8a240256cfa47227c984ede'}
REQUIRED=frozenset(('CITATION.cff', 'EXAMPLE-META.json', 'EXAMPLE-RECORD.json', 'EXAMPLE-SWITCHES.txt', 'EXAMPLE.csv', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'package.py', 'reference.py', 'tabletrail.py', 'test_tabletrail.py', 'upstream/ChartTeller-Revision-Review-Workshop-v0.2.0-final.zip', 'upstream/ReadingChoice-Studio-v0.1.0.zip', 'upstream/chartteller.py', 'upstream/textdraft.py'))
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip" or not dest.parent.is_dir():raise ValueError("fresh .zip destination required")
    if len(NAMES)!=19 or set(NAMES)!=REQUIRED or not set(PINS)<=set(NAMES):raise ValueError("invalid manifest allowlist")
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
