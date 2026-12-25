import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["before_sums"],[6,15,45]);self.assertEqual(r[0]["after_sums"],[6,15,45]);self.assertFalse(r[0]["identical_card_rows"]);self.assertEqual(r[1]["equal_sums"],[True,True,False]);self.assertTrue(r[2]["identical_card_rows"])
 def test_reference(self):
  count=0
  for a,b in itertools.product(itertools.product(range(3),repeat=4),repeat=2):
   w=[[1,1,1,1],[1,2,3,4],[1,4,9,16]]
   a,b=list(a),list(b);r=s.compare(a,b)
   av=[sum(x*y for x,y in zip(a,row))for row in w];bv=[sum(x*y for x,y in zip(b,row))for row in w]
   self.assertEqual(r["before_sums"],av);self.assertEqual(r["after_sums"],bv);self.assertEqual(r["signed_sum_changes"],[b-a for a,b in zip(av,bv)]);count+=1
  self.assertEqual(count,6561)
 def test_invalid_literal(self):
  for k,v in [("before",[True,1,2,3]),("before",[None,0,1,2]),("before",[6,0,1,2]),("after",[1,2,3])]:
   x=s.dec(self.raw);x["cases"][0][k]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"momentcards.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
