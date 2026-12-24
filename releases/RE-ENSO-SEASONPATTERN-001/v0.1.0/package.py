"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'seasonpattern.py', 'reference.py', 'test_seasonpattern.py', 'EXAMPLE.json', 'EXAMPLE-REPORT.json', 'SeasonWeave-v0.1.0.zip', 'package.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/INDEPENDENT-WARM.txt', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/oni-1996-1999.txt', 'upstream/package.py', 'upstream/seasonweave.py', 'upstream/test_seasonweave.py')
PINS={'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-REPORT.json': '05fe925d7e7a97077c4dcf0571a7682379484a1b6eb51e993198c39afdd893b2', 'SeasonWeave-v0.1.0.zip': 'e9862be88ac5f5beb439bfce296dc8ad6e0cf42003f37b2b9591ba1720b11d17', 'upstream/ACCEPTANCE.txt': 'da43d4e00375b99e5325742a01e53ebc6066130cbb91e0542ded2f719d43bbb9', 'upstream/EXAMPLE-RESULT.json': '6bd4d3960d2aacd243c85ce06751322fb55b20daedaf9e57d801a77159b48bf9', 'upstream/INDEPENDENT-WARM.txt': 'b4291692acd60678fc94fde00a099bc9716d00533b064691dd0351388afab525', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': 'e0a7d36d4ce0b3c8ca037040c674caf854626bd2b512bef1383dd8e141ad667d', 'upstream/SHA256SUMS': '912d2fc3249139a70595561b8cfa57ea43a841b2b2c6b831e68b5e544b2f5bbb', 'upstream/TEST-RESULTS.txt': 'c3f637970a2df537433a3ba692e102319569cc643dcec2878a7e665302ba5304', 'upstream/oni-1996-1999.txt': '2153c9ae0d1cfd5de5d2eb6e67be26fff3e41799eb14c1bf63d3f797c0b1edc6', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/seasonweave.py': '727e811c1eeafe78a14d7bf5e7bb44a6a4f6c31a2480b4d82a4237ea07e80026', 'upstream/test_seasonweave.py': 'd6f8f71c5acbdc189c23a86cf8e2faa6aa0430b0e6049cd9577fce1c931bc4f1'}
REQUIRED=frozenset(('CITATION.cff', 'EXAMPLE-REPORT.json', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'SeasonWeave-v0.1.0.zip', 'TEST-RESULTS.md', 'package.py', 'reference.py', 'seasonpattern.py', 'test_seasonpattern.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/INDEPENDENT-WARM.txt', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/oni-1996-1999.txt', 'upstream/package.py', 'upstream/seasonweave.py', 'upstream/test_seasonweave.py'))
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip" or not dest.parent.is_dir():raise ValueError("fresh .zip destination required")
    if len(NAMES)!=26 or set(NAMES)!=REQUIRED or not set(PINS)<=set(NAMES):raise ValueError("invalid manifest allowlist")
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
