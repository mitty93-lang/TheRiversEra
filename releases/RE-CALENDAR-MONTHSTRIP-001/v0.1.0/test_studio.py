import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual([p["ordinal_1_based"]for p in r[0]["patterns"]],[59,None,60]);self.assertFalse(r[0]["valid_in_all"]);self.assertEqual([p["ordinal_1_based"]for p in r[1]["patterns"]],[61,60,61]);self.assertEqual(r[2]["valid_pattern_count"],2);self.assertEqual(r[3]["valid_pattern_count"],0);self.assertTrue(r[4]["same_ordinal_all"])
 def test_reference(self):
  count=0;expected={"equal30":[30]*12,"second28":[31,28,31,30,31,30,31,31,30,31,30,31],"second29":[31,29,31,30,31,30,31,31,30,31,30,31]}
  labels={k:[(i,j)for i,n in enumerate(v,1)for j in range(1,n+1)]for k,v in expected.items()}
  for g,v in itertools.product(range(1,13),range(1,32)):
   r=s.compare(g,v);ords=[]
   for p in r["patterns"]:
    seq=labels[p["pattern"]];valid=(g,v)in seq;pos=seq.index((g,v))+1 if valid else None
    self.assertEqual(p["slot_valid"],valid);self.assertEqual(p["ordinal_1_based"],pos);self.assertEqual(p["remaining_after_slot"],len(seq)-pos if valid else None);self.assertEqual(p["before_group"],sum(x[0]<g for x in seq))
    if valid:ords.append(pos)
   self.assertEqual(r["valid_pattern_count"],len(ords));self.assertEqual(r["same_ordinal_all"],len(ords)==3 and len(set(ords))==1);self.assertEqual(r["max_minus_min_valid_ordinal"],max(ords)-min(ords)if ords else None);count+=1
  self.assertEqual(count,372)
 def test_invalid_literal(self):
  for key,v in [("group",True),("group",0),("group",13),("slot",0),("slot",32),("slot",1.5),("slot","2")]:
   x=s.dec(self.raw);x["cases"][0][key]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"monthstrip.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
