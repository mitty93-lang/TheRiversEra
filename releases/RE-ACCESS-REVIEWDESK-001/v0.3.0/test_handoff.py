# SPDX-License-Identifier: LicenseRef-NULLIFY-Attribution-1.0
import hashlib,itertools,json,os,sqlite3,subprocess,sys,tempfile,unittest,zipfile
from pathlib import Path
from unittest import mock
import handoff
ROOT=Path(__file__).parent
class TestHandoff(unittest.TestCase):
 def setUp(self):
  self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name);self.ws=self.root/'studio';self.arc=self.root/'pack.zip'
  self.cli('studio','init')
  for n,t in [('alpha','first\n'),('beta','日本語\n'),('gamma','other')]:
   p=self.root/(n+'.txt');p.write_text(t,encoding='utf-8');self.cli('studio','create',n,p)
 def tearDown(self): self.d.cleanup()
 def cli(self,kind,*args,ok=True,stdin=None,ws=None):
  base=[sys.executable,'-B',str(ROOT/('upstream/studio.py' if kind=='studio' else 'handoff.py'))]
  if kind=='studio':base.append(str(ws or self.ws))
  r=subprocess.run(base+list(map(str,args)),input=stdin,text=True,capture_output=True,timeout=12)
  self.assertEqual(r.returncode,0 if ok else 2,r.stderr);return json.loads(r.stdout) if ok else r
 def plan(self,*names):return self.cli('handoff','preview',self.ws,*names)
 def pack(self,*names):
  p=self.plan(*names);return self.cli('handoff','create',self.ws,self.arc,p['confirmation'],*names)
 def alter(self,name,text,rev=0):
  p=self.root/'new.txt';p.write_text(text);self.cli('studio','stage',name,'edit',p,rev);v=self.cli('studio','preview',name,'edit');self.cli('studio','approve',name,'edit',rev,v['confirmation'])
 def test_exact_recipient_journey(self):
  self.alter('alpha','updated\n');r=self.pack('beta','alpha')
  self.assertEqual(r['sha256'],hashlib.sha256(self.arc.read_bytes()).hexdigest());self.assertEqual([x['revision'] for x in r['documents']],[1,0])
  v=self.cli('handoff','verify',self.arc);dest=self.root/'recipient';self.cli('handoff','restore',self.arc,dest,v['sha256'])
  self.assertEqual(self.cli('studio','read','alpha',ws=dest)['text'],'updated\n');self.assertEqual(self.cli('studio','read','alpha',ws=dest)['revision'],0)
  self.assertEqual(self.cli('studio','read','beta',ws=dest)['text'],'日本語\n')
  self.assertEqual(json.loads((dest/'HANDOFF-ORIGIN.json').read_text())['manifest']['documents'][0]['revision'],1)
  self.assertEqual([x['status'] for x in self.cli('handoff','compare',dest,self.arc)['documents']],['identical','identical'])
 def test_stale_change_and_selection_rejected(self):
  p=self.plan('alpha','beta');self.alter('alpha','updated')
  self.cli('handoff','create',self.ws,self.arc,p['confirmation'],'alpha','beta',ok=False);self.assertFalse(self.arc.exists())
  p=self.plan('alpha','beta');self.cli('handoff','create',self.ws,self.arc,p['confirmation'],'alpha','gamma',ok=False)
 def test_deterministic_order_and_no_overwrite(self):
  r=self.pack('beta','alpha');out=self.root/'second.zip';p=self.plan('alpha','beta');self.cli('handoff','create',self.ws,out,p['confirmation'],'alpha','beta')
  self.assertEqual(out.read_bytes(),self.arc.read_bytes());self.cli('handoff','create',self.ws,out,p['confirmation'],'alpha','beta',ok=False)
  self.assertEqual(self.arc.read_bytes(),out.read_bytes())
 def test_guided_confirm_cancel_and_eof(self):
  self.assertEqual(self.cli('handoff','guided',self.ws,self.arc,'alpha',stdin=' \n')['status'],'cancelled')
  self.assertEqual(self.cli('handoff','guided',self.ws,self.arc,'alpha',stdin='')['status'],'cancelled')
  self.assertFalse(self.arc.exists());self.cli('handoff','guided',self.ws,self.arc,'alpha',stdin='\n \n')
  self.assertTrue(self.arc.exists())
 def test_compare_three_states(self):
  self.pack('alpha','beta','gamma');self.alter('beta','new')
  (self.ws/'documents/gamma.sqlite').unlink()
  rows=self.cli('handoff','compare',self.ws,self.arc)['documents'];self.assertEqual([x['status'] for x in rows],['identical','different','missing'])
 def test_pending_draft_excluded(self):
  p=self.root/'draft.txt';p.write_text('pending content');self.cli('studio','stage','alpha','pending',p,0);self.pack('alpha')
  with zipfile.ZipFile(self.arc) as z:self.assertEqual(z.read('documents/alpha.txt'),b'first\n')
 def test_wrong_digest_restore_or_existing_dest(self):
  r=self.pack('alpha');dest=self.root/'recipient';self.cli('handoff','restore',self.arc,dest,'0'*64,ok=False);self.assertFalse(dest.exists())
  dest.mkdir();(dest/'keep').write_text('original');self.cli('handoff','restore',self.arc,dest,r['sha256'],ok=False);self.assertEqual((dest/'keep').read_text(),'original')
 def rewrite(self,transform):
  with zipfile.ZipFile(self.arc) as z:payload={n:z.read(n) for n in z.namelist()}
  payload=transform(payload)
  out=self.root/'invalid.zip'
  with zipfile.ZipFile(out,'w') as z:
   for n,b in payload.items():z.writestr(n,b)
  self.cli('handoff','verify',out,ok=False)
 def test_tampered_document(self):
  self.pack('alpha');self.rewrite(lambda p:{**p,'documents/alpha.txt':b'tampered'})
 def test_unexpected_and_path_traversal(self):
  self.pack('alpha');self.rewrite(lambda p:{**p,'../outside.txt':b'no'})
 def test_duplicate_case_archive(self):
  self.pack('alpha');self.rewrite(lambda p:{**p,'DOCUMENTS/ALPHA.TXT':b'first\n'})
 def test_deduplicates_case_names(self):
  self.cli('handoff','preview',self.ws,'alpha','ALPHA',ok=False)
 def test_exact_revision_even_if_text_restored(self):
  p=self.plan('alpha');self.alter('alpha','updated');self.cli('studio','undo','alpha','edit',1)
  self.cli('handoff','create',self.ws,self.arc,p['confirmation'],'alpha',ok=False)
 def test_restore_fault_rolls_back_owned_destination(self):
  r=self.pack('alpha');dest=self.root/'broken'
  with mock.patch.object(handoff,'safe_write',side_effect=OSError('simulated disk failure')):
   with self.assertRaises(OSError):handoff.restore(self.arc,dest,r['sha256'])
  self.assertFalse(dest.exists())
 def test_busy_document_rejects_capture_without_partial_archive(self):
  p=self.plan('alpha','beta')
  db=sqlite3.connect(self.ws/'documents/beta.sqlite',isolation_level=None)
  try:
   db.execute('BEGIN IMMEDIATE')
   self.cli('handoff','create',self.ws,self.arc,p['confirmation'],'alpha','beta',ok=False)
   self.assertFalse(self.arc.exists())
  finally:db.rollback();db.close()
  self.cli('handoff','create',self.ws,self.arc,p['confirmation'],'alpha','beta')
  self.assertTrue(self.arc.exists())
 def test_malformed_manifest_and_member_size(self):
  self.pack('alpha')
  self.rewrite(lambda p:{**p,'MANIFEST.json':b'{"schema":"reviewdesk.handoff.v1","schema":"duplicate","documents":[]}'})
  self.rewrite(lambda p:{**p,'documents/alpha.txt':b'x'*40000})
 def test_reference_81_dispositions(self):
  vals=[None,(0,b'a'),(1,b'b')]
  for rows in itertools.product(vals,repeat=4):
   expected=['missing' if x is None else ('identical' if x[1]==b'a' else 'different') for x in rows]
   self.assertEqual([handoff.disposition(x,(2,b'a')) for x in rows],expected)
if __name__=='__main__':unittest.main()
