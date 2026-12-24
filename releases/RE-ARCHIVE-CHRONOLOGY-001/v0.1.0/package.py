"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'chronology.py', 'reference.py', 'test_chronology.py', 'EXAMPLE.json', 'EXAMPLE-REPORT.json', 'package.py', 'upstream/ArchiveCard-Reading-Copy-Studio-v0.2.0-final.zip', 'upstream/ArchiveWindow-v0.1.0.zip', 'upstream/archivewindow.py')
PINS={'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-REPORT.json': '9452e7f8b734481d4d7056a9035ce1027d19803150ef7b70cf4f7cb80bfe7aa1', 'upstream/ArchiveCard-Reading-Copy-Studio-v0.2.0-final.zip': 'ba6546440b49bfe04b3f835608d98df0203d6fb6f3fc91cf52b9631d6029030c', 'upstream/ArchiveWindow-v0.1.0.zip': 'a97bc2dfea5b73e4e5731822d82de31277f0c5977e0c966a1db2d3db3954a5e6', 'upstream/archivewindow.py': '65ff28d90de47f2d8d26901da660b92ee637e6ffad90c4bbdc7857b95d9e618f'}
REQUIRED=frozenset(('CITATION.cff', 'EXAMPLE-REPORT.json', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'chronology.py', 'package.py', 'reference.py', 'test_chronology.py', 'upstream/ArchiveCard-Reading-Copy-Studio-v0.2.0-final.zip', 'upstream/ArchiveWindow-v0.1.0.zip', 'upstream/archivewindow.py'))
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
