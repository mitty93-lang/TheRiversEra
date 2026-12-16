import copy,itertools,json,subprocess,sys,unittest
from pathlib import Path
from commonquota import solve
ROOT=Path(__file__).resolve().parent

def exact_integer(s):
    """Exhaust reachable phase states from full under every possible next profile."""
    capacity=s["capacity_j"]-s["reserve_j"];spec=s["slots"];win=None
    for choices in itertools.product(*(x["choices"] for x in spec)):
        if any(sum(c["credits"].get(k,0) for c in choices)<v for k,v in s["quotas"].items()):continue
        frontier=[capacity];seen=set();fail=False
        while frontier and not fail:
            st=frontier.pop()
            if st in seen:continue
            seen.add(st)
            for p in s["profiles"]:
                v=st
                for slot,c,phase in zip(spec,choices,p["phases"]):
                    g,r=phase; assert r==1
                    power=g-slot["mandatory_w"]-c["extra_w"]
                    if power<-s["discharge_w"]:
                        fail=True;break
                    v=min(capacity,v+min(s["charge_w"],power)*slot["duration_s"])
                    if v<0:
                        fail=True;break
                if fail:break
                frontier.append(v)
        if not fail:
            score=sum(c["reward"] for c in choices);win=score if win is None else max(win,score)
    return win

def switching():
    idle={"id":"idle","extra_w":0,"credits":{},"reward":0}
    return {"capacity_j":3,"reserve_j":0,"charge_w":10,"discharge_w":10,"eta_charge":1,"eta_discharge":1,"energy_step_j":1,
      "quotas":{"work":1},"slots":[{"id":"first","duration_s":1,"mandatory_w":3,"choices":[idle,{"id":"work","extra_w":1,"credits":{"work":1},"reward":1}]},
      {"id":"second","duration_s":1,"mandatory_w":2,"choices":[idle]}],
      "profiles":[{"id":"first_low","phases":[[2,1],[4,1]]},{"id":"second_low","phases":[[6,1],[0,1]]}]}

class CommonQuota(unittest.TestCase):
    def test_profiles_separately_pass_switching_fails(self):
        s=json.loads((ROOT/"SWITCH-EXAMPLE.json").read_text())
        self.assertEqual(s,switching())
        for p in s["profiles"]:
            x=copy.deepcopy(s);x["profiles"]=[p]
            self.assertEqual(solve(x)["reward_lower"],1)
        j=solve(s);self.assertIsNone(exact_integer(s))
        self.assertEqual(j["status"],"quota_impossible")
    def test_independent_direct_state_oracle(self):
        n=0
        for g1,g2,cap,quota in itertools.product((2,3,4),(3,4,6),(2,3,4,5),(0,1)):
            x=switching();x["capacity_j"]=cap;x["quotas"]["work"]=quota
            x["profiles"][0]["phases"][0][0]=g1
            x["profiles"][1]["phases"][0][0]=g2
            ref=exact_integer(x);y=solve(x)
            if y["status"]=="mandatory_baseline_infeasible":
                self.assertIsNone(ref)
            else:
                self.assertEqual(y["reward_lower"],ref)
                self.assertEqual(y["reward_upper"],ref)
            n+=1
        self.assertEqual(n,72)
    def test_coarse_grid_reports_unknown_not_failure(self):
        s=switching();s["energy_step_j"]=3;s["quotas"]["work"]=0
        j=solve(s)
        self.assertEqual(j["status"],"mandatory_baseline_grid_inconclusive")
    def test_rate_failure_separate_from_quota(self):
        x=switching();x["profiles"]=[x["profiles"][0]];x["discharge_w"]=1
        j=solve(x)
        self.assertEqual(j["status"],"quota_impossible")
        self.assertEqual(j["counts"]["rate_rejected"],1)
    def test_existing_labeled_fixtures(self):
        for a,b in (("EXAMPLE.json","EXAMPLE-RESULT.json"),("NASA-TIMING.json","NASA-RESULT.json")):
            self.assertEqual(solve(json.loads((ROOT/a).read_text())),json.loads((ROOT/b).read_text()))
    def test_cli(self):
        x=subprocess.run([sys.executable,"-I","commonquota.py","EXAMPLE.json"],cwd=ROOT,text=True,capture_output=True)
        self.assertEqual(x.returncode,0,x.stderr)
        bogus=subprocess.run([sys.executable,"-I","commonquota.py","missing.json"],cwd=ROOT,text=True,capture_output=True)
        self.assertEqual(bogus.returncode,2)
        self.assertFalse(bogus.stdout)
if __name__=="__main__":unittest.main()
