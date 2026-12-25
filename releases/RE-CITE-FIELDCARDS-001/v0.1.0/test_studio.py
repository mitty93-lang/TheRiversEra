import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual([x["status"]for x in r[0]["rows"]],["same","different","unfilled"]);self.assertTrue(r[1]["all_fields_same"])
 def test_reference(self):
  count=0
  v=[("alpha","alpha"),(" ALPHA ","alpha"),("beta","beta"),("red blue","red blue"),("RED\t BLUE","red blue"),("cafe\u0301","café"),("CAFÉ","café")]
  for pairs in itertools.product(itertools.product(v,v+[(None,None)]),repeat=3):
   a={k:pair[0][0]for k,pair in zip(s.NAMES,pairs)};b={k:pair[1][0]for k,pair in zip(s.NAMES,pairs)}
   expected=["unfilled"if q[1]is None else "same"if p[1]==q[1]else "different"for p,q in pairs];r=s.compare(a,b)
   self.assertEqual([x["status"]for x in r["rows"]],expected);self.assertEqual(r["same_count"],expected.count("same"));self.assertEqual(r["different_count"],expected.count("different"));self.assertEqual(r["unfilled_count"],expected.count("unfilled"));count+=1
  self.assertEqual(count,175616)
 def test_invalid_literal(self):
  for v in [True,[],0,0.5,"unknown",None,"","red\nblue","a"*25]:
   x=s.dec(self.raw);x["cases"][0]["left"]["heading"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"fieldcards.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
