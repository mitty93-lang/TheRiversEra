"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=('README.md', 'PROVENANCE.md', 'NOTICE', 'CITATION.cff', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'TEST-RESULTS.md', 'outlinecraft.py', 'test_outlinecraft.py', 'EXAMPLE.json', 'EXAMPLE-PACKET.zip', 'OutlineProof-v0.1.0.zip', 'package.py', 'upstream/EXAMPLE-RESULT.json', 'upstream/INDEPENDENT-CHECK.txt', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/OFFICIAL-BENCHMARK.json', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/benchmark_w3c.py', 'upstream/outlineproof.py', 'upstream/package.py', 'upstream/sample-after.html', 'upstream/sample-before.html', 'upstream/test_outlineproof.py', 'upstream/versions.py')
PINS={'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'EXAMPLE-PACKET.zip': 'f2ea8efe465d67ea961fecb1f85668382f4d51bed7035372b9121621ef3e1e91', 'OutlineProof-v0.1.0.zip': '20954b5715f0ddb024a9635b5d6a784266adec3488efc35734e646884ee4bdc3', 'upstream/EXAMPLE-RESULT.json': 'f33b863fa1f0ddfc069f533f52879c5c21740e92b55987f53a3185cc3fd5ef46', 'upstream/INDEPENDENT-CHECK.txt': 'e31f8a957f61cb918138b66f900db389a6cd4806665722be7bde28b08ee4718c', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/OFFICIAL-BENCHMARK.json': '319b39d2707f071561ee5459b666133a6e54855f82911d622429f9857f7abc66', 'upstream/README.md': 'dfe738c56fca7c946c5f3737e1425783bf42bb8bf5b73c8f59560694655920a4', 'upstream/SHA256SUMS': '54de554e9c5ba97d70609647a20ca5ed95dae77c9bb1b766e7d9e1639a18c1ef', 'upstream/TEST-RESULTS.txt': 'ee06f8fe1c29d65d7bd31627f5bbc2f33eb5b89fd9fffbeb43140566644757ae', 'upstream/benchmark_w3c.py': 'a6fe2711b9e134f16ee6598504bb2b41a56867da6267d8e1f1ea4bbbbf75fa7c', 'upstream/outlineproof.py': '54e3f31c81691d065a7aeceaeda6928571c3ce843e87f2c0f5797f02c8a8aa31', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/sample-after.html': 'e04cd7b209da5c834a2b445e708cde23867feb53f6dd03f85c26f2eddb929a47', 'upstream/sample-before.html': '38ba4148877f1d87c35ff44602121c4062ade9e4d5e61dbba38e11c0ce6cf04a', 'upstream/test_outlineproof.py': '3e90770d96752bfc521441e610a28f9de24257ecea7e0aa679eb19a4b29cae3d', 'upstream/versions.py': 'fd4bb491140f83c2ff5853a56bf5ecb6784103b857955a60d5ec9863d3e578ad'}
REQUIRED=frozenset(('CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'OutlineProof-v0.1.0.zip', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'outlinecraft.py', 'package.py', 'test_outlinecraft.py', 'upstream/EXAMPLE-RESULT.json', 'upstream/INDEPENDENT-CHECK.txt', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/OFFICIAL-BENCHMARK.json', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/benchmark_w3c.py', 'upstream/outlineproof.py', 'upstream/package.py', 'upstream/sample-after.html', 'upstream/sample-before.html', 'upstream/test_outlineproof.py', 'upstream/versions.py'))
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip" or not dest.parent.is_dir():raise ValueError("fresh .zip destination required")
    if len(NAMES)!=28 or set(NAMES)!=REQUIRED or not set(PINS)<=set(NAMES):raise ValueError("invalid manifest allowlist")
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
