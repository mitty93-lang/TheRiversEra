import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["first_coefficients_low_first"],[2,-6,12]);self.assertEqual(r[0]["second_coefficients_low_first"],[-6,24]);self.assertEqual(r[1]["first_coefficients_low_first"],[0]);self.assertIsNone(r[1]["first_actual_degree"]);self.assertEqual(r[2]["declared_highest_slot"],3);self.assertEqual(r[2]["actual_degree"],1);self.assertTrue(r[2]["second_is_zero"])
 def test_reference(self):
  count=0
  for length in range(1,7):
   for v in itertools.product(range(-2,3),repeat=length):
    p=list(v);r=s.compare(p);d=[sum([p[k]]*k)for k in range(1,length)]or [0];dd=[sum([p[k]]*(k*(k-1)))for k in range(2,length)]or [0]
    self.assertEqual(r["first_coefficients_low_first"],d);self.assertEqual(r["second_coefficients_low_first"],dd)
    for key,coeff in [("actual_degree",p),("first_actual_degree",d),("second_actual_degree",dd)]:self.assertEqual(r[key],max([k for k,c in enumerate(coeff)if c],default=None))
    count+=1
  self.assertEqual(count,19530)
 def test_invalid_literal(self):
  for v in [True,[],[7],[-7],[False],[1.5],["2"],[1]*8]:
   x=s.dec(self.raw);x["cases"][0]["coefficients"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"coefficientstep.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
