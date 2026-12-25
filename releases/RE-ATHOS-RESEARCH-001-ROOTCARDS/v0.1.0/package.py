"""Deterministic exact distribution package."""
from pathlib import Path
import hashlib,sys,zipfile
R=Path(__file__).resolve().parent
NAMES=('CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'RootWitness-v0.1.0.zip', 'TEST-RESULTS.md', 'package.py', 'rootcards.py', 'test_rootcards.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/package.py', 'upstream/rootwitness.py', 'upstream/test_rootwitness.py')
PINS={'EXAMPLE-PACKET.zip': 'f6e96fff5b4aea398e0840644bb876a4637576660616109088917f6b070360f5', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'RootWitness-v0.1.0.zip': '61f4ddad90a65b6a9d3dd6bb0fe021137d6bff98762f70871675e681c97d3f78', 'upstream/ACCEPTANCE.txt': '5fdeee1e9c8a7b1355bcd2c244b5e9fa5b1a8f39c717eb963754d845ca3a5433', 'upstream/EXAMPLE-RESULT.json': 'deaa94549dfad758e636fd3b2c8932a5bc3320b4d38ad72e5417be62cc1186ef', 'upstream/EXAMPLE.json': '1b3e903404ed5987e49ee022a3264b485ac6432f9b0c7bb9d779f437f71e72c5', 'upstream/INVALID.json': '9e407cf73c4aefdf8e7fdfd5be451fc4a9a78efd8003ef845dcd2c32af1988bd', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': 'd23c4e3fa3d4998a653c75235e5164e833e85753ab69c092e279e622b9c1f5e3', 'upstream/SHA256SUMS': '2bfc950c1701726975b4dbcfa6098186ea8c1db23b42b22b78ffa0122918ebf8', 'upstream/TEST-RESULTS.txt': 'bbd21010222fc9a70194dfbd9a19751537c8d29023915259f33a678eb9ef6173', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/rootwitness.py': 'a333bda963b2ff4da9bff151169a8d6743071efadc26e97b51852a39909aca3d', 'upstream/test_rootwitness.py': '1a29af62fb739dd6e572b6057df6de11b0a9dacbf7a13d2102af9716d6ac4f20'}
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
