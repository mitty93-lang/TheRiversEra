import unittest,tempfile,subprocess,sys
from pathlib import Path
from hashlib import sha256
from switch_resume import ResumeSession,restore
import test_switch_history
H=Path(__file__).resolve().parent
class ResumeTest(unittest.TestCase):
 def test_native_save_resume(self):
    with tempfile.TemporaryDirectory() as td:
      path=Path(td)/"draft.json";s=ResumeSession(path);choose,events=test_switch_history.HistoryTest().driver(s)
      choose("left tens");choose("9");choose("left ones");choose("8");choose("undo last edit");choose("save draft")
      # Driver wrote the expected fixture; remove it before exercising the native save.
      expected=path.read_bytes();path.unlink()
      p=subprocess.run([sys.executable,"-B",str(H/"switch_resume.py"),"--save",str(path)],input="".join(events),text=True,capture_output=True,timeout=10)
      self.assertEqual(p.returncode,1);self.assertEqual(p.stdout,"");self.assertEqual(path.read_bytes(),expected);pin=sha256(expected).hexdigest()
      self.assertIn(pin,p.stderr)
      r=ResumeSession(source=path,pin=pin);choose,events=test_switch_history.HistoryTest().driver(r)
      self.assertEqual(r.expression.code(),"90 + 0");choose("redo edit");self.assertEqual(r.expression.code(),"98 + 0")
      choose("review");choose("approve visible text")
      cli=[sys.executable,"-B",str(H/"switch_resume.py"),"--resume",str(path),"--pin",pin]
      o=subprocess.run(cli,input="".join(events),text=True,capture_output=True,timeout=10);self.assertEqual((o.returncode,o.stdout),(0,"98 + 0\n"))
      self.assertEqual(subprocess.run(cli,input="",text=True,capture_output=True).stdout,"")
      path.write_bytes(expected+b" ");o=subprocess.run(cli,input="".join(events),text=True,capture_output=True);self.assertEqual(o.returncode,2);self.assertEqual(o.stdout,"")
 def test_no_overwrite(self):
    with tempfile.TemporaryDirectory() as td:
      p=Path(td)/"existing.json";p.write_bytes(b"old");s=ResumeSession(p);choose,_=test_switch_history.HistoryTest().driver(s);choose("save draft")
      self.assertEqual(p.read_bytes(),b"old");self.assertIn("not saved",s.notice)
