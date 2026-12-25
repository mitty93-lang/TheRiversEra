import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertTrue(r[0]["same_multiset"]);self.assertFalse(r[0]["same_order"]);self.assertFalse(r[0]["same_adjacent_total"]);self.assertEqual(r[0]["left"]["products"],[2,6]);self.assertEqual(r[0]["right"]["products"],[3,6]);self.assertTrue(r[1]["same_adjacent_total"]);self.assertFalse(r[1]["same_order"]);self.assertEqual(r[2]["left"]["pair_count"],0)
 def test_reference(self):
  count=0
  for v,w in itertools.product(itertools.product(range(-2,3),repeat=3),repeat=2):
   a,b=list(v),list(w);r=s.compare(a,b)
   for key,row in [("left",a),("right",b)]:
    p=[sum([row[i]]*abs(row[i+1]))*(-1 if row[i+1]<0 else 1)for i in range(2)]
    self.assertEqual(r[key]["products"],p);self.assertEqual(r[key]["adjacent_total"],sum(p));self.assertEqual(r[key]["reverse_total"],sum(p));self.assertEqual(r[key]["positive_products"],sum(x>0 for x in p));self.assertEqual(r[key]["negative_products"],sum(x<0 for x in p));self.assertEqual(r[key]["zero_products"],sum(x==0 for x in p))
   self.assertEqual(r["same_multiset"],all(a.count(k)==b.count(k)for k in range(-2,3)));self.assertEqual(r["same_order"],a==b);count+=1
  self.assertEqual(count,15625)
 def test_invalid_literal(self):
  for v in [True,[],[7,0,0],[-7,0,0],[False,0,0],[1.5,0,0],["2",0,0],[1]*9,[1,2]]:
   x=s.dec(self.raw);x["cases"][0]["left"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"neighborproduct.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
