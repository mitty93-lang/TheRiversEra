import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile
from pathlib import Path
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw);self.assertEqual((r["candidate_count"],r["tree_count"],r["nontree_count"]),(4,3,1));self.assertEqual(r["component_count_profile"],{"1":3,"2":1});self.assertEqual(r["cofactor_counts"],[3]*4)
 def test_exhaustive(self):
  cases=witness=0
  for n in range(2,6):
   all_e=list(itertools.combinations(range(n),2))
   for mask in range(1<<len(all_e)):
    es=[e for i,e in enumerate(all_e)if mask>>i&1];r=s.analyze(s.enc({"title":"Invented graph","vertices":n,"edges":[list(e)for e in es]}));count=0
    for row in r["subsets"]:
     links=[es[i-1]for i in row["edge_ids"]];left=set(range(n));parts=0
     while left:
      found={min(left)}
      while True:
       new=found|{v for e in links for v in e if found.intersection(e)}
       if new==found:break
       found=new
      left-=found;parts+=1
     self.assertEqual(row["component_count"],parts);self.assertEqual(row["is_tree"],parts==1);count+=parts==1;witness+=1
    self.assertEqual(r["tree_count"],count);self.assertEqual(r["cofactor_counts"],[count]*n);cases+=1
  self.assertEqual(cases,1098);self.assertEqual(witness,13607)
 def test_complete(self):
  for n in range(2,6):
   r=s.analyze(s.enc({"title":"Complete abstract graph","vertices":n,"edges":[list(e)for e in itertools.combinations(range(n),2)]}));self.assertEqual(r["tree_count"],n**(n-2))
 def test_invalid_literal(self):
  for k,v in [("vertices",True),("edges",[[0,1],[1,0]]),("edges",[[0,0]]),("edges",[[0,4]]),("edges",[[0,1,3]])]:
   x=s.dec(self.raw);x[k]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";self.assertIn(x["title"].encode(),s.evaluate(s.enc(x))["worksheet.txt"])
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"treesubset.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
