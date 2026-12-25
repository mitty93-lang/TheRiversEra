import ast,json,tempfile,subprocess,sys,zipfile,io
from datetime import date,timedelta
from pathlib import Path
from unittest import TestCase,mock
from weekboundary import year_report,evaluate,bundle,sha
class CalendarTests(TestCase):
    def test_native_fragment(self):
        p=Path("upstream/week_arithmetic.py").read_bytes()
        self.assertEqual(sha(p),"3c97529d34d19a01214e97264ea0a8a5b224fc51fec0856680b7c941baf9e415")
        t=ast.parse(p.decode())
        self.assertEqual([type(x).__name__ for x in t.body],["ImportFrom","FunctionDef","FunctionDef","FunctionDef"])
        self.assertEqual({x.name:sha(ast.get_source_segment(p.decode(),x).encode()) for x in t.body if isinstance(x,ast.FunctionDef)},{"first_monday":"5b08413f65d6f657f1e73c6c8552d76ba9508693683d4da571d8b4bdd11cf9db","to_week":"0e700d8362d4fb00598fc09215320968c4f8bbab2226e0b19ceaa32bf4c0718d","from_week":"2c996482c01e49e553b377ce80494a95cf0361513ebf58b9be14bf30550f6d69"})
        self.assertEqual({p.name for p in Path("upstream").iterdir()},{"LICENSE","NOTICE","week_arithmetic.py"})
    def test_full_gregorian_reference(self):
        count=0;leaps=0
        for y in range(2000,2400):
            got=year_report(y);w=date(y,12,28).isocalendar().week
            self.assertEqual(got["week_count"],w)
            self.assertEqual(got["week53_exists"],w==53)
            leaps+=w==53
            self.assertEqual(got["first_monday"],date.fromisocalendar(y,1,1).isoformat())
            self.assertEqual(got["last_sunday"],date.fromisocalendar(y,w,7).isoformat())
            for i,d in enumerate(got["boundary_days"]):
                g=date(y,12,28)+timedelta(days=i);wy,ww,k=g.isocalendar()
                self.assertEqual(d,{"calendar_date":g.isoformat(),"week_date":f"{wy:04d}-W{ww:02d}-{k}","classification":"same-calendar-year" if wy==g.year else "different-week-year"});count+=1
        self.assertEqual(count,5600);self.assertEqual(leaps,71)
    def test_example_plain(self):
        raw=Path("EXAMPLE.json").read_bytes();r=evaluate(raw)
        self.assertEqual([x["week_count"] for x in r["years"]],[53,52,53,52])
        self.assertEqual(r["years"][0]["boundary_days"][4]["week_date"],"2015-W53-5")
        self.assertEqual(bundle(raw),Path("EXAMPLE-PACKET.zip").read_bytes())
        with zipfile.ZipFile(io.BytesIO(bundle(raw))) as z:
            self.assertEqual(set(z.namelist()),{"manifest.json","worksheet.txt","answer-key.txt","lesson.json","report.json"})
            self.assertNotIn(b"2015-W53-5",z.read("worksheet.txt"));self.assertIn(b"2015-W53-5",z.read("answer-key.txt"))
    def test_limits(self):
        x=json.loads(Path("EXAMPLE.json").read_bytes())
        for bad in ([True],[1600],[9899],[2020,2020],[2020.0],[]):
            x["years"]=bad
            with self.assertRaises(ValueError):evaluate(json.dumps(x).encode())
        x["years"]=[1601,9898];self.assertEqual(len(evaluate(json.dumps(x).encode())["years"]),2)
        with self.assertRaises(ValueError):evaluate(b'{"schema":1,"schema":2}')
    def test_actual_replay_and_limit(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"out.zip";raw=Path("EXAMPLE.json").read_bytes()
            run=lambda *a:subprocess.run([sys.executable,"-OB","weekboundary.py",*a],capture_output=True)
            self.assertEqual(run("build","EXAMPLE.json",str(p)).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),sha(p.read_bytes())).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),"0"*64).returncode,2)
            with mock.patch("weekboundary.MAX_PACKET",16):
                with self.assertRaises(ValueError):bundle(raw)
