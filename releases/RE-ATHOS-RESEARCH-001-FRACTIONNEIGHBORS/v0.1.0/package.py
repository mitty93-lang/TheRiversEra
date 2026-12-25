"""Deterministic exact distribution package."""
from pathlib import Path
import hashlib,sys,zipfile
R=Path(__file__).resolve().parent
NAMES=('CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'FareyWitness-v0.1.0.zip', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'fractionneighbors.py', 'package.py', 'test_fractionneighbors.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/fareywitness.py', 'upstream/package.py', 'upstream/test_fareywitness.py')
PINS={'EXAMPLE-PACKET.zip': '7f957ed0d8ad4b6adfdd4beb980eb7cb67aab197b252ee70f9806c744e5846c6', 'FareyWitness-v0.1.0.zip': 'eba996586041efa57250fbc6849b4811f5096a88c4f991589965fcff45df62d7', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/ACCEPTANCE.txt': '34759d21238c2a141df049997dd11c367929fb55b1db747afff47643728e63b3', 'upstream/EXAMPLE-RESULT.json': '66bfd5f5d92c0ad1cb2c57436101494e3c2a82b663e59fe4da14aeab5eac331b', 'upstream/EXAMPLE.json': 'b5d6572d0ed0b46acd89aaf16528394334aaddf8adeb10dbc716e9bafacc5eb8', 'upstream/INVALID.json': 'd0b2b4c14a7678c7d5400e0ace4e33bfd3518b8d8c04978213fddfb322e20a46', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': '143df854182607469484d3448ec5aea98a94ed2a35cd2665bcb7be5770236561', 'upstream/SHA256SUMS': 'fc8210eb7db8c0608961b76c0bd66200a453ebe841fd783e255ac20bfe2cb33b', 'upstream/TEST-RESULTS.txt': '6058275ee7bf0a44343ad16e899b627f0de51a55111a7cb6a3182a3cce46e652', 'upstream/fareywitness.py': 'c1b3af97e8716650a4b00c7ff6ec91abb37d2d8e9e9c5ee37eb750374fc22ef7', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/test_fareywitness.py': '824ab181a94e8198b67e4268c3190feaa17fbf955b8bb6c59cc7c9598ed1cdbc'}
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
