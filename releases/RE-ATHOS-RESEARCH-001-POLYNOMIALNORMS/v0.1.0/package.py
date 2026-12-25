"""Deterministic exact distribution package."""
from pathlib import Path
import hashlib,sys,zipfile
R=Path(__file__).resolve().parent
NAMES=('CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'OrthogonalWitness-v0.1.0.zip', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'package.py', 'polynomialnorms.py', 'test_polynomialnorms.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/orthogonalwitness.py', 'upstream/package.py', 'upstream/test_orthogonalwitness.py')
PINS={'EXAMPLE-PACKET.zip': 'fac2dc058a9a02c5f607211984640a13e3a8fea88aa9d39427ab5b3667e175fc', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'OrthogonalWitness-v0.1.0.zip': 'c22f3021ef8aff9642e9da0474e0f7dcbfa98317e6d047b20a1fd5065bd9a6e3', 'upstream/ACCEPTANCE.txt': '262fa35e6af34fb5897e7a4bbbbacbdc1709b74a90d9b1d0ee6b0d402533bd9b', 'upstream/EXAMPLE-RESULT.json': '8010094ccf80a319372ba8a9b159b9c6c2a0be27afe9b5a437266eed739d82e4', 'upstream/EXAMPLE.json': '9fb875922d98831a8323dd9714c91f30cfaf561b378dc22fd43145d3c95d6e76', 'upstream/INVALID.json': '00482eff690c5429ddee9f63c162b03982bce0020af02ff7e34a250c81ab8a37', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': '54324c3c21b627ada8f730ba6ed34cd9f14c6e3b00ef38b3c16de57620a064ea', 'upstream/SHA256SUMS': '19164fe9e80b78fa4447e2caf017332b9853f11e40ba23e1c6897128a27c7092', 'upstream/TEST-RESULTS.txt': '869ea8047d0ae89dddb808470175fa3bdce5d6007a92e195f2d7e7e762e1f49f', 'upstream/orthogonalwitness.py': '9cdbd0317fafd3b506edee635c34dd6f248ac9b237d1f60d8838dc5203864502', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/test_orthogonalwitness.py': '4617266f6e0be3a06f28bdc2a043aabf8273ecdab8ac7693b646fa9e4f8049b5'}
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
