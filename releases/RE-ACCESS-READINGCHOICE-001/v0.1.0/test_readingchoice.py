import unittest,subprocess,sys,tempfile,itertools
from pathlib import Path
from collections import deque
from readingchoice import *
from reference import step
RAW=Path("EXAMPLE.json").read_bytes()
def snap(s):return s.mode,s.section,s.index,tuple(s.answers)
class Test(unittest.TestCase):
    def test_exhaustive_reachable(self):
        s=Session(RAW);initial=snap(s);seen={initial};todo=deque([(initial,[])])
        calls=0
        while todo:
            state,history=todo.popleft()
            if state[0] in ("approved","closed"):continue
            for key in ("advance","select"):
                check=Session(RAW)
                for k in history:check.event(k)
                check.event(key);expected=step(state,key,2,[3,3]);self.assertEqual(snap(check),expected);calls+=1
                if expected not in seen:
                    seen.add(expected);todo.append((expected,history+[key]))
        self.assertEqual(len(seen),512);self.assertEqual(calls,896)
    def test_review_and_resume(self):
        s=Session(RAW);s.event("select");s.event("select")
        for _ in range(4):s.event("advance")
        s.event("select");self.assertEqual(s.mode,"review")
        s.event("advance");r=s.checkpoint()
        t=Session.restore(r,sha(r));self.assertEqual(t.mode,"section");self.assertIsNone(t.result);self.assertEqual(t.answers,[0,None])
        newer=t.checkpoint();self.assertEqual(Session.restore(newer,sha(newer)).checkpoint(),newer)
        with self.assertRaises(ValueError):Session.restore(r,"0"*64)
        for _ in range(4):t.event("advance")
        t.event("select");t.event("advance");self.assertEqual(t.event("select"),"approved")
        self.assertEqual(exact_json(t.result)["responses"][0]["response"],"A leaf")
        self.assertIsNone(exact_json(t.result)["responses"][1]["response"])
    def test_native_cli(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);out=p/"approved.json";ck=p/"draft.json"
            def cmd(args,keys):return subprocess.run([sys.executable,"-B","readingchoice.py",*map(str,args)],input=keys,capture_output=True)
            a=["--lesson","EXAMPLE.json","--output",out]
            # section 1 choose first; next section choose second; review and approve.
            keys=b" \n \n\n \n \n\n \n"+b"\n"*4+b" \n\n \n"
            r=cmd(a,keys);self.assertEqual(r.returncode,0,r.stderr);self.assertTrue(out.is_file())
            self.assertEqual([x["choice_index"] for x in exact_json(out.read_bytes())["responses"]],[0,1])
            self.assertEqual(cmd(a,keys).returncode,2)
            out.unlink()
            self.assertEqual(cmd(a,b"").returncode,0);self.assertFalse(out.exists())
            self.assertEqual(cmd(a,b"x\n").returncode,2)
            r=cmd(a+["--checkpoint",ck],b" \n \n"+b"\n"*5+b" \n");self.assertEqual(r.returncode,0,r.stderr)
            self.assertFalse(out.exists())
            r=cmd(["--resume",ck,"--pin",sha(ck.read_bytes()),"--output",out],b"\n"*6+b" \n")
            self.assertEqual(r.returncode,0,r.stderr)
    def test_invalid(self):
        for raw in (b'{"schema":1,"schema":2}',b'\xff',b'{}',b' ' * 65537):
            with self.assertRaises(ValueError):Session(raw)
        for key,val in (("passage","\u001b[2J"),("choices",["x","x"]),("id","bad"),("choices",["x"])):
            obj=exact_json(RAW);obj["sections"][0][key]=val
            with self.assertRaises(ValueError):Session(canonical(obj))
if __name__=="__main__":unittest.main()
