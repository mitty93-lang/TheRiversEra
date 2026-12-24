"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'readingchoice.py', 'reference.py', 'test_readingchoice.py', 'EXAMPLE.json', 'EXAMPLE-APPROVED.json', 'EXAMPLE-SWITCHES.txt', 'package.py', 'upstream/SwitchDraft-Text-Studio-v0.3.0.zip', 'upstream/textdraft.py')
PINS={'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-APPROVED.json': '9c0b5c7cc6e2d5349c62954c70912386a7969c4f259a34a6d7a3a328464e43fb', 'upstream/SwitchDraft-Text-Studio-v0.3.0.zip': 'c5b08ae2fbc55964a3fe2075880a7de61f54e739e23091aa01847d88325277ca', 'upstream/textdraft.py': 'dc45fc6f6704cecca07caa976443120848f4a584d8a240256cfa47227c984ede'}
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
