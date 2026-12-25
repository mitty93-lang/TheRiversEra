import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["matching_positions"],[3]);self.assertEqual(r[0]["exact_match_fraction"],"1/3");self.assertTrue(r[0]["same_symbol_counts"]);self.assertFalse(r[0]["all_positions_equal"]);self.assertTrue(r[1]["all_positions_equal"])
 def test_reference(self):
  count=0
  for n in range(1,5):
   words=["".join(x)for x in itertools.product("ABC",repeat=n)]
   for a,b in itertools.product(words,repeat=2):
    r=s.compare(a,b);same=[i+1 for i in range(n)if a[i]==b[i]]
    self.assertEqual(r["matching_positions"],same);self.assertEqual(r["different_positions"],[i for i in range(1,n+1)if i not in same]);self.assertEqual(F(r["exact_match_fraction"]),F(len(same),n));self.assertEqual(r["same_symbol_counts"],sorted(a)==sorted(b))
    for x,y in itertools.product("ABC",repeat=2):self.assertEqual(r["pair_table"][x][y],list(zip(a,b)).count((x,y)))
    count+=1
  self.assertEqual(count,7380)
 def test_invalid_literal(self):
  for v in [True,"","ABCD","ab","AA","AAAAAAAAA",["A","A","B"]]:
   x=s.dec(self.raw);x["cases"][0]["before"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"letterpair.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
