import itertools,unittest,subprocess,tempfile,sys,json,zipfile
from pathlib import Path
from workshop import *
ROOT=Path(__file__).resolve().parent
def brute(free):
 if not free:return [frozenset()]
 p=min(free);out=[]
 for q in sorted(free-{p}):
  if abs(p[0]-q[0])+abs(p[1]-q[1])==1:out.extend(t|{tuple(sorted((p,q)))} for t in brute(free-{p,q}))
 return out
def case(b,f=None):return {"id":"case-test","board":b,"fixed":f or []}
class Tests(unittest.TestCase):
 def test_worked(self):
  a,b,c,d=study((ROOT/"example.json").read_bytes())["cases"]
  self.assertEqual(a["original_count"],"2");self.assertTrue(all(p["probability"]=="1/2" for p in a["remaining_placements"]))
  self.assertEqual((b["original_count"],b["conditional_count"],b["fraction_satisfying_fixed"]),("3","2","2/3"))
  self.assertIsNone(c["witness"]);self.assertEqual(d["witness"],[])
 def test_independent_reference(self):
  points=list(itertools.product(range(3),repeat=2));n=0
  for bits in range(512):
   free={p for i,p in enumerate(points) if bits>>i&1};b=["".join("." if (r,c) in free else "#" for c in range(3)) for r in range(3)]
   ways=brute(free);all_edges=[(p,q) for p,q in itertools.combinations(sorted(free),2) if abs(p[0]-q[0])+abs(p[1]-q[1])==1]
   for forced in [None,*all_edges]:
    expected=[t for t in ways if forced is None or forced in t];fixed=[] if forced is None else [[list(x) for x in forced]];r=review_case(case(b,fixed));self.assertEqual(int(r["conditional_count"]),len(expected))
    if expected:self.assertIn(frozenset(tuple(map(tuple,x)) for x in r["witness"]),expected)
    else:self.assertIsNone(r["witness"])
    for e in r["remaining_placements"]:
     edge=tuple(map(tuple,e["cells"]));ad=sum(edge in t for t in expected)
     self.assertEqual(int(e["count"]),ad);self.assertEqual(e["probability"],str(Fraction(ad,len(expected))) if expected else None)
    n+=1
  self.assertEqual(n,2048)
 def test_invalid(self):
  for bad in [case([".."],[[[0,0],[0,0]]]),case([".#"],[[[0,0],[0,1]]]),case(["..."],[[[0,0],[0,1]],[[0,1],[0,2]]]),case(["."*7]*7),case([".."],[[[True,0],[0,1]]])]:
   with self.assertRaises(ValueError):review_case(bad)
  for raw in (b'{"cases":[],"cases":[]}', '{"cases":[]}'.encode('utf-16')):
   with self.assertRaises(ValueError):study(raw)
 def test_cli(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/"review.zip";run=lambda m:subprocess.run([sys.executable,"-B",str(ROOT/"workshop.py"),m,str(ROOT/"example.json"),str(p)],capture_output=True)
   self.assertEqual(run("export").returncode,0);self.assertEqual(run("verify").returncode,0);self.assertEqual(run("export").returncode,2)
   self.assertEqual(p.read_bytes(),export((ROOT/"example.json").read_bytes()))
   with zipfile.ZipFile(p) as z:
    for line in z.read("SHA256SUMS").decode().splitlines():
     h,n=line.split("  ");self.assertEqual(sha(z.read(n)),h)
   p.write_bytes(p.read_bytes()+b"x");self.assertEqual(run("verify").returncode,2)
if __name__=="__main__":unittest.main()
