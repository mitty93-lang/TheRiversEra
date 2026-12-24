import unittest,random,json,subprocess
from pathlib import Path
from switch_history import HistorySession
H=Path(__file__).resolve().parent
class Test(unittest.TestCase):
 def test_exact_embedded_script(self):
    ref=HistorySession();commands=[];expected=[]
    def step(c):
      nonlocal ref
      commands.append(c)
      if c=="restart":ref=HistorySession()
      elif c!="held-key":ref.event(c.startswith("advance"))
      end=ref.mode in ("approved","quit")
      selected=None if end else ref.items()[ref.index]
      expected.append({"draft":ref.expression.code(),"state":("Text approved" if ref.mode=="approved" else "Draft closed without approval") if end else ref.mode+": "+selected,"history":f"Undo: {len(ref.undo)} | Redo: {len(ref.redo)}","approved":ref.mode=="approved","result":ref.expression.code() if ref.mode=="approved" else "","selected":selected,"switches_disabled":end})
    def choose(s):
      while ref.items()[ref.index]!=s:step("advance")
      step("select")
    for s in ("left tens","9","left ones","8","operator","*","right ones","7","undo last edit","redo edit","review"):choose(s)
    step("advance");step("held-key");step("select");self.assertEqual(expected[-1]["result"],"98 * 7")
    step("restart");choose("quit");self.assertFalse(expected[-1]["approved"])
    step("restart");rng=random.Random(82);n=0
    for _ in range(5000):
      if ref.mode in ("approved","quit"):step("restart")
      step(("advance" if rng.random()<.65 else "select")+("-button" if n%7==0 else ""));n+=1
    r=subprocess.run(["node",str(H/"browser_fixture.cjs")],input=json.dumps(commands),capture_output=True,text=True,check=True,timeout=30)
    actual=json.loads(r.stdout);self.assertEqual(actual,expected)
    print("Synthetic DOM events compared with independent Python history:",len(commands))
    (H/"BROWSER-FIXTURE-RESULT.json").write_text(json.dumps({"events":len(commands),"randomized_events":5000,"approved_text":"98 * 7","all_states_match":True,"native_browser":"not executed: installed Chromium binary missing"},indent=2)+"\n")
if __name__=="__main__":unittest.main()
