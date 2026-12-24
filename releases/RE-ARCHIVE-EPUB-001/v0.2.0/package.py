"""Rebuild exact approved source only."""
import hashlib,sys,zipfile
from pathlib import Path
r=Path(__file__).resolve().parent
approved=set(['LICENSE-SYNTHICSOFT-ATTRIBUTION', 'README.md', 'legacy/ACCEPTANCE.txt', 'legacy/EXAMPLE-RESULT.json', 'legacy/EXAMPLE.epub', 'legacy/INVALID.epub', 'legacy/LICENSE', 'legacy/NOTICE', 'legacy/README.md', 'legacy/SHA256SUMS', 'legacy/TEST-RESULTS.txt', 'legacy/foliolinks.py', 'legacy/package.py', 'legacy/test_foliolinks.py', 'studio.py', 'test_studio.py', 'package.py'])
m=(r/"SHA256SUMS").read_bytes();files={"SHA256SUMS":m}
for line in m.decode("ascii").splitlines():
    h,n=line.split("  ",1)
    if n not in approved or n in files:raise ValueError("Invalid manifest")
    b=(r/n).read_bytes()
    if hashlib.sha256(b).hexdigest()!=h:raise ValueError("Source mismatch")
    files[n]=b
if set(files)-{"SHA256SUMS"}!=approved:raise ValueError("Incomplete manifest")
with zipfile.ZipFile(sys.argv[1],"x") as z:
    for n,b in sorted(files.items()):
        i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)
