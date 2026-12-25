import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["both_trimmed"],[2,0,-3]);self.assertEqual(r[0]["retained_zero_positions"],[3]);self.assertEqual(r[0]["edge_zero_positions"],[1,5,6]);self.assertEqual(r[1]["leading_zero_count"],3);self.assertEqual(r[1]["trailing_zero_count"],3);self.assertEqual(r[1]["unique_edge_zero_count"],3);self.assertTrue(r[1]["all_zero"]);self.assertEqual(r[2]["both_trimmed"],[-1])
 def test_reference(self):
  count=0
  for n in range(1,7):
   for v in itertools.product(range(-2,3),repeat=n):
    v=list(v);r=s.compare(v);nz=[i for i,x in enumerate(v)if x]
    first=min(nz)if nz else n;last=max(nz)if nz else -1;both=[v[i]for i in range(n)if first<=i<=last];edges=[i+1 for i in range(n)if not first<=i<=last]
    self.assertEqual(r["original"],v);self.assertEqual(r["left_trimmed"],v[first:]);self.assertEqual(r["right_trimmed"],v[:last+1]);self.assertEqual(r["both_trimmed"],both);self.assertEqual(r["edge_zero_positions"],edges);self.assertEqual(r["unique_edge_zero_count"],len(edges));self.assertEqual(r["retained_zero_positions"],[i+1 for i in range(n)if first<=i<=last and not v[i]]);count+=1
  self.assertEqual(count,19530)
 def test_invalid_literal(self):
  for v in [True,[],[7],[-7],[False],[1.5],["0"],[0]*9]:
   x=s.dec(self.raw);x["cases"][0]["values"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"zeroedge.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
