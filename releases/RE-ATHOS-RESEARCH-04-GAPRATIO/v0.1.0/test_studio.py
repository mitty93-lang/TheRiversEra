import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["right_over_left_absolute_gap"],"1");self.assertTrue(r[0]["same_gap"]);self.assertFalse(r[0]["same_value"]);self.assertEqual(r[1]["gap_case"],"both_zero");self.assertIsNone(r[1]["right_over_left_absolute_gap"]);self.assertEqual(r[2]["gap_case"],"left_zero_only");self.assertEqual(r[3]["right_over_left_absolute_gap"],"0")
 def test_reference(self):
  count=0
  for t,a,b in itertools.product(range(-12,13),repeat=3):
   r=s.compare(t,a,b);x=max(t,a)-min(t,a);y=max(t,b)-min(t,b)
   self.assertEqual(r["left_absolute_gap"],x);self.assertEqual(r["right_absolute_gap"],y)
   self.assertEqual(r["right_over_left_absolute_gap"],str(F(y,x))if x else None);self.assertEqual(r["same_gap"],x==y);self.assertEqual(r["same_value"],a==b)
   self.assertEqual(r["gap_case"],{(False,False):"both_zero",(False,True):"left_zero_only",(True,False):"right_zero_only",(True,True):"both_nonzero"}[bool(x),bool(y)]);count+=1
  self.assertEqual(count,15625)
 def test_invalid_literal(self):
  for v in [True,[],13,-13,0.5,"1",None]:
   x=s.dec(self.raw);x["cases"][0]["left"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"gapratio.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
