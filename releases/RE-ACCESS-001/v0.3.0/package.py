"""Deterministic source-only package using a strict, explicit allowlist."""
import hashlib,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PATHS=("CITATION.cff","LICENSE-SYNTHICSOFT-ATTRIBUTION","NOTICE","PROVENANCE.md","README.md","TEST-RESULTS.md","browser_fixture.cjs","engine_fixture.cjs","examples/expected.sha256","examples/expected.txt","examples/input.txt","examples/switches.txt","native_browser_acceptance.cjs","package.py","test_textdraft.py","textdraft-ui.js","textdraft.html","textdraft.js","textdraft.py","upstream/SwitchDraft-v0.2.0.zip")
PINS={"LICENSE-SYNTHICSOFT-ATTRIBUTION":"fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43","upstream/SwitchDraft-v0.2.0.zip":"dba60d9be69442fcb3260c05249b2d6c0335cefe52cff5829b4d8275f3d3b97c"}
def sha(x):return hashlib.sha256(x).hexdigest()
def package(dest):
    if dest.exists() or dest.is_symlink() or not dest.parent.is_dir() or dest.suffix!=".zip":raise ValueError("fresh .zip destination required")
    if len(set(PATHS))!=len(PATHS):raise ValueError("duplicate allowlist")
    data={}
    for name in PATHS:
        p=ROOT/name
        if p.is_symlink() or any(q.is_symlink() for q in p.parents if q.is_relative_to(ROOT)) or not p.is_file() or not p.resolve().is_relative_to(ROOT):raise ValueError("invalid payload "+name)
        raw=p.read_bytes()
        if name in PINS and sha(raw)!=PINS[name]:raise ValueError("upstream/license pin mismatch "+name)
        data[name]=raw
    manifest="".join(sha(data[n])+"  "+n+"\n" for n in sorted(data)).encode("ascii")
    data["SHA256SUMS"]=manifest
    with zipfile.ZipFile(dest,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,raw in sorted(data.items()):
            info=zipfile.ZipInfo(name,(2026,12,24,0,0,0));info.create_system=3;info.external_attr=0o100644<<16;info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,raw,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    print(sha(dest.read_bytes()),len(data),"members")
if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("Usage: python package.py OUTPUT.zip")
    package(Path(sys.argv[1]))
