import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw);self.assertEqual(r["signed_whole_area"],"12");self.assertEqual([p["classification"]for p in r["points"]],["interior","edge","vertex","outside","interior"]);self.assertEqual(r["points"][0]["signed_subareas"],["5","4","3"]);self.assertEqual(r["points"][3]["absolute_subarea_sum"],"36")
 def test_reference(self):
  count=0
  vs=[(F(0),F(0)),(F(6),F(0)),(F(0),F(4))]
  for perm in itertools.permutations(range(3)):
   pts=[vs[i]for i in perm]
   for u,v in itertools.product(range(-2,7),repeat=2):
    weights=[F(u,4),F(v,4),1-F(u+v,4)]
    co=[sum(w*p[j]for w,p in zip(weights,pts))for j in range(2)]
    x={"title":"Abstract triangle","vertices":[list(map(str,p))for p in pts],"points":[{"id":"point-1","coordinate":list(map(str,co))}]}
    r=s.analyze(s.enc(x));p=r["points"][0];whole=F(12) if perm in [(0,1,2),(1,2,0),(2,0,1)]else F(-12)
    self.assertEqual(F(r["signed_whole_area"]),whole);self.assertEqual(list(map(F,p["area_fractions"])),weights);self.assertEqual(list(map(F,p["signed_subareas"])),[w*whole for w in weights]);self.assertEqual(F(p["absolute_subarea_sum"]),sum(abs(w*whole)for w in weights))
    expected="outside"if min(weights)<0 else "vertex"if weights.count(0)==2 else "edge"if 0 in weights else "interior";self.assertEqual(p["classification"],expected);count+=1
  self.assertEqual(count,486)
 def test_nonaxis_references(self):
  groups=[[(-3,1),(2,-1),(1,4)],[(F(-1,2),F(1,3)),(2,1),(1,-2)]]
  count=0
  for group in groups:
   for vs in itertools.permutations(group):
    whole=sum(F(a[0])*b[1]-F(a[1])*b[0] for a,b in zip(vs,vs[1:]+vs[:1]))/2
    for i,j in itertools.product(range(-1,5),repeat=2):
     w=[F(i,3),F(j,3),1-F(i+j,3)];p=[sum(t*F(v[k])for t,v in zip(w,vs))for k in range(2)]
     x={"title":"Fictional","vertices":[list(map(str,v))for v in vs],"points":[{"id":"point-1","coordinate":list(map(str,p))}]}
     r=s.analyze(s.enc(x));self.assertEqual(F(r["signed_whole_area"]),whole);self.assertEqual(list(map(F,r["points"][0]["signed_subareas"])),[t*whole for t in w]);count+=1
  self.assertEqual(count,432)
 def test_invalid_literal(self):
  for bad in ([[0,0],[1,1],[2,2]],[[False,0],[1,0],[0,1]],[[0,0],[21,0],[0,1]]):
   x=s.dec(self.raw);x["vertices"]=bad
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2);out.write_bytes(out.read_bytes()+b"x");self.assertEqual(run("verify",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"trianglearea.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}})
  alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
