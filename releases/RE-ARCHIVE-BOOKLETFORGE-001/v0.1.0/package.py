"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'bookletforge.py', 'test_bookletforge.py', 'EXAMPLE.json', 'EXAMPLE.epub', 'package.py', 'upstream/FolioLinks-Review-Studio-v0.2.0-repaired.zip', 'upstream/FolioLinks-v0.1.0.zip', 'upstream/foliolinks.py')
PINS={'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE.epub': '5d975c34b1b0ae3f0a42c9a10f9164be4f2bc45b6c72face0475b3016d43e747', 'upstream/FolioLinks-Review-Studio-v0.2.0-repaired.zip': '89b37c4dcb34357c84d7159338073db833cf0955c48dce9f80410bf8ecfe7765', 'upstream/FolioLinks-v0.1.0.zip': '4e80f35ec1e183e253df0f4fe0aa8ab72709aeb942b4a0b0167c9a98f867f020', 'upstream/foliolinks.py': 'bbeb34de8dd6940fef2a11c85cfbc6077c76a7822c9d0d9f818dc40608474ea4'}
REQUIRED=frozenset(('CITATION.cff', 'EXAMPLE.epub', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'bookletforge.py', 'package.py', 'test_bookletforge.py', 'upstream/FolioLinks-Review-Studio-v0.2.0-repaired.zip', 'upstream/FolioLinks-v0.1.0.zip', 'upstream/foliolinks.py'))
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip" or not dest.parent.is_dir():raise ValueError("fresh .zip destination required")
    if len(NAMES)!=15 or set(NAMES)!=REQUIRED or not set(PINS)<=set(NAMES):raise ValueError("invalid manifest allowlist")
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
