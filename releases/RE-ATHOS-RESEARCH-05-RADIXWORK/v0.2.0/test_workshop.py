import json,subprocess,sys,tempfile,unittest
from pathlib import Path
from fractions import Fraction as F
from workshop import load_cases,evaluate,text_value
class Workshop(unittest.TestCase):
 def test_full_journey(self):
    root=Path(__file__).parent
    with tempfile.TemporaryDirectory() as d:
      p=Path(d);out=p/"result";hand=p/"handout.html"
      def run(*args):return subprocess.run([sys.executable,str(root/"workshop.py"),*map(str,args)],capture_output=True)
      self.assertEqual(run("handout",root/"lesson.json",hand).returncode,0)
      self.assertNotIn("571428",hand.read_text())
      a=run("check",root/"lesson.json",root/"answers.json",out)
      self.assertEqual(a.returncode,0)
      self.assertEqual(json.loads(a.stdout)["counts"],{"exact":3,"different":1,"correct_display_with_unshown_tail":1})
      r=json.loads((out/"result.json").read_text())
      self.assertEqual(r["cases"][0]["reference"]["reconstructed"],"1/28")
      self.assertEqual(r["cases"][3]["reference"]["unshown_tail"],"-1/700")
      self.assertEqual(run("verify",root/"lesson.json",root/"answers.json",out).returncode,0)
      self.assertEqual(run("check",root/"lesson.json",root/"answers.json",out).returncode,2)
      (out/"feedback.html").write_text("changed")
      self.assertEqual(run("verify",root/"lesson.json",root/"answers.json",out).returncode,2)
 def test_equivalent(self):
    for b in range(2,17):
      self.assertEqual(text_value("0.(1)",b),F(1,b-1))
      self.assertEqual(text_value("-10.0",b),-b)
    self.assertEqual(text_value("0.(9)",10),1)
 def test_reference(self):
    for b in (2,3,5,10,16):
      for d in range(1,20):
        for num in (-5,0,4):
          c=load_cases({"cases":[{"id":"a","fraction":f"{num}/{d}","base":b,"max_digits":3}]})[0]
          self.assertEqual(F(c["reference"]["reconstructed"]),F(num,d))
 def test_invalid(self):
    for s,b in (("0.2",2),("0.1(foo)",10),("0. 1",10),("0.1\n2",10)):
      with self.assertRaises(ValueError):text_value(s,b)
    c=load_cases({"cases":[{"id":"a","fraction":"1/3","base":10,"max_digits":3}]})
    with self.assertRaises(ValueError):evaluate(c,{"a":"0.(3)","b":"0"})
