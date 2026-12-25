import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["divide_by_magnitude"],["-1","1/2","0","-1/2"]);self.assertEqual(r[0]["divide_by_signed_lead"],["1","-1/2","0","1/2"]);self.assertFalse(r[0]["two_rows_equal"]);self.assertTrue(r[1]["two_rows_equal"]);self.assertEqual(r[2]["restored_by_magnitude"],["-3"])
 def test_reference(self):
  count=0
  for n in range(1,6):
   for lead,tail in itertools.product([-3,-2,-1,1,2,3],itertools.product(range(-3,4),repeat=n-1)):
    row=[lead,*tail];r=s.compare(row);a=[F(x)for x in r["divide_by_magnitude"]];b=[F(x)for x in r["divide_by_signed_lead"]]
    for x,y,z in zip(row,a,b):
     self.assertEqual(y*abs(lead),x);self.assertEqual(z*lead,x);self.assertEqual(y,z if lead>0 else -z);self.assertEqual((y>0)-(y<0),(x>0)-(x<0))
    self.assertEqual(r["restored_by_magnitude"],[str(x)for x in row]);self.assertEqual(r["two_rows_equal"],lead>0);self.assertTrue(r["positive_division_preserves_signs"]);count+=1
  self.assertEqual(count,16806)
 def test_invalid_literal(self):
  for v in [[],[0],[False],[1]*7,[1.5],[5],[0,1],[1,True]]:
   x=s.dec(self.raw);x["cases"][0]["row"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"unitlead.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
