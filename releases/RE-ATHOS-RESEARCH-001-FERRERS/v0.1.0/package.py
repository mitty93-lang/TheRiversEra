"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'ferrers.py', 'reference.py', 'test_ferrers.py', 'EXAMPLE.json', 'EXAMPLE-REPORT.json', 'PartitionWitness-v0.1.0.zip', 'package.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/package.py', 'upstream/partitionwitness.py', 'upstream/test_partitionwitness.py')
PINS={'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-REPORT.json': '09b10bad70ad3adfa58e1caaf503acfa1d0515676b76802880707ec0f959b8db', 'PartitionWitness-v0.1.0.zip': 'a8b3282a534ff4468922ef29c1b24aec38170db44f9dd2078507597cd07bdd7a', 'upstream/ACCEPTANCE.txt': '01d8bba446ac7c66a9d69625ccffd81ba77640936ea62449209899f1672e3a9c', 'upstream/EXAMPLE-RESULT.json': '2fbd811a46a9e5f812a02685dca435f807f73bf0170a689f7b0f966e1336820b', 'upstream/EXAMPLE.json': '491f28b0c0d1a72fa7fd474168f02e25ba20b9f5415934b5879fab372b9f343b', 'upstream/INVALID.json': 'a1b15f07489829315d4176b6c49e6fb65becb378e93f3007e0e39b012dff5ff1', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': '7e16b743a0c57d4b3f6c6178cd2f6c743f667102e204daa3a9d5455d3445552d', 'upstream/SHA256SUMS': '52860cc7df0288534b0440ccc1e2218c181a9c3a7be5d572713a8b037fb77a56', 'upstream/TEST-RESULTS.txt': 'edb4e2159c923ea45a32656078835cdf531c3d7b414c670dd786978875cb0678', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/partitionwitness.py': '43ca6b0d1b7a75893f464a62c24d690a3eaade96540b31b46083b05fbb830791', 'upstream/test_partitionwitness.py': '010d02a174dc684869e39a054e1560033963cf9547d08d507fc93d9107c17501'}
REQUIRED=frozenset(('CITATION.cff', 'EXAMPLE-REPORT.json', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'PartitionWitness-v0.1.0.zip', 'README.md', 'TEST-RESULTS.md', 'ferrers.py', 'package.py', 'reference.py', 'test_ferrers.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/package.py', 'upstream/partitionwitness.py', 'upstream/test_partitionwitness.py'))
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
