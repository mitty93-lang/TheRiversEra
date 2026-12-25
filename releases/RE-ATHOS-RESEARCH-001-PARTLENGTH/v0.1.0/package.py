"""Deterministic exact distribution package."""
from pathlib import Path
import hashlib,sys,zipfile
R=Path(__file__).resolve().parent
NAMES=('CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'PartitionWitness-v0.1.0.zip', 'README.md', 'TEST-RESULTS.md', 'package.py', 'partlength.py', 'test_partlength.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/package.py', 'upstream/partitionwitness.py', 'upstream/test_partitionwitness.py')
PINS={'EXAMPLE-PACKET.zip': 'b9b5b245eb6acbf5bdf7aef45411550adaa156ca204006f8f6652c5b547a2678', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'PartitionWitness-v0.1.0.zip': 'a8b3282a534ff4468922ef29c1b24aec38170db44f9dd2078507597cd07bdd7a', 'upstream/ACCEPTANCE.txt': '01d8bba446ac7c66a9d69625ccffd81ba77640936ea62449209899f1672e3a9c', 'upstream/EXAMPLE-RESULT.json': '2fbd811a46a9e5f812a02685dca435f807f73bf0170a689f7b0f966e1336820b', 'upstream/EXAMPLE.json': '491f28b0c0d1a72fa7fd474168f02e25ba20b9f5415934b5879fab372b9f343b', 'upstream/INVALID.json': 'a1b15f07489829315d4176b6c49e6fb65becb378e93f3007e0e39b012dff5ff1', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': '7e16b743a0c57d4b3f6c6178cd2f6c743f667102e204daa3a9d5455d3445552d', 'upstream/SHA256SUMS': '52860cc7df0288534b0440ccc1e2218c181a9c3a7be5d572713a8b037fb77a56', 'upstream/TEST-RESULTS.txt': 'edb4e2159c923ea45a32656078835cdf531c3d7b414c670dd786978875cb0678', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/partitionwitness.py': '43ca6b0d1b7a75893f464a62c24d690a3eaade96540b31b46083b05fbb830791', 'upstream/test_partitionwitness.py': '010d02a174dc684869e39a054e1560033963cf9547d08d507fc93d9107c17501'}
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
