"""Deterministic exact distribution package."""
from pathlib import Path
import hashlib,sys,zipfile
R=Path(__file__).resolve().parent
NAMES=('CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'RowDocket-v0.1.0.zip', 'TEST-RESULTS.md', 'package.py', 'rowboundarycards.py', 'test_rowboundarycards.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.csv', 'upstream/INVALID.csv', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/package.py', 'upstream/rowdocket.py', 'upstream/test_rowdocket.py')
PINS={'EXAMPLE-PACKET.zip': '866db80c6dea9169edcc324668ffa3c4d04066f161d4583eca1f4312d6850ffe', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'RowDocket-v0.1.0.zip': '361cc7f9d6c14492f898d3c60dc20a9a778811b82d6d3841ba1190e4077634d9', 'upstream/ACCEPTANCE.txt': 'cd2d9407334296327c4fad5671cafa2261a4232029b90fc7e3da1961d5f48afe', 'upstream/EXAMPLE-RESULT.json': '719cde880fd8e72592d4ffd9d7612dafba4caa4db98c9d8931e66573ac329476', 'upstream/EXAMPLE.csv': '2cdad023a72dd7d833df1bc4bdc295a17f2d084a13eb4eca93433f2aa96df8e5', 'upstream/INVALID.csv': '9f01176b8d625bbd93f6b3af78180aa3672b047e23a4eb078de50a464d5a0b8a', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': '86a2f6bf35c95c13b111965ba1c5dc339f3872ca8b974a404976002c0cb9598c', 'upstream/SHA256SUMS': '4cdbe8b56706dd4fc1fdf01b325a47e1ce16dd1be470fc008bfd509f6f300d39', 'upstream/TEST-RESULTS.txt': 'c51c3c619a3bcf32267e7cc9af6ba67ddf8b76cfddba13a06153cf966a2500fa', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/rowdocket.py': '12082a7aa3f976bf953f83330dbdd0b7aa846c20ead87e8f1cc89d05bf089390', 'upstream/test_rowdocket.py': '6cd065308343881417e019d61560f273db113829cd1743082a8b6c5c8c6fd776'}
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
    m=R/"SHA256SUMS"
    if m.is_symlink() or not m.is_file() or not m.resolve().is_relative_to(R):raise ValueError("manifest must be a regular local file")
    if m.read_bytes()!=manifest:raise ValueError("manifest inventory/hash mismatch")
    data["SHA256SUMS"]=manifest
    with zipfile.ZipFile(dest,"x") as z:
        for k,v in sorted(data.items()):
            i=zipfile.ZipInfo(k,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16;z.writestr(i,v,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    print(sha(dest.read_bytes()))
if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("usage: package.py new.zip")
    build(Path(sys.argv[1]))
