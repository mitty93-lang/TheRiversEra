import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["mean_per_row"],"3/8");self.assertEqual(r[0]["mean_per_copy"],"7/16");self.assertFalse(r[0]["means_equal"]);self.assertIsNone(r[1]["mean_per_copy"]);self.assertIsNone(r[1]["means_equal"]);self.assertEqual(r[2]["zero_copy_positions"],[1])
 def test_reference(self):
  count=0
  rows=[[n,d,w]for d in range(1,7)for n in range(d+1)for w in range(5)]
  for a,b in itertools.product(rows,repeat=2):
   r=s.compare([a,b]);x,y=F(a[0],a[1]),F(b[0],b[1]);expanded=[x]*a[2]+[y]*b[2]
   u=(x+y)/2;v=sum(expanded,F(0))/len(expanded)if expanded else None
   self.assertEqual(F(r["mean_per_row"]),u);self.assertEqual(r["mean_per_copy"],None if v is None else str(v));self.assertEqual(F(r["repeated_sum"]),sum(expanded,F(0)));self.assertEqual(r["means_equal"],None if v is None else u==v);count+=1
  self.assertEqual(count,18225)
 def test_invalid_literal(self):
  for v in [True,[],[[1,0,2]],[[7,6,1]],[[1,2,5]],[[1,2,False]],[[0.5,2,1]],[[1,2]],[[1,2,1]]*6]:
   x=s.dec(self.raw);x["cases"][0]["rows"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"fractionblend.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
