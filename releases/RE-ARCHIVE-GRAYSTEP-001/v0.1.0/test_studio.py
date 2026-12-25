import itertools,subprocess,sys,tempfile,unittest,zipfile,shutil,json,struct
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.r=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  v=s.evaluate(self.raw);r=s.decode(v["report.json"]);self.assertEqual(len(r["trials"]),8);self.assertEqual(r["source_audit"]["bytes_per_sample"],2)
  self.assertEqual(r["trials"][0]["grid"],[[0,0,0,0],[1,1,2,3]])
  self.assertEqual(r["trials"][1]["grid"],[[0,0,1,1],[1,2,3,3]])
  self.assertEqual(r["trials"][-1]["exact_cells"],8);self.assertEqual(r["trials"][-1]["audit"]["bytes_per_sample"],2)
  self.assertNotIn(b"Mean absolute difference",v["worksheet.html"])
 def test_reference(self):
  count=0
  for a in range(1,24):
   for b in range(1,a+1):
    for x in range(a+1):
     q=F(x*b,a);floor=max(i for i in range(b+1) if i<=q);nearest=min(range(b+1),key=lambda i:(abs(i-q),-i))
     self.assertEqual(s.quantize(x,a,b,"floor"),floor);self.assertEqual(s.quantize(x,a,b,"nearest-half-up"),nearest);count+=2
  self.assertEqual(count,9200)
 def test_wire(self):
  for m in (1,3,255,256,1023,65535):
   rows=[[0,m//2,m]];x=s.enc({"title":"<fiction>","maxval":m,"rows":rows,"target_maxvals":[m]})
   v=s.evaluate(x);b=v["source-grid.pgm"];payload=b.split(b"\n",3)[-1]
   self.assertEqual(payload,bytes(rows[0]) if m<256 else struct.pack(">HHH",*rows[0]))
   self.assertIn(b"&lt;fiction&gt;",v["worksheet.html"]);self.assertNotIn(b"<fiction>",v["worksheet.html"])
 def test_invalid(self):
  for k,v in [("maxval",True),("rows",[[0],[0,1]]),("rows",[[1024]]),("rows",[[False]]),("target_maxvals",[3,3]),("target_maxvals",[1024])]:
   x=s.decode(self.raw);x[k]=v
   with self.assertRaises(ValueError):s.evaluate(s.enc(x))
  with self.assertRaises(ValueError):s.evaluate(b'{"title":"a","title":"b"}')
 def test_cli_replay_and_manifest(self):
  cli=[sys.executable,"-B",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.r/"lesson.zip"
  def run(*a):return subprocess.run(cli+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  original=out.read_bytes();out.write_bytes(original+b"x");self.assertEqual(run("verify",src,out).returncode,2)
  d=self.r/"copy";shutil.copytree(H,d,ignore=shutil.ignore_patterns("__pycache__"));m=d/"SHA256SUMS";m.write_bytes(b"".join(x for x in m.read_bytes().splitlines(keepends=True) if not x.endswith(b"  studio.py\n")))
  z=self.r/"missing.zip";self.assertNotEqual(subprocess.run([sys.executable,"-OB",str(d/"package.py"),str(z)],capture_output=True).returncode,0);self.assertFalse(z.exists())
if __name__=="__main__":unittest.main()
