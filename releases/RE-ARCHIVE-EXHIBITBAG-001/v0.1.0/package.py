"""Deterministic strict source distribution builder."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'exhibitbag.py', 'test_exhibitbag.py', 'EXAMPLE.json', 'EXAMPLE-BAG.zip', 'BagDocket-v0.1.0.zip', 'package.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.zip', 'upstream/INVALID.zip', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/bagdocket.py', 'upstream/package.py', 'upstream/test_bagdocket.py')
REQUIRED=frozenset(('BagDocket-v0.1.0.zip', 'CITATION.cff', 'EXAMPLE-BAG.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'exhibitbag.py', 'package.py', 'test_exhibitbag.py', 'upstream/ACCEPTANCE.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/EXAMPLE.zip', 'upstream/INVALID.zip', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/bagdocket.py', 'upstream/package.py', 'upstream/test_bagdocket.py'))
PINS={'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-BAG.zip': 'd6805aae75624f777290577373c98194ebe6fb495f3f5ed2d435b7b3ff7bbf84', 'BagDocket-v0.1.0.zip': '8a323403e6997f95804b68e272a0d1f843105b979769a273b4a790ae7cb67f14', 'upstream/ACCEPTANCE.txt': '5ba0e495d02fe4a3b65bcbad167cef77c728c136b8c658a37b84af02fdd161d5', 'upstream/EXAMPLE-RESULT.json': '5373ce3540e90d8fcd6492e51a665d29942bd5dc00a7908dd6232580f6223f43', 'upstream/EXAMPLE.zip': 'd2f1fd65d96c3dec5d82329f55cb9537be44fee946f20598737c50e1aaa96346', 'upstream/INVALID.zip': 'abc7f6910990d00d158996e93fb63b463d7d144e7c30429e5101e777d869a919', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': '6abae647afb24aa7947bb3b2d14cc31015e4ba3747480888206d5ca95f3eea2c', 'upstream/SHA256SUMS': '4134bbf9246e4375a37088d89a56cf012b2e17c99c87804f9bb61f50233b4a23', 'upstream/TEST-RESULTS.txt': '85ea48e2adf7a6ca776a9d2778e75cfa80bed2c72ff5c1c79e785fe788a57ac2', 'upstream/bagdocket.py': 'e1ca5db3d2d686b4904aa67098cc1f6da71110752c8cb5099caf84aa75eb9e97', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/test_bagdocket.py': '765e210c06c868e63e1b874cf998d8504723b11de6bb9a7ef3803de52345b0a7'}
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip" or not dest.parent.is_dir():raise ValueError("fresh ZIP destination required")
    if len(NAMES)!=25 or set(NAMES)!=REQUIRED or not set(PINS)<=set(NAMES):raise ValueError("invalid required distribution inventory")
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
