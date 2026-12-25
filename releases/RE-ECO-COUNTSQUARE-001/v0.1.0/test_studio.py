import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["sum_squares"],14);self.assertEqual(r[0]["square_of_sum"],4);self.assertEqual(r[0]["cross_product_sum"],-5);self.assertTrue(r[1]["equal_square_totals"]);self.assertFalse(r[1]["all_values_zero"]);self.assertTrue(r[2]["all_values_zero"])
 def test_reference(self):
  count=0
  for n in range(1,6):
   for v in itertools.product(range(-2,3),repeat=n):
    r=s.compare(list(v));sq=sum(sum([abs(x)]*abs(x))for x in v);total=sum(v);pair_expected=[sum([v[i]]*abs(v[j]))*(-1 if v[j]<0 else 1)for i in range(n)for j in range(i+1,n)]
    self.assertEqual(r["sum_squares"],sq);self.assertEqual(r["square_of_sum"],total*total);self.assertEqual([x["product"]for x in r["pair_products"]],pair_expected);self.assertEqual(r["cross_product_sum"],sum(pair_expected));self.assertEqual(r["equal_square_totals"],sq==total*total);self.assertEqual(r["all_values_zero"],not any(v));count+=1
  self.assertEqual(count,3905)
 def test_invalid_literal(self):
  for v in [True,[],[7],[-7],[False],[1.5],["2"],[0]*9]:
   x=s.dec(self.raw);x["cases"][0]["values"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"countsquare.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
