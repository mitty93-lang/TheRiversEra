import ast,json,tempfile,subprocess,sys,zipfile,io
from itertools import product
from fractions import Fraction as F
from pathlib import Path
from unittest import TestCase,mock
from weightstatus import evaluate,bundle,sha
class WeightTests(TestCase):
    def test_fragment(self):
        p=Path("upstream/weighted_arithmetic.py").read_bytes();t=ast.parse(p.decode())
        self.assertEqual(sha(p),"3cbfb4a08b6084e2208fa52b086eee7c4a03accccca461686e33a3e50fa27ac1")
        self.assertEqual([type(x).__name__ for x in t.body],["ImportFrom","ImportFrom","FunctionDef","FunctionDef","ClassDef","FunctionDef"])
        self.assertEqual({x.name for x in t.body if isinstance(x,(ast.FunctionDef,ast.ClassDef))},{"rounded","display","Item","weighted"})
        self.assertEqual({p.name for p in Path("upstream").iterdir()},{"LICENSE","NOTICE","weighted_arithmetic.py"})
    def test_independent_arithmetic(self):
        count=0
        for statuses in product(("filled","zero","blank","omit"),repeat=3):
            for weights in ((40,30,30),(100,0,0),(10,20,70)):
                cs=[]
                for i,s in enumerate(statuses):
                    c={"state":s,"capacity":str(i+3)+"/2"}
                    if s=="filled":c["value"]="1/2"
                    cs.append(c)
                o={"schema":"rivers.weightstatus.lesson.v1","title":"Invented","groups":[{"id":chr(97+i),"weight":w,"cards":[cs[i]]} for i,w in enumerate(weights)]}
                r=evaluate(json.dumps(o).encode())
                for v in r["conventions"]:
                    z=v["convention"]=="blank-as-zero"
                    incl=[s in ("filled","zero")or(z and s=="blank")for s in statuses]
                    active=sum(w for w,i in zip(weights,incl)if i);contrib=[]
                    for i,(s,w,use,row) in enumerate(zip(statuses,weights,incl,v["groups"])):
                        num=F(1,2) if s=="filled" else F(0);den=F(i+3,2) if use else F(0)
                        pct=num*100/den if den else None;effective=F(w*100,active) if active and den else F(0)
                        val=pct*effective/100 if pct is not None else F(0);contrib.append(val)
                        for k,x in (("points_earned",num),("points_possible",den),("group_percent",pct),("active_weight_percent",effective),("contribution_points",val)):
                            self.assertEqual(None if row[k] is None else F(row[k]["exact"]),x)
                    self.assertEqual(None if v["total_percent"] is None else F(v["total_percent"]),sum(contrib) if active else None);count+=1
        self.assertEqual(count,384)
    def test_example_plain(self):
        raw=Path("EXAMPLE.json").read_bytes();r=evaluate(raw)
        self.assertEqual([v["total_percent"] for v in r["conventions"]],["190/3","33"])
        self.assertEqual(bundle(raw),Path("EXAMPLE-PACKET.zip").read_bytes())
        with zipfile.ZipFile(io.BytesIO(bundle(raw))) as z:
            self.assertEqual(set(z.namelist()),{"manifest.json","worksheet.txt","answer-key.txt","lesson.json","report.json"})
            self.assertNotIn(b"190/3",z.read("worksheet.txt"));self.assertIn(b"190/3",z.read("answer-key.txt"))
    def test_invalid(self):
        x=json.loads(Path("EXAMPLE.json").read_bytes())
        for bad in (True,0,-1,51,"1/0",1.1):
            x["groups"][0]["cards"][0]["capacity"]=bad
            with self.assertRaises(ValueError):evaluate(json.dumps(x).encode())
        with self.assertRaises(ValueError):evaluate(b'{"schema":1,"schema":2}')
    def test_actual_replay_and_limit(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"out.zip";raw=Path("EXAMPLE.json").read_bytes()
            run=lambda *a:subprocess.run([sys.executable,"-OB","weightstatus.py",*a],capture_output=True)
            self.assertEqual(run("build","EXAMPLE.json",str(p)).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),sha(p.read_bytes())).returncode,0)
            self.assertEqual(run("verify","EXAMPLE.json",str(p),"0"*64).returncode,2)
            with mock.patch("weightstatus.MAX_PACKET",16):
                with self.assertRaises(ValueError):bundle(raw)
