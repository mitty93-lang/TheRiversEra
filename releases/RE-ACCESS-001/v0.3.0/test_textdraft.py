import unittest,tempfile,subprocess,json,random,hashlib,io
from pathlib import Path
from textdraft import Session,main,canonical,sha,MAX_TEXT
HERE=Path(__file__).resolve().parent
class TextStudioTests(unittest.TestCase):
    def choose(self,s,item,transcript=None):
        if transcript is None:transcript=[]
        opts=s.options();self.assertIn(item,opts)
        while opts[s.index]!=item:s.event(True);transcript.append("\n")
        transcript.append(" \n");return s.event(False)
    def run_actions(self,initial,items):
        s=Session(initial);ev=[]
        for item in items:self.choose(s,item,ev)
        return s,"".join(ev)
    def test_selection_multiline_and_unicode_preserved(self):
        s,_=self.run_actions("A😀\nBC",["move","document start","right","return","selection","set anchor","return","move","right","return","letters j-r","j"])
        self.assertEqual(s.text,"Aj\nBC");self.assertEqual(s.cursor,2);self.assertIsNone(s.anchor)
        self.choose(s,"undo");self.assertEqual(s.text,"A😀\nBC");self.assertEqual(s.span(),(1,2))
        self.choose(s,"redo");self.assertEqual(s.text,"Aj\nBC")
    def test_line_movement_and_selection_delete(self):
        s,_=self.run_actions("abcd\nx\npqr",["move","line start","right","right","line up","line up","return"])
        self.assertEqual(s.cursor,1)
        self.choose(s,"selection");self.choose(s,"select all");self.choose(s,"delete selected")
        self.assertEqual(s.text,"");self.choose(s,"return");self.choose(s,"undo");self.assertEqual(s.text,"abcd\nx\npqr")
    def test_lower_upper_punctuation_review_explicit(self):
        s,_=self.run_actions("",["uppercase next","letters a-i","h","letters a-i","i","punctuation","!","newline","digits","2","review"])
        self.assertEqual(s.text,"Hi!\n2");self.assertIsNone(s.result);self.assertEqual(s.options()[s.index],"return to editing")
        self.choose(s,"return to editing");self.choose(s,"review");self.assertIsNone(s.result);self.choose(s,"approve visible text");self.assertEqual(s.result,"Hi!\n2")
    def test_no_overwrite_and_exact_cli_export(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);source=d/"source.txt";source.write_bytes("A😀\nB".encode());output=d/"approved.txt"
            s,events=self.run_actions("A😀\nB",["move","line start","return","letters a-i","c","review","approve visible text"])
            out,err=io.StringIO(),io.StringIO();self.assertEqual(main(["--input",str(source),"--output",str(output)],io.StringIO(events),out,err),0)
            body="A😀\ncB".encode();self.assertEqual(output.read_bytes(),body);self.assertEqual(out.getvalue(),body.decode());self.assertEqual(main(["--verify",str(output),"--pin",sha(body)],io.StringIO(),io.StringIO(),io.StringIO()),0)
            self.assertEqual(main(["--input",str(source),"--output",str(output)],io.StringIO(events),io.StringIO(),io.StringIO()),2);self.assertEqual(output.read_bytes(),body)
    def test_checkpoint_recovery_history_requires_new_review(self):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);cp=d/"draft.json";outpath=d/"approved.txt";s,events=self.run_actions("",["letters a-i","a","letters j-r","j","save draft","quit"])
            self.assertEqual(main(["--checkpoint",str(cp),"--output",str(outpath)],io.StringIO(events),io.StringIO(),io.StringIO()),1);self.assertFalse(outpath.exists())
            raw=cp.read_bytes();pin=sha(raw);restored=Session.from_checkpoint(raw,pin);self.assertEqual(restored.text,"aj");self.assertEqual(len(restored.undo),2);self.assertIsNone(restored.result)
            ev=[];self.choose(restored,"undo",ev);self.choose(restored,"review",ev);self.choose(restored,"approve visible text",ev)
            self.assertEqual(main(["--resume",str(cp),"--pin",pin,"--output",str(outpath)],io.StringIO("".join(ev)),io.StringIO(),io.StringIO()),0);self.assertEqual(outpath.read_bytes(),b"a")
            with self.assertRaises(ValueError):Session.from_checkpoint(raw,"0"*64)
    def test_malformed_checkpoint_noncanonical_duplicate_and_bounds(self):
        raw=canonical(Session("a").checkpoint())
        for b in [raw.replace(b'"revision":0',b'"revision":0,"revision":1'),raw.replace(b'"revision":0',b'"revision":-1'),raw.replace(b'"draft":["a",1,null]',b'"draft":["a",99,null]'),raw.rstrip()+b"  \n"]:
            with self.assertRaises(ValueError):Session.from_checkpoint(b,sha(b))
        for t in ["\x1b","\u202e","x"*2049]:
            with self.assertRaises(ValueError):Session(t)
        s=Session("x"*MAX_TEXT);self.choose(s,"space");self.assertEqual(len(s.text),MAX_TEXT);self.assertEqual(s.notice,"Document limit reached")
    def test_no_export_on_cancel_eof_invalid_input(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/"out.txt"
            for events in ("","not an action\n",self.run_actions("",["review","cancel draft"])[1]):
                self.assertEqual(main(["--output",str(path)],io.StringIO(events),io.StringIO(),io.StringIO()),1);self.assertFalse(path.exists())
    def test_cross_runtime_state_oracle(self):
        rng=random.Random(20261224);cases=[]
        for initial in ("","A😀\nx\nBC","Résumé α","line one\nline two", "x"*20):
            for i in range(18):
                events=[bool(rng.randrange(2)) for _ in range(160)]
                cases.append({"text":initial,"events":events})
        result=subprocess.run(["node",str(HERE/"engine_fixture.cjs")],input=json.dumps(cases),text=True,capture_output=True,check=True)
        all_js=json.loads(result.stdout);self.assertEqual(len(all_js),len(cases))
        for case,js in zip(cases,all_js):
            py=Session(case["text"]);seq=[]
            for event in case["events"]:
                action=py.event(event);d=py.display();d.pop("review_sha256");seq.append([action,d,py.result])
            self.assertEqual(js["snap"],seq);self.assertEqual(js["checkpoint"].encode(),canonical(py.checkpoint()))
    def test_real_cli_process(self):
        s,events=self.run_actions("",["letters a-i","a","review","approve visible text"])
        r=subprocess.run(["python","-B",str(HERE/"textdraft.py")],input=events,text=True,capture_output=True)
        self.assertEqual(r.returncode,0);self.assertEqual(r.stdout,"a");self.assertIn("Adam Joseph Rivers",r.stderr)
if __name__=="__main__":unittest.main()
