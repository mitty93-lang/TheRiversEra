import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["candidates"];self.assertEqual([x["all_rows_equal"]for x in r],[True,False,False]);self.assertEqual([q["signed_difference"]for q in r[1]["rows"]],["2","-1","-2"])
 def test_reference(self):
  count=0
  for n,l,b,u in itertools.product(range(2,7),[-2,0,2],[-1,0,1],["-1/2","1/3"]):
   for parity in (0,1):
    lo=[F(l)]*(n-1);di=[F(b)]*n;up=[F(u)]*(n-1);x=[F((i+parity)%3-1,2)for i in range(n)];z=[F(i%2,3)for i in range(n)]
    dense=[[di[i]if j==i else lo[j]if j==i-1 else up[i]if j==i+1 else F(0)for j in range(n)]for i in range(n)]
    y=[sum(v*w for v,w in zip(row,x))for row in dense]
    d={"title":"Abstract","lower":list(map(str,lo)),"diagonal":list(map(str,di)),"upper":list(map(str,up)),"rhs":list(map(str,y)),"candidates":[{"id":"card-1","values":list(map(str,x))},{"id":"card-2","values":list(map(str,z))}]}
    r=s.analyze(s.enc(d))
    for m,v in zip(r["candidates"],(x,z)):
     dy=[sum(a*b for a,b in zip(row,v))-t for row,t in zip(dense,y)]
     self.assertEqual([F(a["signed_difference"])for a in m["rows"]],dy);self.assertEqual(F(m["max_absolute_difference"]),max(map(abs,dy)));self.assertEqual(m["equal_rows"],[i+1 for i,t in enumerate(dy)if not t]);count+=n
  self.assertEqual(count,1440)
 def test_invalid_literal(self):
  for k,v in [("diagonal",[True,1,2]),("lower",[0]),("upper",[13,0]),("rhs",[1.0,0,0])]:
   x=s.dec(self.raw);x[k]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"bandequation.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
