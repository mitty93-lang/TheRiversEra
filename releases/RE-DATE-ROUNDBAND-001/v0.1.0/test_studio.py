import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["floor_3dp"],"-0.002");self.assertEqual(r[0]["ceiling_3dp"],"-0.001");self.assertEqual(r[0]["nearest_half_even_3dp"],"-0.002");self.assertTrue(r[0]["halfway"]);self.assertEqual(r[1]["nearest_half_even_3dp"],"0.000");self.assertTrue(r[2]["exact_at_3dp"]);self.assertFalse(r[2]["halfway"])
 def test_reference(self):
  def rendered(i):return ("-"if i<0 else "")+str(abs(i)//1000)+"."+str(abs(i)%1000).zfill(3)
  count=0
  for n in list(range(-10000,10001))+[-9999999,-9999500,9999500,9999999]:
   r=s.compare(n);q=n//1000;h=q if n==q*1000 else q+1;d=n-q*1000;t=q if d<500 or d==500 and q%2==0 else h
   self.assertEqual(r["floor_3dp"],rendered(q));self.assertEqual(r["ceiling_3dp"],rendered(h));self.assertEqual(r["nearest_half_even_3dp"],rendered(t));self.assertEqual(r["halfway"],d==500);self.assertEqual(r["exact_at_3dp"],not d);self.assertEqual(F(r["floor_gap"]),F(n-q*1000,1000000));self.assertEqual(F(r["ceiling_gap"]),F(h*1000-n,1000000));count+=1
  self.assertEqual(count,20005)
 def test_invalid_literal(self):
  for v in [True,[],10000000,-10000000,False,1.5,"2",None]:
   x=s.dec(self.raw);x["cases"][0]["millionths"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"roundband.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
