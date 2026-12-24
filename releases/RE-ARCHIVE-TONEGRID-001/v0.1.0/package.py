"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'tonegrid.py', 'reference.py', 'test_tonegrid.py', 'EXAMPLE.json', 'EXAMPLE-REPORT.json', 'GrayLedger-v0.1.0.zip', 'package.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.pgm', 'upstream/INVALID.pgm', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/grayledger.py', 'upstream/package.py', 'upstream/test_grayledger.py')
PINS={'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-REPORT.json': 'e0aa29e071632a8e19545a8d489ffd2fed57c0e146756038633580eef4b9545f', 'GrayLedger-v0.1.0.zip': '456ce3e5135fce14bb29e7172d194c9c5e05d1d53e7c89ccbbace49226072488', 'upstream/ACCEPTANCE.txt': '6f7bb0e1a8522ffa9ca9f8d7d3b6fda357b8e2c2b2e025d7d89aa75445587026', 'upstream/EXAMPLE-RESULT.json': '3fff425b962c6c62f7b8b4ef1164a3a3cffb6a9006f58a68d2eb19588f9ca2fd', 'upstream/EXAMPLE.pgm': 'd87851535bbbdd348162efac60e10ccddb0bcef33426b2b12740fff42bff6aa5', 'upstream/INVALID.pgm': '4fe74ab09fb1e6f732fc07d0d90efc5003e6db4a6cf58600a55775ac499d3d42', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': 'b7ef75d718faefa8ce64b6f40fadf4bd787a3eccf6288a87186073a071c26327', 'upstream/SHA256SUMS': '26d5678ece064dcfccf1a8894501ea7a66d0fb92b8b39fceb40c5c31ecca6ec9', 'upstream/TEST-RESULTS.txt': 'a1ef176c590bbefbb693c1151c2be8754e4eeba17fb930df35f9a3f5eabb2037', 'upstream/grayledger.py': '473e777c6e57dd4947d5942e0849d4b646ed6c0b0d8510e87e2a6c4cf66520f7', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/test_grayledger.py': 'bbb95ee9432c1104fc1a4060b81a266d7a9778b5fd620ab1c1a3c9f578ba06e0'}
REQUIRED=frozenset(('CITATION.cff', 'EXAMPLE-REPORT.json', 'EXAMPLE.json', 'GrayLedger-v0.1.0.zip', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'package.py', 'reference.py', 'test_tonegrid.py', 'tonegrid.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.pgm', 'upstream/INVALID.pgm', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/grayledger.py', 'upstream/package.py', 'upstream/test_grayledger.py'))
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
