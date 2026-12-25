import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["positive_common_divisors"],[1,2,3,6]);self.assertEqual(r[0]["reduced_signed_pair"],[-2,3]);self.assertIsNone(r[1]["positive_common_divisors"]);self.assertEqual(r[1]["native_gcd"],0);self.assertEqual(r[2]["positive_common_divisors"],[1,2,4,8]);self.assertTrue(r[2]["one_zero"])
 def test_reference(self):
  count=0
  for x,y in itertools.product(range(-24,25),repeat=2):
   r=s.compare(x,y);ds=[]
   if x or y:
    for d in range(1,25):
     if any(d*k==x for k in range(-24,25))and any(d*k==y for k in range(-24,25)):ds.append(d)
    self.assertEqual(r["positive_common_divisors"],ds);self.assertEqual(r["greatest_positive_common_divisor"],max(ds));self.assertEqual([max(ds)*v for v in r["reduced_signed_pair"]],[x,y])
   else:
    self.assertIsNone(r["positive_common_divisors"]);self.assertIsNone(r["greatest_positive_common_divisor"]);self.assertIsNone(r["reduced_signed_pair"])
   self.assertEqual(r["one_zero"],(x==0)!=(y==0));count+=1
  self.assertEqual(count,2401)
 def test_invalid_literal(self):
  for v in [True,[],25,-25,0.5,"1",None]:
   x=s.dec(self.raw);x["cases"][0]["left"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"commonfactor.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
