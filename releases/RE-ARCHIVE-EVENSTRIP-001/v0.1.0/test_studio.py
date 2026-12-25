import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["spacer_positions"],[4,8]);self.assertEqual(r[0]["empty_rows"],[2]);self.assertIsNone(r[0]["rows"][1]["first_token_position"]);self.assertEqual(r[0]["final_slots"],8);self.assertEqual(r[1]["final_slots"],0);self.assertTrue(r[1]["all_rows_even"])
 def test_reference(self):
  count=0
  for v in itertools.product(range(9),repeat=4):
   r=s.compare(list(v));strip=[]
   for i,n in enumerate(v,1):
    prior=len(strip);strip.extend([i]*n)
    if n in (1,3,5,7):strip.append(None)
    t=r["rows"][i-1];positions=[j+1 for j,x in enumerate(strip)if x==i]
    self.assertEqual(t["slots_before"],prior);self.assertEqual(t["slots_after"],len(strip));self.assertEqual(t["first_token_position"],min(positions)if positions else None);self.assertEqual(t["last_token_position"],max(positions)if positions else None)
   self.assertEqual(r["spacer_positions"],[j+1 for j,x in enumerate(strip)if x is None]);self.assertEqual(r["final_slots"],len(strip));self.assertEqual(r["token_total"],sum(v));count+=1
  self.assertEqual(count,6561)
 def test_invalid_literal(self):
  for v in [True,[],[9],[-1],[False],[1.5],["2"],[1]*9]:
   x=s.dec(self.raw);x["cases"][0]["counts"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"evenstrip.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
