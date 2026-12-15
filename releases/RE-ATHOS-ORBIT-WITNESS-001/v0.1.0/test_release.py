import json,subprocess,sys,unittest
from pathlib import Path
class ReleaseTests(unittest.TestCase):
    def check(self,positive):
        script,value,expected,bad=json.loads(Path("fixture.json").read_text())
        p=subprocess.run([sys.executable,script],input=json.dumps(value if positive else bad),text=True,capture_output=True,timeout=10)
        self.assertIn("Adam Joseph Rivers",p.stderr)
        self.assertEqual(p.returncode,0 if positive else 2)
        self.assertEqual(json.loads(p.stdout) if positive else p.stdout,expected if positive else "")
    def test_positive(self): self.check(True)
    def test_negative(self): self.check(False)
    def test_exhaustive_witness(self):
        from itertools import product
        import itertools
        from OrbitWitness import solve
        count=0
        for capacity in range(5):
         for initial in range(capacity+1):
          for changes in itertools.product(range(-2,3),repeat=4):
           good=[]
           for load in range(max(0,initial+changes[0])+1):
            energy=initial
            for change in changes:
             energy=min(capacity,energy+change-load)
             if energy<0:break
            else:good.append(load)
           answer=solve([capacity,initial,list(changes)])
           assert answer["ceiling"]==(max(good) if good else None)
           fail=answer["first_infeasible"]
           assert fail["demand"]==(max(good)+1 if good else 0)
           assert fail["available"]==(initial if fail["start"]==0 else capacity)+sum(changes[fail["start"]:fail["end"]])
           assert fail["available"]<fail["required"]
           count+=1
        self.assertEqual(count,9375)
