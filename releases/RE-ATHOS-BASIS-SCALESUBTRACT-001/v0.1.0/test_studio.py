import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["products"],[-2,0,4]);self.assertEqual(r[0]["result"],[3,2,-7]);self.assertEqual(r[0]["unchanged_positions"],[2]);self.assertEqual(r[1]["result"],[1,2]);self.assertTrue(r[1]["zero_multiplier"]);self.assertTrue(r[2]["all_result_zero"])
 def test_reference(self):
  count=0
  for a,b,z in itertools.product(itertools.product(range(-2,3),repeat=3),itertools.product(range(-2,3),repeat=3),range(-3,4)):
   a=list(a);b=list(b);r=s.compare(a,b,z)
   prod=[sum(([x]*abs(z)),0)*(-1 if z<0 else 1)for x in b];out=[a[i]-prod[i]for i in range(3)]
   self.assertEqual(r["products"],prod);self.assertEqual(r["result"],out);self.assertEqual(r["recovered_left"],a);self.assertEqual(r["result_total"],sum(out));self.assertEqual(r["unchanged_positions"],[i+1 for i in range(3)if a[i]==out[i]]);self.assertEqual(r["zero_result_positions"],[i+1 for i in range(3)if not out[i]]);count+=1
  self.assertEqual(count,109375)
 def test_invalid_literal(self):
  for key,v in [("left",True),("left",[]),("left",[7,0,0]),("right",[1]),("multiplier",4),("multiplier",False),("multiplier",1.5),("multiplier","2")]:
   x=s.dec(self.raw);x["cases"][0][key]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"scalesubtract.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
