import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["total_subsets"],10);self.assertEqual(r[0]["wholly_in_prefix"],3);self.assertEqual(r[0]["prefix_count_fraction"],"3/10");self.assertEqual(r[0]["not_wholly_in_prefix"],7);self.assertTrue(r[1]["prefix_has_none"]);self.assertTrue(r[2]["prefix_has_all"]);self.assertTrue(r[2]["empty_subset_case"])
 def test_reference(self):
  count=0;witnesses=0
  for n in range(11):
   for i,k in itertools.product(range(n+1),repeat=2):
    rows=list(itertools.combinations(range(1,n+1),k));inside=[v for v in rows if all(x<=i for x in v)];r=s.compare(n,i,k)
    self.assertEqual(r["total_subsets"],len(rows));self.assertEqual(r["wholly_in_prefix"],len(inside));self.assertEqual(r["not_wholly_in_prefix"],len(rows)-len(inside));self.assertEqual(F(r["prefix_count_fraction"]),F(len(inside),len(rows)));self.assertEqual(F(r["other_count_fraction"]),F(len(rows)-len(inside),len(rows)));self.assertEqual(r["prefix_has_none"],not inside);self.assertEqual(r["prefix_has_all"],rows==inside);count+=1;witnesses+=len(rows)
  self.assertEqual(count,506);self.assertEqual(witnesses,20481)
 def test_invalid_literal(self):
  for key,v in [("total_cards",True),("total_cards",-1),("total_cards",11),("prefix_cards",6),("subset_size",6),("prefix_cards",1.5),("subset_size","2")]:
   x=s.dec(self.raw);x["cases"][0][key]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"nestedcount.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
