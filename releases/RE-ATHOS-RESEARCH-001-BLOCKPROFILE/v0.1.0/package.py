"""Strict deterministic source package."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('BlockWitness-v0.1.0.zip', 'CITATION.cff', 'EXAMPLE-REPORT.json', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'blockprofile.py', 'package.py', 'test_blockprofile.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/blockwitness.py', 'upstream/package.py', 'upstream/test_blockwitness.py')
PINS={'BlockWitness-v0.1.0.zip': '99549b122af25bf429a83b9be300a5137e069106cd7a72a34888ec450899656e', 'EXAMPLE-REPORT.json': '198e3a01487b39f8bd63548c8b0a87213658500e290bbc30d16823e4abb6bf7d', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'upstream/ACCEPTANCE.txt': '11c372df558ab1e1d07a42ef82678ec5f312f8fa15ebc4b95bdb9f468c0877c9', 'upstream/EXAMPLE-RESULT.json': '674dea7a03762e8b76ec8b2c1bd6ef7b5e4ed67dda35b3ebaaeee4f523cd520a', 'upstream/EXAMPLE.json': '9d4800ac14ee4a6f8bb12e6eeab2fb3df9cdf4da32fa5b97121510e5bd3cd2a1', 'upstream/INVALID.json': '065bc6b4fd837639ac05e57ccb350649881634567212cf6a256b5dfa0ad15be5', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': '062993c73960010e83e1ef1a117eb0e0559ffc6222784fcf0982cae6c0267715', 'upstream/SHA256SUMS': '3d09f183fb57089a5f85f61bb7e690d67ce82be5caa1b44fec418b0d5d9df13a', 'upstream/TEST-RESULTS.txt': '016a2c3a3b912da7fc2dd24fb2752bf041cb4c3eee2b1420b715293d032daa95', 'upstream/blockwitness.py': 'ad07649b014db3836ff8f74ac505dd5a5bee0a94e8b911e6f48538068becff32', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/test_blockwitness.py': '8918795810d5bb745a1d435c294c13bf101ad17a43a5377c767b02e485f21509'}
REQUIRED=frozenset(('BlockWitness-v0.1.0.zip', 'CITATION.cff', 'EXAMPLE-REPORT.json', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'blockprofile.py', 'package.py', 'test_blockprofile.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/blockwitness.py', 'upstream/package.py', 'upstream/test_blockwitness.py'))
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip" or not dest.parent.is_dir():raise ValueError("fresh .zip destination required")
    if len(NAMES)!=25 or set(NAMES)!=REQUIRED or not set(PINS)<=set(NAMES):raise ValueError("invalid manifest allowlist")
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
