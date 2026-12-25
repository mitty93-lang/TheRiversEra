import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["ordered_labels"],["red","red","blue","red"]);self.assertEqual(r[0]["distinct_used_symbols"],3);self.assertEqual(r[0]["distinct_used_labels"],2);self.assertFalse(r[0]["same_distinct_count"]);self.assertEqual(r[1]["unused_symbols"],["C"]);self.assertTrue(r[1]["same_distinct_count"])
 def test_reference(self):
  count=0;keys="ABC";colors=["red","blue","green"]
  for m,v in itertools.product(itertools.product(colors,repeat=3),itertools.product(keys,repeat=4)):
   mapping=dict(zip(keys,m));seq="".join(v);expected=[m[keys.index(k)]for k in v];r=s.compare(mapping,seq)
   self.assertEqual(r["ordered_labels"],expected);self.assertEqual(r["label_counts"],{k:sum(x==k for x in expected)for k in colors});self.assertEqual(r["symbol_counts"],{k:sum(x==k for x in v)for k in keys});self.assertEqual(r["unused_symbols"],[k for k in keys if k not in v]);self.assertEqual(r["same_distinct_count"],len(set(v))==len(set(expected)));count+=1
  self.assertEqual(count,2187)
 def test_invalid_literal(self):
  for key,v in [("mapping",{}),("mapping",{"AB":"red"}),("mapping",{"A":"path"}),("mapping",{"A":"red"}),("sequence","D"),("sequence",""),("sequence","A"*9),("sequence",True)]:
   x=s.dec(self.raw);x["cases"][0][key]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"labelorder.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
