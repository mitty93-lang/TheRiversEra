import json,subprocess,sys,tempfile,unittest
from pathlib import Path
P=Path(__file__).resolve().parent
class Product(unittest.TestCase):
 def test_native_multi_document_flow(self):
    with tempfile.TemporaryDirectory() as t:
        p=Path(t);w=p/'studio';before=p/'original.txt';after=p/'next.txt'
        before.write_text('Hello, world.\n');after.write_text('Hello, reader.\n')
        def call(*args,ok=True):
            z=subprocess.run([sys.executable,'-B',str(P/'studio.py'),str(w),*map(str,args)],capture_output=True)
            self.assertEqual(z.returncode,0 if ok else 2,z.stderr)
            return json.loads(z.stdout) if ok else None
        call('init');call('create','letter',before);call('create','notes',before)
        self.assertEqual(len(call('list')),2)
        call('stage','letter','p1',after,0);call('stage','notes','p1',after,0);v=call('preview','letter','p1')
        self.assertEqual(call('read','letter')['text'],before.read_text())
        call('approve','letter','p1',0,'0'*64,ok=False)
        call('approve','notes','p1',0,v['confirmation'],ok=False)
        call('approve','letter','p1',0,v['confirmation'])
        call('approve','letter','p1',0,v['confirmation'],ok=False)
        self.assertEqual(call('read','notes')['revision'],0)
        d=call('read','letter'); self.assertEqual(d['text'],after.read_text())
        call('export','letter',1,'0'*64,ok=False)
        e=call('export','letter',1,d['sha256'])
        self.assertEqual((w/'exports'/e['file']).read_bytes(),after.read_bytes())
        call('export','letter',1,d['sha256'],ok=False)
        call('undo','letter','p1',1); self.assertEqual(call('read','letter')['text'],before.read_text())
        self.assertEqual(call('history','letter')[0]['undone'],2)
        self.assertEqual((w/'exports'/e['file']).read_bytes(),after.read_bytes())
        call('create','../escape',before,ok=False)
        z=subprocess.run([sys.executable,'-B',str(P/'studio.py'),str(w),'guided'],input=b'\n\n \n\n \n \n',capture_output=True)
        self.assertEqual(z.returncode,0,z.stderr);self.assertEqual(call('read','notes')['revision'],0)
        z=subprocess.run([sys.executable,'-B',str(P/'studio.py'),str(w),'guided'],input=b'\n\n \n\n \n\n \n',capture_output=True)
        self.assertEqual(z.returncode,0,z.stderr);self.assertEqual(call('read','notes')['text'],after.read_text())
if __name__=='__main__':unittest.main()
