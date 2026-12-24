import unittest,io,sys,subprocess
from switch_digits import Session,run
from switchcode import OPS
from pathlib import Path
class DigitTest(unittest.TestCase):
 def plan(self,left,right,op):
    s=Session();events=[]
    def choose(item):
        while s.items()[s.index]!=item:
            s.event(True);events.append("\n")
        s.event(False);events.append(" \n")
    for field,v in [("left tens",left//10),("left ones",left%10),("operator",op),("right tens",right//10),("right ones",right%10)]:
        choose(field);choose(str(v))
    choose("review")
    self.assertEqual(s.mode,"review");self.assertEqual(s.items()[s.index],"return to editing")
    choose("approve visible text")
    self.assertEqual(s.mode,"approved");self.assertEqual(s.expression.code(),f"{left} {op} {right}")
    return "".join(events),len(events)
 def test_exhaustive_targets(self):
    mx=0;n=0
    for a in range(100):
      for b in range(100):
       for op in OPS:
        _,count=self.plan(a,b,op);mx=max(mx,count);n+=1
    print("Exhaustive switch-only target expressions:",n,"maximum events:",mx)
    self.assertLessEqual(mx,60)
 def test_native_99_times_99(self):
    script,n=self.plan(99,99,"*")
    p=subprocess.run([sys.executable,"-B",str(Path(__file__).with_name("switch_digits.py"))],input=script,text=True,capture_output=True,timeout=10)
    self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(p.stdout,"99 * 99\n");self.assertLess(n,198)
 def test_review_cancel_and_eof(self):
    for script in ["\n"*5+" \n","\n"*5+" \n \n"," "]:
      o=io.StringIO();e=io.StringIO();self.assertNotEqual(run(io.StringIO(script),o,e),0);self.assertEqual(o.getvalue(),"")
 def test_digit_cancel(self):
    s=Session();s.event(False)
    while s.items()[s.index]!="cancel":s.event(True)
    s.event(False);self.assertEqual(s.expression.code(),"0 + 0")
