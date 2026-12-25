"""Deterministic exact distribution package."""
from pathlib import Path
import hashlib,sys,zipfile
R=Path(__file__).resolve().parent
NAMES=('CITATION.cff', 'CrossRatioWitness-v0.1.0.zip', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'package.py', 'ratioorder.py', 'test_ratioorder.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/crossratiowitness.py', 'upstream/package.py', 'upstream/test_crossratiowitness.py')
PINS={'CrossRatioWitness-v0.1.0.zip': '7520d3cf7a6b015442ecdb9bfa098c2b49462e3d3d18e384f2b44375d9131fd7', 'EXAMPLE-PACKET.zip': '381ff124d471c7063ecd9ef181c0b163e0e948fe7c879e982a2c4483463c8fbd', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/ACCEPTANCE.txt': '2b4df4781eb4e0b950afa10f43a84aed02d991bed943bb952e98798403603434', 'upstream/EXAMPLE-RESULT.json': '513de72a399bcbaf02743c3f505c2c7b2e12fc3c05caa644cd14187507be5450', 'upstream/EXAMPLE.json': '542ae830079a3678cfd0d915d4e14df230432484fc7c5aa01e4bac0f0c5ca350', 'upstream/INVALID.json': '9637b9a6ff0fd7fd46dc9974096a03f94dac5846c845a44c5e663c9041527650', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': '5fb1c16818d78461882fae3fa561ffba44ae99fb46ffe7317190a7e5e2c407cc', 'upstream/SHA256SUMS': '2ca608584d85c669ef4df51c155baadcf3fd067e261899bc4f0ebcafce90c8cd', 'upstream/TEST-RESULTS.txt': '41cee9cc70f8e2902ff4277cf9577cbdf05c130cf7652490990fd48efa2e4859', 'upstream/crossratiowitness.py': '1d0dc04f4c33e71c14bbec50e9ac95c6032e93fcb899f1feb42d228dc633dc38', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/test_crossratiowitness.py': 'b99458b76608c5bc8b246ff9cb5437da0bfaa984bf4d506ba7b4e609b1397c15'}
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
