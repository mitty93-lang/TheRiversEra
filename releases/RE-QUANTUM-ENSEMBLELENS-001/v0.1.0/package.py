"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'ensemblelens.py', 'reference.py', 'test_ensemblelens.py', 'EXAMPLE.json', 'EXAMPLE-REPORT.json', 'package.py', 'upstream/MeasurePath-Studio-v0.1.0.zip', 'upstream/measurepath.py')
PINS={'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-REPORT.json': 'd56303027b4fa8af0811712f285f3b91a7075a60d3791336c59a4b79307d22f3', 'upstream/MeasurePath-Studio-v0.1.0.zip': '1c5d9ac2c62cae7f483216351f649dcc214ed4edc954cc36e98e2424afc3ef4c', 'upstream/measurepath.py': '97d320e660357b18cba9fea927f20215828aaa5dd5f2a8fd2198e5af44e7169c'}
REQUIRED=frozenset(('CITATION.cff', 'EXAMPLE-REPORT.json', 'EXAMPLE.json', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'ensemblelens.py', 'package.py', 'reference.py', 'test_ensemblelens.py', 'upstream/MeasurePath-Studio-v0.1.0.zip', 'upstream/measurepath.py'))
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip" or not dest.parent.is_dir():raise ValueError("fresh .zip destination required")
    if len(NAMES)!=14 or set(NAMES)!=REQUIRED or not set(PINS)<=set(NAMES):raise ValueError("invalid manifest allowlist")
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
