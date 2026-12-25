"""Deterministic exact distribution package."""
from pathlib import Path
import hashlib,sys,zipfile
R=Path(__file__).resolve().parent
NAMES=('CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'MedianInterval-v0.1.0.zip', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'mediantrace.py', 'package.py', 'test_mediantrace.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/medianinterval.py', 'upstream/package.py', 'upstream/test_medianinterval.py')
PINS={'EXAMPLE-PACKET.zip': '0f6cf16c4e8bb00a590ce26226feb6d6724a745dc9c465444849411757795d49', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'MedianInterval-v0.1.0.zip': 'f5ccaa442a0a05053e3d6b7ed2429971be7ae082cc97eb1fcb2f80379fead0db', 'NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/ACCEPTANCE.txt': '6058311997f5dfda904bc1293ed94d9f375445eb745361fbde4607b940d7e856', 'upstream/EXAMPLE-RESULT.json': '2d111f0302cf3f8576a68c6e40978386a0854754547fd64d7883a3a0afcfe245', 'upstream/EXAMPLE.json': '260b73987081b4d8fd5b51d53316aef2e53646efd74e636a532f7518a954cb7a', 'upstream/INVALID.json': 'e6829433f2d6182ba5de4d35622f5919e660de7450e56d2bddb7e15d3d49ceaa', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': '1f72ab49ae9f51d070ce87e836328f2f05cdbbc6ea46567f4eca4aea902fd94b', 'upstream/SHA256SUMS': 'c627259b0f19dfe7e3535303469c0a102358011fde5be2258095f28fb5f1b68b', 'upstream/TEST-RESULTS.txt': '9215f7ddf46c8e12a17748c88228c5baecf06f4db3bc33a5752b62087c9186d2', 'upstream/medianinterval.py': '6b9a4a87942acd1b0dedb88d3c7e542a560b7ecd3e4165d119f4dfadc250e37b', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/test_medianinterval.py': '9f082a733861cd631ee1cd181cb8dc8cc579481bc475444e4b6b22bac1e3c97e'}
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
