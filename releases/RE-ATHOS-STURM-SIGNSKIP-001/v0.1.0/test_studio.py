import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["zero_positions"],[2,4]);self.assertEqual(r[0]["raw_symbol_change_count"],4);self.assertEqual(r[0]["zero_skipped_sign_flip_count"],1);self.assertEqual(r[0]["nonzero_signs"],"++-");self.assertTrue(r[1]["all_zero"]);self.assertTrue(r[1]["no_nonzero_pair"]);self.assertEqual(r[2]["zero_skipped_sign_flip_count"],2)
 def test_reference(self):
  count=0
  for n in range(1,9):
   for v in itertools.product("+0-",repeat=n):
    v="".join(v);r=s.compare(v);previous=None;flips=0;pairs=[]
    for i,ch in enumerate(v,1):
     if ch=="0":continue
     if previous is not None:
      j,last=previous;flips+=ch!=last;pairs.append((j,i,i-j-1,ch!=last))
     previous=(i,ch)
    self.assertEqual(r["zero_skipped_sign_flip_count"],flips);self.assertEqual([(t["from_position"],t["to_position"],t["skipped_zero_count"],t["flips"])for t in r["nonzero_pairs"]],pairs);self.assertEqual(r["raw_change_to_positions"],[i for i in range(2,n+1)if v[i-2]!=v[i-1]]);self.assertEqual(r["all_zero"],set(v)=={"0"});count+=1
  self.assertEqual(count,9840)
 def test_invalid_literal(self):
  for v in [True,[],0,"","A","+- ","+"*11,"−0"]:
   x=s.dec(self.raw);x["cases"][0]["signs"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"signskip.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
