"""Deterministic exact distribution package."""
from pathlib import Path
import hashlib,sys,zipfile
R=Path(__file__).resolve().parent
NAMES=('CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NFCInventory-v0.1.0.zip', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'normalizationcards.py', 'package.py', 'test_normalizationcards.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-CONFORMANCE.json', 'upstream/EXAMPLE-RESULT.json', 'upstream/FULL-CONFORMANCE.json', 'upstream/INDEPENDENT-RESULT.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/inventory.json', 'upstream/nfcinventory.py', 'upstream/package.py', 'upstream/test_nfcinventory.py', 'upstream/vectors.txt')
PINS={'EXAMPLE-PACKET.zip': 'd2786427fd90e5762925b3d6cb8f19a6d28643350d87ebd502abcaa540e8cf66', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'NFCInventory-v0.1.0.zip': '6466d21970b5378809d60280afd58e1e061096818cce6790caadfc14dc0f9395', 'NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/ACCEPTANCE.txt': '5c7c9341debad5473d6f8c7a6040f8c706c09b4328d3d107745e3ba12a94923c', 'upstream/EXAMPLE-CONFORMANCE.json': 'da6b4ffa03bcd9ab6c2269f0f31c423c8ca7270b7748f198839d7ed8646c0839', 'upstream/EXAMPLE-RESULT.json': 'c7b5f9f8d90e728125f6cd0f8bb73dc4b352a4e0c896062ad100edabc9ff26ba', 'upstream/FULL-CONFORMANCE.json': 'b31884f0b1c9c376b1820092aef61bcea7694849264b13bd6994689e9738e4bc', 'upstream/INDEPENDENT-RESULT.json': 'd68b597f295c11f80945999ad8ee8f458c291f0f0666680989b8dad5bd5ff758', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': 'a698837851745e93f6928d40cbca4454fc2488ed1a3906782b07787e640c5456', 'upstream/SHA256SUMS': '78ff1318b980f4e384a946c4dbc46e9100f27b43570a62f54558ef0156ae6ad8', 'upstream/TEST-RESULTS.txt': '367cda899270ea48c11dc66055e491f5d01a01d81f762f0326cb821d9ecc3b09', 'upstream/inventory.json': '45d9b978f4a34386aedfd01df2c81080e8db8c3fddd105e706a2aa1c01d8f71d', 'upstream/nfcinventory.py': 'dd481e2dc730811a399c864e5601798e4a0d4c5f7f30242f95564803e327c9f3', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/test_nfcinventory.py': 'c73fa107b2d29c18f8e5a3247e4b8dbd8e1440b98aa682dc466ff4d9b8d3b471', 'upstream/vectors.txt': '24db7cf8dceb97da06a48befee3e5bdc6c8a8973f1859f7c140aba8614dbb89a'}
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip":raise ValueError("fresh ZIP required")
    if len(NAMES)!=len(set(NAMES)) or len(NAMES)!=28 or not set(PINS)<=set(NAMES):raise ValueError("invalid fixed inventory")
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
