import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["first_row"],["-1","-5/2","1/2"]);self.assertEqual(r[0]["chained_row"],["-1/3","-5/6","1/6"]);self.assertFalse(r[0]["product_positive"]);self.assertTrue(r[1]["same_values_after_chain"]);self.assertTrue(r[1]["product_positive"])
 def test_reference(self):
  count=0;div=[i for i in range(-6,7)if i]
  for vs,a,b in itertools.product(itertools.product(range(-2,3),repeat=3),div,div):
   r=s.compare(list(vs),a,b);expected=[F(x,a*b)for x in vs];first=[F(x,a)for x in vs]
   self.assertEqual(r["first_row"],list(map(str,first)));self.assertEqual(r["chained_row"],list(map(str,expected)));self.assertEqual(r["direct_row"],r["chained_row"]);self.assertEqual(r["reversed_divisor_order_row"],r["chained_row"]);self.assertEqual(list(map(F,r["restored_row"])),list(vs));self.assertEqual(F(r["chained_total"]),F(sum(vs),a*b));count+=1
  self.assertEqual(count,18000)
 def test_invalid_literal(self):
  for key,v in [("values",[]),("values",[13]),("values",[True]),("values",[0]*7),("first_divisor",0),("second_divisor",0),("first_divisor",7),("second_divisor",False),("second_divisor",1.5)]:
   x=s.dec(self.raw);x["cases"][0][key]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"dividechain.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
