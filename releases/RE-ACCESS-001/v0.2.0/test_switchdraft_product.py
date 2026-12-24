import subprocess,tempfile,sys,unittest,json
from pathlib import Path
from hashlib import sha256
from switch_resume import ResumeSession
from test_switch_history import HistoryTest
H=Path(__file__).resolve().parent
class Product(unittest.TestCase):
 def test_export_full_flow(self):
    with tempfile.TemporaryDirectory() as td:
        p=Path(td);draft=p/"draft.json";final=p/"approved.txt"
        s=ResumeSession(draft);choose,events=HistoryTest().driver(s)
        for item in ("left tens","9","left ones","8","undo last edit","save draft"):choose(item)
        expected=draft.read_bytes();draft.unlink()
        base=[sys.executable,"-B",str(H/"switchdraft.py")]
        r=subprocess.run(base+["--save",str(draft),"--output",str(final)],input="".join(events),text=True,capture_output=True);self.assertEqual((r.returncode,r.stdout),(1,""));self.assertFalse(final.exists());self.assertEqual(draft.read_bytes(),expected)
        s=ResumeSession(source=draft,pin=sha256(expected).hexdigest());choose,events=HistoryTest().driver(s)
        for item in ("redo edit","review","approve visible text"):choose(item)
        cmd=base+["--resume",str(draft),"--pin",sha256(expected).hexdigest(),"--output",str(final)]
        r=subprocess.run(cmd,input="".join(events),text=True,capture_output=True);self.assertEqual((r.returncode,r.stdout),(0,"98 + 0\n"));self.assertEqual(final.read_bytes(),b"98 + 0\n")
        pin=sha256(final.read_bytes()).hexdigest()
        v=subprocess.run(base+["--verify",str(final),"--pin",pin],capture_output=True);self.assertEqual(v.returncode,0,v.stderr);self.assertEqual(json.loads(v.stdout)["expression"],"98 + 0")
        self.assertEqual(subprocess.run(cmd,input="".join(events),text=True,capture_output=True).returncode,2)
        final.write_bytes(b"99 + 0\n");self.assertEqual(subprocess.run(base+["--verify",str(final),"--pin",pin],capture_output=True).returncode,2)
 def test_invalid_no_output(self):
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/"output.txt"
        r=subprocess.run([sys.executable,"-B",str(H/"switchdraft.py"),"--output",str(p)],input="bad\n",capture_output=True,text=True);self.assertEqual((r.returncode,r.stdout),(2,""));self.assertFalse(p.exists())
