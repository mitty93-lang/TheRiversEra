import itertools,json,subprocess,sys,tempfile,unittest
from pathlib import Path
import blockprofile as b
def reference(items):
 if not items:yield ();return
 first=items[0]
 for k in range(len(items)):
  for other in itertools.combinations(items[1:],k):
   group=(first,)+other;left=tuple(i for i in items if i not in group)
   for rest in reference(left):yield (group,)+rest
def word(part,n):
 return tuple(next(j for j,g in enumerate(part)if i in g)for i in range(1,n+1))
class T(unittest.TestCase):
 def test_independent_partitions(self):
  checked=0;witnesses=0
  for n in range(9):
   ref=list(reference(tuple(range(1,n+1))))
   for mask in range(1<<max(0,n)):
    sizes={k+1 for k in range(n)if mask&(1<<k)}
    wanted=[(word(p,n),p)for p in ref if all(len(g)in sizes for g in p)]
    by={}
    for w,p in wanted:by.setdefault(tuple(sorted(map(len,p),reverse=True)),[]).append(w)
    for v in by.values():v.sort()
    actual={}
    for w in b.words(n,sizes):actual.setdefault(b.profile(w),[]).append(w)
    self.assertEqual(actual,by)
    self.assertEqual({k:b.formula(k) for k in b.profiles(n,sizes)},{k:len(v)for k,v in by.items()})
    if by:
     for k,v in by.items():self.assertEqual(b.groups(v[-1]),[list(g)for g in next(p for w,p in wanted if w==v[-1])])
    checked+=1;witnesses+=len(wanted)
  self.assertEqual(checked,511)
  self.assertEqual(witnesses,228292)
 def test_example(self):
  r=b.analyze(Path('EXAMPLE.json').read_bytes())['cases'];self.assertEqual(r[0]['total'],25);self.assertEqual(r[0]['requests'][1]['groups'],[[1,6],[2,5],[3,4]]);self.assertEqual(r[0]['requests'][2]['status'],'unavailable');self.assertEqual(r[1]['requests'][0]['groups'],[])
 def test_invalid(self):
  for raw in (b'{}',b'{"schema":1,"schema":2}',b'\xff',b' '*32769):
   with self.assertRaises(ValueError):b.analyze(raw)
  for k,v in [('items',9),('items',True),('allowed_sizes',[2,2]),('requests',[{'profile':[2,4],'index':0}]),('requests',[{'profile':[3,3],'index':-1}])]:
   o=json.loads(Path('EXAMPLE.json').read_bytes());o['cases'][0][k]=v
   with self.assertRaises(ValueError):b.analyze(b.canon(o))
 def test_cli(self):
  with tempfile.TemporaryDirectory()as d:
   out=Path(d)/'out.json'
   def call(*a):return subprocess.run([sys.executable,'-B','blockprofile.py',*map(str,a)],capture_output=True)
   r=call('study','EXAMPLE.json',out);self.assertEqual(r.returncode,0,r.stderr);self.assertEqual(out.read_bytes(),Path('EXAMPLE-REPORT.json').read_bytes());self.assertEqual(call('verify',out,r.stdout.decode().strip()).returncode,0);self.assertEqual(call('study','EXAMPLE.json',out).returncode,2);x=json.loads(out.read_bytes());x['cases'][0]['total']=1;out.write_bytes(b.canon(x));self.assertEqual(call('verify',out,b.sha(out.read_bytes())).returncode,2)
 def test_optimized_omission(self):
  with tempfile.TemporaryDirectory()as d:
   out=Path(d)/'bad.zip';code="import package;package.NAMES=tuple(n for n in package.NAMES if n!='blockprofile.py');package.build(__import__('pathlib').Path("+repr(str(out))+"))";r=subprocess.run([sys.executable,'-OB','-c',code],capture_output=True);self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
if __name__=='__main__':unittest.main()
