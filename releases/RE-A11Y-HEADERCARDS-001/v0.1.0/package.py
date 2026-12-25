"""Deterministic exact distribution package."""
from pathlib import Path
import hashlib,sys,zipfile
R=Path(__file__).resolve().parent
NAMES=('CITATION.cff', 'EXAMPLE-PACKET.zip', 'EXAMPLE.json', 'HeaderMesh-v0.1.0.zip', 'LICENSE', 'LICENSE-SYNTHICSOFT-ATTRIBUTION', 'NOTICE', 'PROVENANCE.md', 'README.md', 'TEST-RESULTS.md', 'headercards.py', 'package.py', 'test_headercards.py', 'upstream/ACCEPTANCE.txt', 'upstream/BENCHMARK.txt', 'upstream/EXAMPLE-RESULT.json', 'upstream/LICENSE', 'upstream/NOTICE', 'upstream/README.md', 'upstream/SHA256SUMS', 'upstream/TEST-RESULTS.txt', 'upstream/benchmark.py', 'upstream/example.html', 'upstream/headermesh.py', 'upstream/invalid.html', 'upstream/package.py', 'upstream/test_headermesh.py')
PINS={'EXAMPLE-PACKET.zip': '6fa7d779b5305f49f69a06eb8be236ee3f91572ee702cd8da579a0c5421d0e28', 'HeaderMesh-v0.1.0.zip': 'bec49c8a82e0bf2f05f31d2e6817133139e61bcac5db27bab81f2996ca38af11', 'LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'LICENSE-SYNTHICSOFT-ATTRIBUTION': 'fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43', 'NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/ACCEPTANCE.txt': 'b7786ffcdd6f48a806a7f80acec83921eb7091d587316328069388284c4f9088', 'upstream/BENCHMARK.txt': '423ead1cf8febeb33eaaa1606126ead1500aeed24e5893a2fc18565d44bc8276', 'upstream/EXAMPLE-RESULT.json': '60400dafc58a646a9e74a0d586be9115244bf9115fbf06e65468a50cfe3d857f', 'upstream/LICENSE': 'e9e9f0854e484bf75a145eabc32c338c54b764276585300014eba9bb39ed46be', 'upstream/NOTICE': 'a7d3d94f0889b6bdb7a8f8ed59802aff54a53355c3c89214e56c0cde4e668937', 'upstream/README.md': '8bed41686e3e25d971cc309f1d1770238536962f7ce966a47a3c8c317479eee5', 'upstream/SHA256SUMS': 'ad326dc8858e65caf3cb37165de93f1d610ad75cc0bca3e4aa11bed833a6496c', 'upstream/TEST-RESULTS.txt': '57afa2433b3e8f8f9819b05f0879816e814f99ad7ce4f44c0a58dd32149b9e0d', 'upstream/benchmark.py': 'd39eddd22f9da76b1c28a538e4cbf021b5fb8f71b3bff6d80cdd8b1fbfff6af5', 'upstream/example.html': '7532582d4152f651ad4ed44989d6e65c555cc4289c9deb9f3f197f0f2f62fe64', 'upstream/headermesh.py': '94e028d65d6bd0efaa66957c9b67a2e82480716a372dec33ce5b40336faa5a22', 'upstream/invalid.html': '7eff45c5249fb575d3652d863a10cdd2a757356d4e08794381b787db8b49fa38', 'upstream/package.py': 'c8d5606815c88648c848ba30cc0e2168ef20ff5597e8f6f56ec1534d0d5b6747', 'upstream/test_headermesh.py': 'a50d8f380ba41163c341aa2ed258127480410503185da8ab55c2c487d63aaba0'}
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip":raise ValueError("fresh ZIP required")
    if len(NAMES)!=len(set(NAMES)) or len(NAMES)!=27 or not set(PINS)<=set(NAMES):raise ValueError("invalid fixed inventory")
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
