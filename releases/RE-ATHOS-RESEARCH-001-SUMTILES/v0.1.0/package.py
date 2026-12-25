"""Deterministic exact distribution package."""
from pathlib import Path
import hashlib,sys,zipfile
R=Path(__file__).resolve().parent
NAMES=('CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'MassConvolution-v0.1.0.zip', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'package.py', 'sumtiles.py', 'test_sumtiles.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/massconvolution.py', 'upstream/package.py', 'upstream/test_massconvolution.py')
PINS={'EXAMPLE-PACKET.zip': '954bb4c297696ef43adea5daa5326e653e1e173eb6319ab8c5f2d0f29b83d9e9', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'MassConvolution-v0.1.0.zip': 'e772c5c3e1129c774b41f404c68bb6380817c079d32a819280246b4b0fb7b22c', 'NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/ACCEPTANCE.txt': '19187226802e4b2a5342d8502b20dc4bb937cbb8ff88ff96790139a4ab6c5f44', 'upstream/EXAMPLE-RESULT.json': '330d9d6d011d06782e7da2f3ed141f86570452ae82db1c1707151936d972d71c', 'upstream/EXAMPLE.json': 'f0619c6859995f98871f3f3190cde966fbd167c127e5b393bcddfbde2e88974f', 'upstream/INVALID.json': '059aa17b2a6f7b53778aeec4ab175b2af3d975fcde17c9bb74d6472338e2c9b6', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': '52227101edec772f97b9a15f85f2f7d91942c146b4799249d140ace0b80a4fc1', 'upstream/SHA256SUMS': '2e43a3285b5e4e18be56e968fcd868d39bd70cccce95e9b5499825251d2a0039', 'upstream/TEST-RESULTS.txt': '1e91c57889014d9ff86cd688d663424b18034e11527110aa22b3037c5ae8cd74', 'upstream/massconvolution.py': '74b2b6815f996ef423e7353590ea062c910a5fa5e4d7792e74029232375c82bd', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/test_massconvolution.py': '765e175b21984622f72d347112d78cbc60de75ba76eecda8e6a3dfc75d58ed82'}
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
