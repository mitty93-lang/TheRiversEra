# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
"""Run the entire fictional sender-recipient flow in a fresh directory."""
from pathlib import Path
import json,subprocess,sys,tempfile
P=Path(__file__).resolve().parent
d=Path(sys.argv[1]) if len(sys.argv)>1 else Path(tempfile.mkdtemp(prefix='reviewdesk-handoff-demo-'))/'demo'
d.mkdir()
def x(entry,*args):
 r=subprocess.run([sys.executable,'-B',str(P/entry),*map(str,args)],capture_output=True,text=True,check=True)
 return json.loads(r.stdout)
s=d/'sender';rec=d/'recipient';z=d/'reviewed.zip'
x('upstream/studio.py',s,'init')
for name in ('letter','notes'):x('upstream/studio.py',s,'create',name,P/'upstream/before.txt')
x('upstream/studio.py',s,'stage','letter','edit1',P/'upstream/candidate.txt',0)
p=x('upstream/studio.py',s,'preview','letter','edit1')
x('upstream/studio.py',s,'approve','letter','edit1',0,p['confirmation'])
v=x('handoff.py','preview',s,'letter','notes')
created=x('handoff.py','create',s,z,v['confirmation'],'letter','notes')
verified=x('handoff.py','verify',z)
x('handoff.py','restore',z,rec,verified['sha256'])
comp=x('handoff.py','compare',rec,z)
assert all(i['status']=='identical' for i in comp['documents'])
print(json.dumps({'workspace':str(d),'archive_sha256':created['sha256'],'package_bytes':created['bytes'],'documents':comp['documents']},indent=2))
