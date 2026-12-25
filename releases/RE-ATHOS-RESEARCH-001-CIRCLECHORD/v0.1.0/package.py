"""Deterministic exact distribution package."""
from pathlib import Path
import hashlib,sys,zipfile
R=Path(__file__).resolve().parent
NAMES=('CITATION.cff', 'CircleThrough-v0.1.0.zip', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'circlechord.py', 'package.py', 'test_circlechord.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/circlethrough.py', 'upstream/package.py', 'upstream/test_circlethrough.py')
PINS={'CircleThrough-v0.1.0.zip': 'e1c6348084f626373844ae46b3534bf525e98595538f0d56692d169f82d46b90', 'EXAMPLE-PACKET.zip': '32234e9e192bc59052d257f3300b0e49de86070f518670b889cb0907672762de', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'upstream/ACCEPTANCE.txt': '408460e16478f38d735ee8ee3adeeaf0fd25d5822c6ba4d772b03fd991020234', 'upstream/EXAMPLE-RESULT.json': 'fd52b3f7387d988663424149edda018c18ee0546093f39a1de5bfca3d06a023d', 'upstream/EXAMPLE.json': 'c03bc1342d1899792ae7e3c1aeaa4e8ab0fa57260f7d44dc9e6b6fa6c613f42f', 'upstream/INVALID.json': '37a82dc136afa87247214b7f56bff0a6ce7a1d412efc217e65474b20f103b5cd', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': 'f0ad5dcf7c178896b96443cd705c0585498b1135bd1809aa15118fd002fdf266', 'upstream/SHA256SUMS': '67764fa9e11e19cd8bde5d53e10aff4190860b65d0590c047e29ad2960531015', 'upstream/TEST-RESULTS.txt': '3e0d0af09b4bc98579a023b44ffe6f677e3851c1d43e84cb3fc23cd37425787d', 'upstream/circlethrough.py': 'fdb959032c909b355558a3ac72e6ae47de29a0b0aece5c1711b850eed10a25df', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/test_circlethrough.py': 'c8e775d8b124677cd04b554f72a234c0702f5c06ea6487d5eed33eb929449b7b'}
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip":raise ValueError("fresh ZIP required")
    if len(NAMES)!=len(set(NAMES)) or len(NAMES)!=25 or not set(PINS)<=set(NAMES):raise ValueError("invalid fixed inventory")
    data={}
    for n in NAMES:
        p=R/n
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(R) or any(q.is_symlink() for q in p.parents if q.is_relative_to(R)):raise ValueError("missing or invalid input: "+n)
        b=p.read_bytes()
        if n in PINS and sha(b)!=PINS[n]:raise ValueError("fixed pin mismatch: "+n)
        data[n]=b
    manifest="".join(sha(data[n])+"  "+n+"\n" for n in sorted(data)).encode()
    if (R/"SHA256SUMS").read_bytes()!=manifest:raise ValueError("manifest inventory/hash mismatch")
    data["SHA256SUMS"]=manifest
    with zipfile.ZipFile(dest,"x") as z:
        for k,v in sorted(data.items()):
            i=zipfile.ZipInfo(k,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    print(sha(dest.read_bytes()))
if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("usage: package.py new.zip")
    build(Path(sys.argv[1]))
