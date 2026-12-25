import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["value_at_argument"],"17");self.assertEqual(r[0]["value_at_mirror"],"9");self.assertEqual(r[0]["even_value"],"13");self.assertEqual(r[0]["odd_value"],"4");self.assertTrue(r[1]["equal_values_at_given_pair"]);self.assertFalse(r[1]["no_odd_terms"]);self.assertTrue(r[2]["zero_polynomial"])
 def test_reference(self):
  count=0
  for n in range(1,6):
   for p,t in itertools.product(itertools.product(range(-2,3),repeat=n),range(-3,4)):
    r=s.compare(list(p),t);plus=sum(x*t**i for i,x in enumerate(p));minus=sum(x*(-t)**i for i,x in enumerate(p));even=sum(p[i]*t**i for i in range(0,n,2));odd=sum(p[i]*t**i for i in range(1,n,2))
    self.assertEqual(F(r["value_at_argument"]),plus);self.assertEqual(F(r["value_at_mirror"]),minus);self.assertEqual(F(r["half_sum"]),even);self.assertEqual(F(r["half_difference"]),odd);self.assertEqual(r["no_odd_terms"],not any(p[1::2]));self.assertEqual(r["no_even_terms"],not any(p[::2]));self.assertEqual(r["equal_values_at_given_pair"],plus==minus);count+=1
  self.assertEqual(count,27335)
 def test_invalid_literal(self):
  for key,v in [("coefficients",[]),("coefficients",[4]),("coefficients",[False]),("coefficients",[1]*7),("argument",4),("argument",False),("argument",1.5)]:
   x=s.dec(self.raw);x["cases"][0][key]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"mirrorpower.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
