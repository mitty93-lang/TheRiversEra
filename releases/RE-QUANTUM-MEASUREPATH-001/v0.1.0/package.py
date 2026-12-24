"""Deterministic source package; exact pinned parent and license bytes."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parent
NAMES=("README.md","PROVENANCE.md","NOTICE","CITATION.cff","LICENSE-SYNTHICSOFT-ATTRIBUTION","TEST-RESULTS.md","measurepath.py","reference.py","test_measurepath.py","EXAMPLE.json","EXAMPLE-REPORT.json","package.py","upstream/StateRelay-Workbook-v0.2.0.zip","upstream/PauliShot-Confidence-Workbook-v0.2.0.zip")
PINS={"LICENSE-SYNTHICSOFT-ATTRIBUTION":"fb6091f117c5125fa93ed3e0587e6004db5436f581e15bcb5dfa4f28b4f0aa43","upstream/StateRelay-Workbook-v0.2.0.zip":"d6ad293c40817df246143aaf7893c7764ebebd999298e37c502b22309cfe9f4a","upstream/PauliShot-Confidence-Workbook-v0.2.0.zip":"615d10c21d474c7a71f23ef406dd86753f156972d218e483c44e671073a844ac","EXAMPLE-REPORT.json":"d0355090b9c9a886a5289f2931689ffa77055bdc9b1c9ac8d109dacbf2692b0d"}
def sha(b):return hashlib.sha256(b).hexdigest()
def build(dest):
    if dest.exists() or dest.is_symlink() or dest.suffix!=".zip" or not dest.parent.is_dir():raise ValueError("fresh .zip destination required")
    if len(set(NAMES))!=len(NAMES):raise ValueError("duplicate allowlist")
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
