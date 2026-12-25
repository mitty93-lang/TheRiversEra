"""Deterministic exact distribution package."""
from pathlib import Path
import hashlib,sys,zipfile
R=Path(__file__).resolve().parent
NAMES=('CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'QuantileBench-v0.1.0.zip', 'README.md', 'TEST-RESULTS.md', 'package.py', 'percentilecards.py', 'test_percentilecards.py', 'upstream/EXAMPLE-RESULT.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/package.py', 'upstream/quantilebench.py', 'upstream/test_quantilebench.py')
PINS={'EXAMPLE-PACKET.zip': 'dba525886d66af8365190c1f9f575d83c627b6f05f4bb3bf62eadc61d6eccc8d', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'QuantileBench-v0.1.0.zip': 'b8c09042e75562fd31033a35a298abed51679cee46e1779a0e5790264146d23d', 'upstream/EXAMPLE-RESULT.json': '7eb9c40492458e6a298d4fd7bce95ce85e07fa136a71fc5449769de948474634', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': 'b4486d2ad1f3a47148b09412340ab7cae7e72787004e6dad0ee9ba044191fe1f', 'upstream/SHA256SUMS': 'e4b5eb50ffe202bcaa63c43041eb06d11ecdc77eeeae0c0da0c3e38c416d126a', 'upstream/TEST-RESULTS.txt': '07cb537a91a7af3fc59bc0794ea7fcb04ab239454055b18828954172a821a5ec', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/quantilebench.py': '524ae2b74b557e0a92bc90e139c7234f57549b7102d05ab4edb75f770d7eef7b', 'upstream/test_quantilebench.py': '1b644dca416fec5fd591d2f0b731d8264139ee4ba9385f301ff78e8e55d89b46'}
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip":raise ValueError("fresh ZIP required")
    if len(NAMES)!=len(set(NAMES)) or len(NAMES)!=22 or not set(PINS)<=set(NAMES):raise ValueError("invalid fixed inventory")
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
