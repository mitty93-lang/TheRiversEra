# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Build a deterministic ReviewDesk Handoff distribution."""
import sys,hashlib,zipfile
from pathlib import Path
root=Path(__file__).resolve().parent
files=['README.md','CITATION.cff','NOTICE','LICENSE-SYNTHICSOFT-ATTRIBUTION','PROVENANCE.md','verification.json','handoff.py','demo.py','test_handoff.py','package_release.py']
files += ['upstream/'+n for n in ('studio.py','reviewdesk.py','switchjournal.py','package.py','test_studio.py','test_reviewdesk.py','LICENSE','LICENSE-SYNTHICSOFT-ATTRIBUTION','NOTICE','NOTICE-LEGACY','README.md','before.txt','candidate.txt','PROVENANCE.md','EXAMPLE.json','INVALID.json')]
data={k:(root/k).read_bytes() for k in files};data['SHA256SUMS']=''.join(f'{hashlib.sha256(b).hexdigest()}  {k}\n' for k,b in sorted(data.items())).encode()
with zipfile.ZipFile(sys.argv[1],'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for n,b in sorted(data.items()):
  i=zipfile.ZipInfo(n,(2026,12,24,0,0,0));i.external_attr=0o100644<<16
  z.writestr(i,b,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
print(hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest())
