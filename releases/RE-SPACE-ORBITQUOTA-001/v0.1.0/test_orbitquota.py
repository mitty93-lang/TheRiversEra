import copy
import itertools
import json
from pathlib import Path
import subprocess
import sys
import unittest
from orbitquota import solve

ROOT=Path(__file__).resolve().parent
def brute(spec):
    # Independent physical state evolution; finite integer energy only for these test inputs.
    caps=spec["capacity_j"]-spec["reserve_j"]
    seq=spec["segments"]
    def alive(diffs,c):
        state=c; seen=set()
        while state not in seen:
            seen.add(state)
            for d in diffs:
                if d<-spec["discharge_w"]:return False
                state=min(c,state+min(d,spec["charge_w"]))
                if state<0:return False
        return True
    best=None
    feasible=0
    for choices in itertools.product(*(s["choices"] for s in seq)):
        if any(sum(k["credits"].get(task,0) for k in choices)<lower for task,lower in spec["quotas"].items()):
            continue
        diffs=[r["generation_w"]-r["mandatory_w"]-c["extra_w"] for r,c in zip(seq,choices)]
        ok=[j for j in range(caps+1) if alive(diffs,j)]
        if not ok:continue
        feasible+=1
        k=(-sum(c["reward"] for c in choices),min(ok),tuple(c["id"] for c in choices))
        if best is None or k<best:best=k
    return best,feasible

class OrbitQuota(unittest.TestCase):
    def test_independent_exhaustive_state_oracle(self):
        n=0
        template=json.loads((ROOT/"EXAMPLE.json").read_text())
        for gains in itertools.product((1,3,5),repeat=3):
         for cap,rate,quota in itertools.product((2,4,7),(2,4),(0,1)):
          s=copy.deepcopy(template)
          s.update(capacity_j=cap,reserve_j=0,charge_w=4,discharge_w=rate,quotas={"survey":quota,"calibration":quota})
          s["segments"].append(copy.deepcopy(s["segments"][0]))
          s["segments"][-1]["id"]="extra"
          for seg,g in zip(s["segments"],gains):seg.update(generation_w=g,duration_s=1,mandatory_w=0)
          candidate=solve(s); ref,count=brute(s)
          self.assertEqual(candidate["counts"]["feasible"],count)
          if ref is None:
            self.assertEqual(candidate["status"],"no_quota_feasible_menu_schedule")
          else:
            w=candidate["winner"]
            self.assertEqual((-w["reward"],int(w["cycle"]["required_usable_j"]),tuple(w["schedule"].values())),ref)
          n+=1
        self.assertEqual(n,324)
    def test_hard_quota_and_priority_change(self):
        s=json.loads((ROOT/"EXAMPLE.json").read_text())
        s["segments"][1]["choices"][1]["reward"]=19
        result=solve(s)
        self.assertEqual(result["winner"]["schedule"],{"sun":"calibrate","shade":"survey"})
        s["quotas"]["calibration"]=2
        self.assertEqual(solve(s)["status"],"no_quota_feasible_menu_schedule")
    def test_mandatory_overload_is_distinct(self):
        s=json.loads((ROOT/"EXAMPLE.json").read_text());s["discharge_w"]=0
        self.assertEqual(solve(s)["status"],"mandatory_load_infeasible")
    def test_exact_nasa_archived_result(self):
        s=json.loads((ROOT/"NASA-TIMING.json").read_text())
        r=solve(s)
        self.assertEqual(r,json.loads((ROOT/"NASA-RESULT.json").read_text()))
        self.assertEqual((r["menu_count"],r["counts"]["feasible"],r["winner"]["reward"]),(81,34,22))
    def test_forces_zero_work_mandatory_choice_and_explicit_quota(self):
        s=json.loads((ROOT/"EXAMPLE.json").read_text())
        s["segments"][0]["choices"].pop(0)
        with self.assertRaisesRegex(ValueError,"mandatory-only"):solve(s)
        s=json.loads((ROOT/"EXAMPLE.json").read_text())
        s["segments"][0]["choices"][1]["credits"]["arbitrary"]=1
        with self.assertRaisesRegex(ValueError,"undocumented"):solve(s)
    def test_cli_acceptance(self):
        p=subprocess.run([sys.executable,"-I","orbitquota.py","EXAMPLE.json"],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(json.loads(p.stdout),json.loads((ROOT/"EXAMPLE-RESULT.json").read_text()))
    def test_malformed_cli_holds(self):
        p=subprocess.run([sys.executable,"-I","orbitquota.py","does-not-exist.json"],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(p.returncode,2)
        self.assertFalse(p.stdout)
if __name__=="__main__":unittest.main()
