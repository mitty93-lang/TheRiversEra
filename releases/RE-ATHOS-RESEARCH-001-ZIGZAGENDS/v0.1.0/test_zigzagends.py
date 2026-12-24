import itertools,json,pathlib,subprocess,sys,tempfile,unittest
import zigzagends as z
class Test(unittest.TestCase):
 def test_reference(self):
  checked=0;selected=0
  for n in range(1,9):
   for up in (True,False):
    groups={}
    for p in itertools.permutations(range(1,n+1)):
     if all((p[i]<p[i+1])==(up if i%2==0 else not up) for i in range(n-1)):groups.setdefault((p[0],p[-1]),[]).append(p)
    m=z.matrix(n,up)
    for a in range(1,n+1):
     for b in range(1,n+1):
      actual=groups.get((a,b),[]);self.assertEqual(m[a-1][b-1],len(actual));checked+=1
      for k,p in enumerate(actual):
       self.assertEqual(z.select(n,up,a,b,k),list(p));selected+=1
      with self.assertRaises(ValueError):z.select(n,up,a,b,len(actual))
  self.assertEqual(checked,408)
  self.assertEqual(selected,3486)
 def test_example(self):
  r=z.analyze(pathlib.Path('EXAMPLE.json').read_bytes())['cases'];self.assertEqual(r[0]['total'],16);self.assertEqual(r[0]['requests'][1]['permutation'],[1,5,2,4,3]);self.assertEqual(r[1]['requests'][1]['status'],'unavailable')
 def test_invalid(self):
  for raw in (b'{}',b'{"schema":"x","schema":"y"}',b'\xff',b' '*32769):
   with self.assertRaises(ValueError):z.analyze(raw)
  p=json.loads(pathlib.Path('EXAMPLE.json').read_bytes())
  for k,v in [('size',True),('size',10),('direction','invalid'),('requests',[{'first':1,'last':1,'index':-1}])]:
   obj=json.loads(json.dumps(p));obj['cases'][0][k]=v
   with self.assertRaises(ValueError):z.analyze(z.canon(obj))
 def test_cli(self):
  with tempfile.TemporaryDirectory() as t:
   out=pathlib.Path(t)/'out.json'
   def call(*args):return subprocess.run([sys.executable,'-B','zigzagends.py',*map(str,args)],capture_output=True)
   r=call('study','EXAMPLE.json',out);self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(out.read_bytes(),pathlib.Path('EXAMPLE-REPORT.json').read_bytes())
   self.assertEqual(call('verify',out,r.stdout.decode().strip()).returncode,0)
   self.assertEqual(call('study','EXAMPLE.json',out).returncode,2)
   o=json.loads(out.read_bytes());o['cases'][0]['total']+=1;out.write_bytes(z.canon(o));self.assertEqual(call('verify',out,z.sha(out.read_bytes())).returncode,2)
 def test_optimized_omission(self):
  with tempfile.TemporaryDirectory() as t:
   out=pathlib.Path(t)/'bad.zip';code="import package;package.NAMES=tuple(n for n in package.NAMES if n!='zigzagends.py');package.build(__import__('pathlib').Path("+repr(str(out))+"))"
   r=subprocess.run([sys.executable,'-OB','-c',code],capture_output=True);self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
if __name__=='__main__':unittest.main()
