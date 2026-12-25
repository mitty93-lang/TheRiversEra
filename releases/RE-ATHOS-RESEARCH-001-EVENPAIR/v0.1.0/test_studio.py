import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["pair_sum_types"],[["even","odd"],["odd","even"],["even","odd"]]);self.assertEqual(r[0]["even_sum_count"],3);self.assertEqual(r[0]["odd_sum_count"],3);self.assertTrue(r[0]["counts_equal"]);self.assertEqual(r[1]["even_sum_count"],4);self.assertEqual(r[1]["odd_sum_count"],0)
 def test_reference(self):
  count=0
  def even(x):return abs(x)in (0,2,4,6)
  for v,w in itertools.product(itertools.product(range(-3,4),repeat=2),repeat=2):
   a,b=list(v),list(w);r=s.compare(a,b);table=[["even"if even(x+y)else "odd"for y in b]for x in a];e=sum(t.count("even")for t in table)
   self.assertEqual(r["pair_sum_types"],table);self.assertEqual(r["even_sum_count"],e);self.assertEqual(r["odd_sum_count"],4-e);self.assertEqual(r["even_even_pairs"],sum(even(x)and even(y)for x in a for y in b));self.assertEqual(r["odd_odd_pairs"],sum(not even(x)and not even(y)for x in a for y in b));self.assertEqual(r["total_pairs"],4);count+=1
  self.assertEqual(count,2401)
 def test_invalid_literal(self):
  for v in [True,[],[7],[-7],[False],[1.5],["2"],[1]*7]:
   x=s.dec(self.raw);x["cases"][0]["left"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"evenpair.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
