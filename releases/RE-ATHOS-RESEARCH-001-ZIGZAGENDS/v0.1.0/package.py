"""Strict deterministic source package."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('CITATION.cff', 'EXAMPLE-REPORT.json', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'ZigzagWitness-v0.1.0.zip', 'package.py', 'test_zigzagends.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/package.py', 'upstream/test_zigzagwitness.py', 'upstream/zigzagwitness.py', 'zigzagends.py')
PINS={'EXAMPLE-REPORT.json': '2b30b489d6b8cadb5a5012f6909731f810768fc218658c898ebebf5e4ac071c7', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'ZigzagWitness-v0.1.0.zip': '1813496cd9675ff1ee538b2fcdde000e4a02d05040c07110d26a3786c9ab5260', 'upstream/ACCEPTANCE.txt': '919dadeb06939f4c286aa3ad932234059bc646da5b0310b0e15d230e970a5a11', 'upstream/EXAMPLE-RESULT.json': 'c4a807e255793fb6631796bed71baee8f0e537221788fdbcdda71bf51fa8f577', 'upstream/EXAMPLE.json': '12a9cc1a890c871b80d5ad5c2fd886d8a4bed3e2dfe37657bce9f1cc86d5e3a2', 'upstream/INVALID.json': '52fd7f396e7c096ae9ab4ff2e04fc14fdfee11a5ead7206a1f3f2cf4dc0281b4', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': '3dc665070783bf518719b077bf2b295bcc3e16847a3bd8f1df21492b92f37054', 'upstream/SHA256SUMS': '9cdf370ba726fa0a8f7dc7c8339343e9a502969b74628735035fd8a0b2462aeb', 'upstream/TEST-RESULTS.txt': '695248169bd0d0c436c010a584ed29934cde023f56b54e6e4c9317af5a59f6a6', 'upstream/test_zigzagwitness.py': '0850811d24862322398f37a8a080e509eea2968532c5b7d4aed7a6ab15cb119a', 'upstream/zigzagwitness.py': '065f1969b44200fd624cb94df951bd97481b9fa3be710dbae8d7d7d43b498c0e', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747'}
REQUIRED=frozenset(('CITATION.cff', 'EXAMPLE-REPORT.json', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'ZigzagWitness-v0.1.0.zip', 'package.py', 'test_zigzagends.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.json', 'upstream/INVALID.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/package.py', 'upstream/test_zigzagwitness.py', 'upstream/zigzagwitness.py', 'zigzagends.py'))
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip" or not dest.parent.is_dir():raise ValueError("fresh .zip destination required")
    if len(NAMES)!=25 or set(NAMES)!=REQUIRED or not set(PINS)<=set(NAMES):raise ValueError("invalid manifest allowlist")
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
