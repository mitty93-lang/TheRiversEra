import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertTrue(r[0]["same_counts"]);self.assertFalse(r[0]["same_longest_by_color"]);self.assertEqual(r[0]["signed_run_count_change"],4);self.assertEqual(r[0]["signed_longest_changes"],{"R":-2,"B":-2});self.assertTrue(r[1]["same_longest_by_color"]);self.assertEqual(r[2]["first"]["longest"],{"R":0,"B":4})
 def test_reference(self):
  count=0
  for n in range(1,13):
   for row in itertools.product("RB",repeat=n):
    v="".join(row);r=s.inspect(v);starts=[0]+[i for i in range(1,n)if v[i]!=v[i-1]];ends=starts[1:]+[n]
    expected=[{"symbol":v[a],"start":a+1,"end":b,"length":b-a}for a,b in zip(starts,ends)]
    self.assertEqual(r["runs"],expected);self.assertEqual(r["longest"],{"R":max(map(len,v.split("B"))),"B":max(map(len,v.split("R")))});self.assertEqual(r["change_positions"],[i+1 for i in starts[1:]]);count+=1
  self.assertEqual(count,8190)
 def test_pairs(self):
  count=0
  for a,b in itertools.product(itertools.product("RB",repeat=4),repeat=2):
   a,b="".join(a),"".join(b);r=s.compare(a,b)
   self.assertEqual(r["changed_positions"],[i+1 for i in range(4)if a[i]!=b[i]]);self.assertEqual(r["same_counts"],a.count("R")==b.count("R"));self.assertEqual(r["signed_run_count_change"],sum(b[i]!=b[i-1]for i in range(1,4))-sum(a[i]!=a[i-1]for i in range(1,4)));count+=1
  self.assertEqual(count,256)
 def test_invalid_literal(self):
  for v in ["",None,"R","R G","R"*13]:
   x=s.dec(self.raw);x["cases"][0]["first"]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"beadrun.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
