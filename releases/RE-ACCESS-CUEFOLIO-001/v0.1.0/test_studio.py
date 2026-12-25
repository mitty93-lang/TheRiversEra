import copy,itertools,json,subprocess,sys,tempfile,unittest,zipfile,io,shutil
from pathlib import Path
import studio as s
H=Path(__file__).resolve().parent
class Studio(unittest.TestCase):
 def setUp(self):self.d=tempfile.TemporaryDirectory();self.root=Path(self.d.name);self.raw=(H/"examples/lesson.json").read_bytes()
 def tearDown(self):self.d.cleanup()
 def test_example(self):
  v=s.evaluate(self.raw);r=s.decode(v["report.json"]);self.assertEqual([len(r["audit"][k]["findings"]) for k in ("original","revised")],[2,0])
  self.assertEqual(v["source.json"],self.raw)
  self.assertEqual(r["comparisons"][1]["resolved"],["line_count","overlap","reading_rate"])
 def test_reference(self):
  count=0
  for dur,breaks,wpm,cpl,lines in itertools.product([1000,1500,3000,6000],[[],[1],[2],[1,2]],[60,120,180],[4,8,20],[1,2,3]):
   words=["red","blue","green"];bounds=[0,*breaks,len(words)]
   widths=[sum(map(len,words[a:b]))+b-a-1 for a,b in zip(bounds,bounds[1:])]
   expected=set()
   if len(words)*60000>wpm*dur:expected.add("reading_rate")
   if max(widths)>cpl:expected.add("line_length")
   if len(widths)>lines:expected.add("line_count")
   x={"title":"Fictional colors","criteria":{"wpm":wpm,"max_cpl":cpl,"max_lines":lines,"min_ms":1000,"max_ms":5000},"cues":[{"id":"one","words":words,"original":{"start_ms":0,"end_ms":dur,"breaks":breaks},"revised":{"start_ms":0,"end_ms":dur,"breaks":breaks}}]}
   if dur>5000:expected.add("long_duration")
   a=s.decode(s.evaluate(s.enc(x))["report.json"])["audit"]["original"]["findings"]
   self.assertEqual(set(a[0]["rules"] if a else []),expected)
   count+=1
  self.assertEqual(count,432)
 def test_negative(self):
  x=s.decode(self.raw)
  for v in ["<b>","a b","a\u200bb","-->","&amp;"]:
   z=copy.deepcopy(x);z["cues"][0]["words"][0]=v
   with self.assertRaises(ValueError):s.evaluate(s.enc(z))
  for b in [[0],[1,1],[7],[True],[2,1]]:
   z=copy.deepcopy(x);z["cues"][0]["revised"]["breaks"]=b
   with self.assertRaises(ValueError):s.evaluate(s.enc(z))
  with self.assertRaises(ValueError):s.evaluate(b'{"title":"a","title":"b"}')
 def test_cli_and_replay(self):
  base=[sys.executable,"-B",str(H/"studio.py")];lesson=H/"examples/lesson.json";out=self.root/"lesson.zip"
  def run(*a):return subprocess.run(base+list(map(str,a)),capture_output=True)
  self.assertEqual(run("build",lesson,out).returncode,0)
  self.assertEqual(run("verify",lesson,out).returncode,0)
  self.assertEqual(run("build",lesson,out).returncode,2)
  b=out.read_bytes();self.assertEqual(b,s.packet(self.raw))
  with zipfile.ZipFile(io.BytesIO(b)) as z:f={n:z.read(n) for n in z.namelist()}
  f["report.json"]=b"{}";f["manifest.json"]=s.enc({"schema":"cuefolio.v1","files":{k:s.sha(v) for k,v in f.items() if k!="manifest.json"}})
  changed=self.root/"changed.zip"
  with zipfile.ZipFile(changed,"w") as z:
   for k,v in f.items():z.writestr(k,v)
  self.assertEqual(run("verify",lesson,changed).returncode,2)
 def test_optimized_omit(self):
  target=self.root/"copy";shutil.copytree(H,target,ignore=shutil.ignore_patterns("__pycache__"))
  m=target/"SHA256SUMS";m.write_bytes(b"".join(x for x in m.read_bytes().splitlines(keepends=True) if not x.endswith(b"  studio.py\n")))
  out=self.root/"missing.zip"
  r=subprocess.run([sys.executable,"-OB",str(target/"package.py"),str(out)],capture_output=True)
  self.assertNotEqual(r.returncode,0);self.assertFalse(out.exists())
if __name__=="__main__":unittest.main()
