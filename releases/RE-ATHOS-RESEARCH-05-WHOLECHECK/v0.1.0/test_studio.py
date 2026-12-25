import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["total"],"5/6");self.assertEqual(r[0]["missing_to_one"],"1/6");self.assertEqual(r[1]["category"],"exact");self.assertEqual(r[2]["excess_over_one"],"1/2");self.assertEqual(r[3]["total"],"0")
 def test_reference(self):
  count=0
  options=[(0,1),(1,3),(1,2),(2,3),(1,1),(2,4),(5,6)]
  for n in range(1,6):
   for row in itertools.product(options,repeat=n):
    den=1
    for _,d in row:den*=d
    num=sum(a*(den//d)for a,d in row);r=s.compare([f"{a}/{d}"for a,d in row]);gap=den-num
    self.assertEqual(F(r["total"]),F(num,den));self.assertEqual(F(r["difference_to_one"]),F(gap,den));self.assertEqual(F(r["missing_to_one"]),F(max(0,gap),den));self.assertEqual(F(r["excess_over_one"]),F(max(0,-gap),den));self.assertEqual(r["category"],"under" if num<den else "over" if num>den else "exact");self.assertEqual(r["equal_whole"],num==den);count+=1
  self.assertEqual(count,19607)
 def test_invalid_literal(self):
  for v in [[],["2/1"],[False],["1/2"]*7,[1],["1/0"],["01/3"],["-1/2"],["1/7"]]:
   x=s.dec(self.raw);x["cases"][0]["fractions"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"wholecheck.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
