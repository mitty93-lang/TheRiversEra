import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["minimum_positions"],["3","5"]);self.assertEqual(r[0]["maximum_positions"],["1","4"]);self.assertEqual(r[0]["spread"],5);self.assertTrue(r[1]["constant_filled"]);self.assertIsNone(r[2]["spread"])
 def test_reference(self):
  count=0
  for n in range(1,7):
   for row in itertools.product([None,-2,-1,0,1,2],repeat=n):
    r=s.compare(list(row));filled=[x for x in row if x is not None];low=[];high=[]
    for i,x in enumerate(row):
     if x is not None:
      if all(x<=y for y in filled):low.append(str(i+1))
      if all(x>=y for y in filled):high.append(str(i+1))
    self.assertEqual(r["minimum_positions"],low);self.assertEqual(r["maximum_positions"],high);self.assertEqual(r["minimum_ties"],len(low));self.assertEqual(r["maximum_ties"],len(high));self.assertEqual(r["filled"],len(filled));self.assertEqual(r["blank"],n-len(filled));self.assertEqual(r["spread"],None if not filled else max(y-x for x in filled for y in filled));self.assertEqual(r["constant_filled"],bool(filled)and all(x==filled[0]for x in filled));count+=1
  self.assertEqual(count,55986)
 def test_invalid_literal(self):
  for v in [[],[5],[False],[1]*9,[1.5],["a"]]:
   x=s.dec(self.raw);x["cases"][0]["row"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"extremacards.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
