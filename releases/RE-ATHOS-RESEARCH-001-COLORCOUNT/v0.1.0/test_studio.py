import unittest,subprocess,sys,tempfile,shutil,itertools,json,zipfile,collections
from pathlib import Path
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.p=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  r=s.analyze(self.raw)["cases"];self.assertEqual(r[0]["total_subsets"],10);self.assertEqual(r[0]["color_grouped_counts"][0]["rows"],[{"count":0,"total":3},{"count":1,"total":6},{"count":2,"total":1}]);self.assertEqual(r[2]["total_subsets"],1)
 def test_reference(self):
  cases=witness=0
  for counts in itertools.product(range(5),repeat=3):
   if not sum(counts):continue
   cards=[(color,i)for color,n in zip(s.COLORS,counts)for i in range(n)]
   for size in range(len(cards)+1):
    expected=collections.Counter(tuple(sum(v[0]==k for v in subset)for k in s.COLORS)for subset in itertools.combinations(cards,size))
    q=s.compare(counts,size);got={tuple(r["counts"][k]for k in s.COLORS):r["total"]for r in q["compositions"]}
    self.assertEqual(got,dict(expected));self.assertEqual(q["total_subsets"],sum(expected.values()))
    for i,g in enumerate(q["color_grouped_counts"]):
     totals=collections.Counter()
     for v,c in expected.items():totals[v[i]]+=c
     self.assertEqual(g["rows"],[{"count":k,"total":v}for k,v in sorted(totals.items())])
    cases+=1;witness+=sum(expected.values())
  self.assertEqual(cases,874);self.assertEqual(witness,29790)
 def test_invalid_literal(self):
  for k,v in [("colors",{"red":True,"blue":0,"green":0}),("colors",{"red":0,"blue":0,"green":0}),("subset_size",6),("subset_size",-1)]:
   x=s.dec(self.raw);x["cases"][0][k]=v
   with self.assertRaises(ValueError):s.analyze(s.enc(x))
  with self.assertRaises(ValueError):s.analyze(b'{"title":"a","title":"b"}')
  x=s.dec(self.raw);x["title"]="![literal](https://example.invalid/)";f=s.evaluate(s.enc(x));self.assertIn(x["title"].encode(),f["worksheet.txt"]);self.assertTrue(all(k.endswith((".txt",".json"))for k in f))
 def test_cli_guard(self):
  cli=[sys.executable,"-OB",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.p/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  with zipfile.ZipFile(out) as z:members={n:z.read(n)for n in z.namelist()}
  members["answer-key.txt"]=b"wrong";members["manifest.json"]=s.enc({"schema":"colorcount.files.v1","files":{k:s.sha(v)for k,v in members.items()if k!="manifest.json"}});alt=self.p/"altered.zip"
  with zipfile.ZipFile(alt,"w")as z:
   for k,v in members.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
  d=self.p/"copy";shutil.copytree(H,d);m=d/"SHA256SUMS";orig=m.read_bytes();m.write_bytes(b"".join(x for x in orig.splitlines(keepends=True) if not x.endswith(b"  studio.py\n")));dest=self.p/"bad.zip";c=[sys.executable,"-OB",str(d/"package.py"),str(dest)];self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
  m.unlink();m.mkdir();self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists());m.rmdir();f=d/"saved";f.write_bytes(orig);m.symlink_to(f);self.assertNotEqual(subprocess.run(c,capture_output=True).returncode,0);self.assertFalse(dest.exists())
if __name__=="__main__":unittest.main()
