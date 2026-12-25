import itertools,subprocess,sys,tempfile,unittest,zipfile,shutil
from pathlib import Path
from fractions import Fraction as F
import studio as s
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.r=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  v=s.evaluate(self.raw);r=s.dec(v["report.json"]);self.assertEqual([a["right_minus_left_seconds"] for a in r["answers"]],["0","1/1000000000000000000","-1/1000000000000000000","0"]);self.assertEqual(r["equal_groups"][0]["cards"],["a","b","d"]);self.assertNotIn(b"left-earlier",v["worksheet.md"]);self.assertEqual(v["source.json"],self.raw)
 def test_independent_reference(self):
  count=0
  for oa,ob,ma,mb,fa,fb in itertools.product([-90,0,90],[-90,0,90],[30,1430],[30,1430],[0,1],[0,1]):
   def format_(m,o,f):
    h,minute=divmod(m,60);oh,om=divmod(abs(o),60);return f"2000-01-02T{h:02}:{minute:02}:00.{f:018}"+("+" if o>=0 else "-")+f"{oh:02}:{om:02}"
   x={"title":"Fictional clock cards","cards":[{"id":"a","text":format_(ma,oa,fa)},{"id":"b","text":format_(mb,ob,fb)}],"questions":[{"left":"a","right":"b"}]}
   actual=s.dec(s.evaluate(s.enc(x))["report.json"])["answers"][0]
   expected=F((mb-ob-ma+oa)*60)+F(fb-fa,10**18)
   self.assertEqual(F(actual["right_minus_left_seconds"]),expected)
   self.assertEqual(actual["relation"],"equal" if not expected else ("left-earlier" if expected>0 else "left-later"))
   count+=1
  self.assertEqual(count,144)
 def test_invalid(self):
  for v in ["2026-01-02T00:00:00Z","2000-01-02T00:00:60Z","2000-01-02T00:00:00","2000-01-02T00:00:00+24:00","2000-01-02T00:00:00.1234567890123456789Z","2000-01-00T00:00:00Z"]:
   x=s.dec(self.raw);x["cards"][0]["text"]=v
   with self.assertRaises(ValueError):s.evaluate(s.enc(x))
  x=s.dec(self.raw);x["questions"][0]["right"]="unknown"
  with self.assertRaises(ValueError):s.evaluate(s.enc(x))
  with self.assertRaises(ValueError):s.evaluate(b'{"title":"a","title":"b"}')
 def test_cli_replay(self):
  base=[sys.executable,"-B",str(H/"studio.py")];src=H/"examples/lesson.json";out=self.r/"lesson.zip"
  def run(*a):return subprocess.run(base+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",src,out).returncode,0);self.assertEqual(run("verify",src,out).returncode,0);self.assertEqual(run("build",src,out).returncode,2)
  self.assertEqual(out.read_bytes(),s.packet(self.raw))
  with zipfile.ZipFile(out) as z:f={n:z.read(n) for n in z.namelist()}
  f["answer-key.md"]=b"wrong";f["manifest.json"]=s.enc({"schema":"clockcards.files.v1","files":{k:s.sha(v) for k,v in f.items() if k!="manifest.json"}})
  alt=self.r/"changed.zip"
  with zipfile.ZipFile(alt,"w") as z:
   for k,v in f.items():z.writestr(k,v)
  self.assertEqual(run("verify",src,alt).returncode,2)
 def test_optimized_omission(self):
  d=self.r/"copy";shutil.copytree(H,d,ignore=shutil.ignore_patterns("__pycache__"));m=d/"SHA256SUMS";m.write_bytes(b"".join(x for x in m.read_bytes().splitlines(keepends=True) if not x.endswith(b"  studio.py\n")))
  p=self.r/"missing.zip";self.assertNotEqual(subprocess.run([sys.executable,"-OB",str(d/"package.py"),str(p)],capture_output=True).returncode,0);self.assertFalse(p.exists())
if __name__=="__main__":unittest.main()
