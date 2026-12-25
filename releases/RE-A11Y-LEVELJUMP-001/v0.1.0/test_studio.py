import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["up_jump_count"],2);self.assertEqual(r[0]["upward_omission_occurrences"],4);self.assertEqual(r[0]["distinct_upward_omitted_numbers"],[2,3]);self.assertEqual(r[0]["same_count"],1);self.assertEqual(r[0]["down_count"],1);self.assertEqual(r[1]["transitions"],[]);self.assertEqual(r[1]["net_change"],0)
 def test_reference(self):
  count=0
  for values in itertools.product(range(1,7),repeat=5):
   r=s.compare(list(values));all_missing=[];kinds=[]
   for i in range(4):
    a,b=values[i:i+2];omitted=[j for j in range(1,7)if a<j<b];kind="up_jump"if omitted else "up_one"if b>a else "same"if a==b else "down";all_missing+=omitted;kinds.append(kind)
    self.assertEqual(r["transitions"][i]["omitted_upward_numbers"],omitted);self.assertEqual(r["transitions"][i]["kind"],kind);self.assertEqual(r["transitions"][i]["difference"],b-a)
   self.assertEqual(r["upward_omission_occurrences"],len(all_missing));self.assertEqual(r["distinct_upward_omitted_numbers"],sorted(set(all_missing)));self.assertEqual(r["net_change"],values[-1]-values[0]);self.assertEqual(sum(r[k+"_count"]for k in ("up_one","up_jump","same","down")),4);count+=1
  self.assertEqual(count,7776)
 def test_invalid_literal(self):
  for v in [True,[],[0],[7],[-1],[False],[1.5],["2"],[1]*11]:
   x=s.dec(self.raw);x["cases"][0]["values"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"leveljump.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
