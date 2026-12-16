import itertools,json,copy,subprocess,sys,unittest
from pathlib import Path
from adaptquota import solve
from commonquota import solve as fixed
ROOT=Path(__file__).resolve().parent

def ref(spec):
    slots=spec["slots"];cap=spec["capacity_j"]-spec["reserve_j"]
    choices=list(itertools.product(*(s["choices"] for s in slots)))
    for threshold in sorted({sum(x["reward"] for x in row) for row in choices},reverse=True):
        admitted=[row for row in choices if sum(x["reward"] for x in row)>=threshold and all(
            sum(x["credits"].get(k,0) for x in row)>=need for k,need in spec["quotas"].items())]
        def move(start,p,row):
            e=start
            for s,(g,r),o in zip(slots,p["phases"],row):
                assert r==1
                net=g-s["mandatory_w"]-o["extra_w"]
                if net<-spec["discharge_w"]:return None
                e=min(cap,e+min(net,spec["charge_w"])*s["duration_s"])
                if e<0:return None
            return e
        states=set(range(cap+1))
        while True:
            old=states
            states={x for x in old if all(any(move(x,p,row) in old for row in admitted) for p in spec["profiles"])}
            if states==old:break
        if cap in states:return threshold
    return None

class AdaptQuota(unittest.TestCase):
    def test_independent_full_state_game(self):
        base=json.loads((ROOT/"EXAMPLE.json").read_text())
        n=0
        for a,b,c,d,cap in itertools.product(range(3),range(3),range(3),range(3),range(3)):
            x=copy.deepcopy(base);x["capacity_j"]=cap
            x["profiles"][0]["phases"]=[[a,1],[b,1]]
            x["profiles"][1]["phases"]=[[c,1],[d,1]]
            result=solve(x);wanted=ref(x)
            self.assertEqual(result["reward_lower"],wanted)
            self.assertEqual(result["reward_upper"],wanted)
            n+=1
        self.assertEqual(n,243)
    def test_profile_observation_changes_feasibility(self):
        base=json.loads((ROOT/"EXAMPLE.json").read_text())
        self.assertEqual(fixed(base)["status"],"quota_impossible")
        x=solve(base)
        self.assertEqual((x["reward_lower"],x["reward_upper"]),(5,5))
        self.assertEqual(x["lower_policy"]["dispatch"]["early_sun"]["menu"]["choices"][0]["menu"],"survey")
        self.assertEqual(x["lower_policy"]["dispatch"]["late_sun"]["menu"]["choices"][1]["menu"],"survey")
    def test_illustrative_case_bound_no_artificial_gain(self):
        base=json.loads((ROOT/"NASA-TIMING.json").read_text())
        self.assertEqual(fixed(base)["reward_lower"],19)
        x=solve(base)
        self.assertEqual((x["reward_lower"],x["reward_upper"]),(19,19))
    def test_policy_picks_same_or_more_reserve_for_each_edge(self):
        for f in ("EXAMPLE","NASA-TIMING"):
            x=solve(json.loads((ROOT/(f+".json")).read_text()))
            p=x["lower_policy"]
            for disp in p["dispatch"].values():
                from fractions import Fraction as F
                self.assertGreaterEqual(F(disp["model_end_j"]),F(p["common_start_j"]))
                self.assertGreaterEqual(disp["menu"]["reward"],x["reward_lower"])
    def test_awaits_mandatory_base_distinct(self):
        base=json.loads((ROOT/"EXAMPLE.json").read_text())
        base["slots"][0]["mandatory_w"]=4
        self.assertEqual(solve(base)["status"],"mandatory_baseline_infeasible")
    def test_cli(self):
        p=subprocess.run([sys.executable,"-I","adaptquota.py","EXAMPLE.json"],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(p.returncode,0,p.stderr)
        self.assertEqual(json.loads(p.stdout),json.loads((ROOT/"EXAMPLE-RESULT.json").read_text()))
        b=subprocess.run([sys.executable,"-I","adaptquota.py","missing.json"],cwd=ROOT,capture_output=True,text=True)
        self.assertEqual(b.returncode,2);self.assertFalse(b.stdout)

if __name__=="__main__":unittest.main()
