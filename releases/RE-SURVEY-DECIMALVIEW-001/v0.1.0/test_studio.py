import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
from decimal import Decimal,ROUND_HALF_EVEN,localcontext
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["first"]["displays"][0]["display"],"0.12");self.assertEqual(r[0]["second"]["displays"][0]["display"],"0.14");self.assertTrue(r[1]["comparison"][1]["same_display_value"]);self.assertFalse(r[1]["same_exact_fraction"]);self.assertEqual(r[2]["first"]["displays"][0]["display"],"-0.00");self.assertTrue(r[2]["comparison"][0]["same_display_value"]);self.assertFalse(r[2]["comparison"][0]["same_literal_display"]);self.assertEqual(r[3]["first"]["displays"][2]["display"],"0.000000000000");self.assertEqual(r[3]["second"]["displays"][2]["display"],"0.000000000002")
 def test_native_exponent_spelling(self):
  for v in ("0","-1/2000000000000","1/2000000000000","3/2000000000000"):
   r=s.inspect(v)
   self.assertEqual(format(Decimal(r["native_twelve_place_literal"]),"f"),r["displays"][-1]["display"])
  self.assertEqual(s.inspect("0")["native_twelve_place_literal"],"0E-12")
  self.assertEqual(s.inspect("3/2000000000000")["native_twelve_place_literal"],"2E-12")
 def test_reference(self):
  count=0
  for n,d,p in itertools.product(range(-25,26),[2,3,7,8,9,16,20,100,200,20000,2000000000000,999999999999999],(2,4,12)):
   q=F(n,d);r=s.rounding(q,p)
   with localcontext() as c:
    c.prec=100;v=(Decimal(q.numerator)/Decimal(q.denominator)).quantize(Decimal(1).scaleb(-p),rounding=ROUND_HALF_EVEN)
   self.assertEqual(r["display"],format(v,"f"));self.assertEqual(F(r["signed_display_difference"]),F(v)-q);count+=1
  self.assertEqual(count,1836)
 def test_invalid_literal(self):
  for v in [True,"1/0","1.5","21","2/-1",None]:
   x=s.dec(self.raw);x["cases"][0]["first"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"decimalview.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
