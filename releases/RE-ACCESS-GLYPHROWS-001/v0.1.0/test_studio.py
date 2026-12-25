import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["codepoint_max_rows"],[1]);self.assertEqual(r[0]["utf8_max_rows"],[2]);self.assertFalse(r[0]["same_max_row_set"]);self.assertTrue(r[1]["no_rows"]);self.assertEqual(r[2]["empty_rows"],[1,2]);self.assertEqual(r[2]["codepoint_max_rows"],[1,2])
 def test_reference(self):
  count=0
  tokens=[("",0,0),("A",1,1),("AB",2,2),("é",1,2),("界",1,3),("e\u0301",2,3),("界界",2,6),("AB ",3,3)]
  for pairs in itertools.product(tokens,repeat=4):
   r=s.compare([t[0]for t in pairs]);cs=[t[1]for t in pairs];bs=[t[2]for t in pairs]
   self.assertEqual(r["codepoint_total"],sum(cs));self.assertEqual(r["utf8_byte_total"],sum(bs));self.assertEqual(r["codepoint_max_rows"],[i+1 for i,v in enumerate(cs)if v==max(cs)]);self.assertEqual(r["utf8_max_rows"],[i+1 for i,v in enumerate(bs)if v==max(bs)]);self.assertEqual(r["longest_codepoints"],max(cs));self.assertEqual(r["longest_utf8_bytes"],max(bs));count+=1
  self.assertEqual(count,4096)
 def test_invalid_literal(self):
  for v in [True,"A",["X"],["A"*13],["A"]*9,[None],["A\nB"]]:
   x=s.dec(self.raw);x["cases"][0]["rows"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"glyphrows.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
