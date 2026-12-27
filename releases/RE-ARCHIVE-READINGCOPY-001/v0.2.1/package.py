"""Build only the exact 39-payload-file ArchiveCard source release."""
import hashlib,re,sys,zipfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent
NAMES=frozenset((
    'CITATION.cff',
    'EXPECTED.json',
    'LICENSE',
    'LICENSE-SYNTHICSOFT-ATTRIBUTION',
    'NOTICE',
    'PROVENANCE.md',
    'README.md',
    'TEST-RESULTS.txt',
    'book-original.zip',
    'date-original.zip',
    'example-decisions.json',
    'example.json',
    'native/book/ACCEPTANCE.txt',
    'native/book/EXAMPLE-RESULT.json',
    'native/book/EXAMPLE.json',
    'native/book/INVALID.json',
    'native/book/LICENSE',
    'native/book/NOTICE',
    'native/book/README.md',
    'native/book/SHA256SUMS',
    'native/book/TEST-RESULTS.txt',
    'native/book/bookidreview.py',
    'native/book/package.py',
    'native/book/test_bookidreview.py',
    'native/date/ACCEPTANCE.txt',
    'native/date/EXAMPLE-RESULT.json',
    'native/date/EXAMPLE.json',
    'native/date/INVALID.json',
    'native/date/LICENSE',
    'native/date/NOTICE',
    'native/date/README.md',
    'native/date/SHA256SUMS',
    'native/date/TEST-RESULTS.txt',
    'native/date/archivewindow.py',
    'native/date/package.py',
    'native/date/test_archivewindow.py',
    'package.py',
    'studio.py',
    'test_studio.py',
))
def read_regular(path):
    if any(p.is_symlink() for p in (path,*path.parents) if p.is_relative_to(ROOT)) or not path.is_file():raise ValueError("regular nonsymlink package input required")
    return path.read_bytes()
def build(output):
    manifest=read_regular(ROOT/"SHA256SUMS");rows=manifest.decode("ascii").splitlines();data={};found=[]
    for row in rows:
        if not re.fullmatch(r"[0-9a-f]{64}  [A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+)*",row):raise ValueError("malformed manifest row")
        digest,name=row.split("  ",1)
        if name not in NAMES or name in data or any(p in {".",".."} for p in name.split("/")):raise ValueError("unexpected or duplicate package member")
        b=read_regular(ROOT/name)
        if hashlib.sha256(b).hexdigest()!=digest:raise ValueError("stale manifest digest")
        found.append(name);data[name]=b
    if set(found)!=NAMES or found!=sorted(NAMES):raise ValueError("manifest inventory mismatch")
    expected="".join(f"{hashlib.sha256(data[n]).hexdigest()}  {n}\n" for n in sorted(NAMES)).encode("ascii")
    if manifest!=expected:raise ValueError("noncanonical manifest")
    data["SHA256SUMS"]=manifest
    with zipfile.ZipFile(output,"x") as z:
        for name,b in sorted(data.items()):
            info=zipfile.ZipInfo(name,(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,b)
    return hashlib.sha256(Path(output).read_bytes()).hexdigest()
if __name__=="__main__":print(build(sys.argv[1]))
