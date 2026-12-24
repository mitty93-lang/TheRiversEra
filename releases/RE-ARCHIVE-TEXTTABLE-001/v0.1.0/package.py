"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'texttable.py', 'reference.py', 'test_texttable.py', 'EXAMPLE.json', 'EXAMPLE-PACKET.zip', 'RowDocket-v0.1.0.zip', 'package.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.csv', 'upstream/INVALID.csv', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/package.py', 'upstream/rowdocket.py', 'upstream/test_rowdocket.py')
PINS={'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-PACKET.zip': '9cd52613476b5788148664abdb8ac8a73bf4b134d4f8d2154312cd4ea5d81d5e', 'RowDocket-v0.1.0.zip': '361cc7f9d6c14492f898d3c60dc20a9a778811b82d6d3841ba1190e4077634d9', 'upstream/ACCEPTANCE.txt': 'cd2d9407334296327c4fad5671cafa2261a4232029b90fc7e3da1961d5f48afe', 'upstream/EXAMPLE-RESULT.json': '719cde880fd8e72592d4ffd9d7612dafba4caa4db98c9d8931e66573ac329476', 'upstream/EXAMPLE.csv': '2cdad023a72dd7d833df1bc4bdc295a17f2d084a13eb4eca93433f2aa96df8e5', 'upstream/INVALID.csv': '9f01176b8d625bbd93f6b3af78180aa3672b047e23a4eb078de50a464d5a0b8a', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': '86a2f6bf35c95c13b111965ba1c5dc339f3872ca8b974a404976002c0cb9598c', 'upstream/SHA256SUMS': '4cdbe8b56706dd4fc1fdf01b325a47e1ce16dd1be470fc008bfd509f6f300d39', 'upstream/TEST-RESULTS.txt': 'c51c3c619a3bcf32267e7cc9af6ba67ddf8b76cfddba13a06153cf966a2500fa', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/rowdocket.py': '12082a7aa3f976bf953f83330dbdd0b7aa846c20ead87e8f1cc89d05bf089390', 'upstream/test_rowdocket.py': '6cd065308343881417e019d61560f273db113829cd1743082a8b6c5c8c6fd776'}
REQUIRED=frozenset(('CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'RowDocket-v0.1.0.zip', 'TEST-RESULTS.md', 'package.py', 'reference.py', 'test_texttable.py', 'texttable.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.csv', 'upstream/INVALID.csv', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/package.py', 'upstream/rowdocket.py', 'upstream/test_rowdocket.py'))
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip" or not dest.parent.is_dir():raise ValueError("fresh .zip destination required")
    if len(NAMES)!=26 or set(NAMES)!=REQUIRED or not set(PINS)<=set(NAMES):raise ValueError("invalid manifest allowlist")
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
