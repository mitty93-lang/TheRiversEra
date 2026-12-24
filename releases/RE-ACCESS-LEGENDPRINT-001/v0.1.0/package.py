"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'legendprint.py', 'reference.py', 'test_legendprint.py', 'EXAMPLE.json', 'EXAMPLE-PACKET.zip', 'package.py', 'upstream/ContrastWeave-Revision-Review-Workshop-v0.2.0.zip', 'upstream/ContrastWeave-v0.1.0.zip', 'upstream/contrastweave.py')
PINS={'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-PACKET.zip': 'c8ef4ec56353b79a48c710497dd959862a943a6c7dba49dc58f16ae689ba6b0d', 'upstream/ContrastWeave-Revision-Review-Workshop-v0.2.0.zip': '16a493e6260f5c875e715555761944bd2d93a2c41ac95a519afa6a5e23b97f0b', 'upstream/ContrastWeave-v0.1.0.zip': '819785c0ab23005d3da02ea148c49bcf92200d6699fc0501d205924a43eb3860', 'upstream/contrastweave.py': '9111b75defcf295d9dec4fc948fecae6f1441b7c43e6179a9952644eaa81cd05'}
REQUIRED=frozenset(('CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'legendprint.py', 'package.py', 'reference.py', 'test_legendprint.py', 'upstream/ContrastWeave-Revision-Review-Workshop-v0.2.0.zip', 'upstream/ContrastWeave-v0.1.0.zip', 'upstream/contrastweave.py'))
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
