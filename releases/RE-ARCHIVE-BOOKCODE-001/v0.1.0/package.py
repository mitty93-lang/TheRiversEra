"""Deterministic strict source distribution builder."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'bookcode.py', 'test_bookcode.py', 'EXAMPLE.json', 'EXAMPLE-PACKET.zip', 'BookIDReview-v0.1.0.zip', 'package.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/bookidreview.py', 'upstream/package.py', 'upstream/test_bookidreview.py')
REQUIRED=frozenset(('BookIDReview-v0.1.0.zip', 'CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'bookcode.py', 'package.py', 'test_bookcode.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/bookidreview.py', 'upstream/package.py', 'upstream/test_bookidreview.py'))
PINS={'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-PACKET.zip': 'cc9ae2dd6a4c2f1be8b7f6750af77453c22a240212d46744d9bad9db6923f685', 'BookIDReview-v0.1.0.zip': 'be50a0748b423a061a0e0210613c140a9f096ac7ec346a56b5ea2bd07215cee2', 'upstream/ACCEPTANCE.txt': '7b5ece2f59317481d37efb6bfff393b3af1b439baf2466024c8845f8d522c77b', 'upstream/EXAMPLE-RESULT.json': 'cee2bd98423a463c4a382b2d3c35e7b660ced8f010809d2794ebe5d5fd1183cf', 'upstream/EXAMPLE.json': '3fd0d0f0eae4f2c898219fe040906bd61d2a1860c7e7b04c5c2c2f9db3c96444', 'upstream/INVALID.json': 'f6108c421ad14f7923d19c916661e14d3a8c02e012444cae7b3a92fb78d49845', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': 'e1faf1ac0a98c33c21a82d8808415a5e926f3cecf22ef8d135800f260dd050d1', 'upstream/SHA256SUMS': '77ddd721b077d57b1983dddc97520f973465f59d217d613cd3584f4eb8460bd3', 'upstream/TEST-RESULTS.txt': 'feabb4add9e2ca3374e538560634d1ec97dc4f4ce89aab12f3d726e36ea9b2f6', 'upstream/bookidreview.py': '3f1028a969e4f085701e813ba214ca734e19ef025f26736c1a682325db7c6c3b', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/test_bookidreview.py': 'cf652d882a1c00892ab0e9194c481114f4e3582650c7f379652c8dabce90aefe'}
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip" or not dest.parent.is_dir():raise ValueError("fresh ZIP destination required")
    if len(NAMES)!=25 or set(NAMES)!=REQUIRED or not set(PINS)<=set(NAMES):raise ValueError("invalid required distribution inventory")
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
