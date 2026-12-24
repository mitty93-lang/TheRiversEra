"""Rebuild exact reviewed source package without discovering workspace files."""
import hashlib,re,sys
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
root=Path(__file__).resolve().parent
sums=(root/"SHA256SUMS").read_bytes();files={"SHA256SUMS":sums}
for line in sums.decode("ascii").splitlines():
    digest,name=line.split("  ",1)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*",name) or name in files:raise ValueError("invalid manifest")
    p=root/name
    if not p.is_file() or p.is_symlink():raise ValueError("missing regular source")
    b=p.read_bytes()
    if hashlib.sha256(b).hexdigest()!=digest:raise ValueError("source hash mismatch")
    files[name]=b
with ZipFile(sys.argv[1],"x") as z:
    for name,b in sorted(files.items()):
        i=ZipInfo(name,(2026,12,24,0,0,0));i.create_system=3;i.external_attr=0o100644<<16
        z.writestr(i,b,compress_type=ZIP_DEFLATED,compresslevel=9)
print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
