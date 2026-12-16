import copy,itertools,json,subprocess,sys,unittest
from itertools import product
from fractions import Fraction as F
from pathlib import Path
from signalbudget import solve
ROOT=Path(__file__).resolve().parent


def histories(case,step):
    slots=case["slots"]; cap=F(case["capacity_j"])-F(case["reserve_j"])
    choices=[]
    for row in itertools.product(*(s["choices"] for s in slots)):
        credit={k:0 for k in case["quotas"]}
        for s,o in zip(slots,row):
            for k,v in o["credits"].items():credit[k]+=v
            if any(credit[k]<v for k,v in case["deadline_quotas"].get(s["id"],{}).items()):
                break
        else:
            if all(credit[k]>=v for k,v in case["quotas"].items()):
                choices.append((sum(o["reward"] for o in row),row))
    profiles={p["id"]:p["phases"] for p in case["profiles"]}
    grid={step*j for j in range(int(cap/step)+1)}
    moves={}
    for reward,row in choices:
        signature=tuple(o["id"] for o in row)
        for start in grid:
            for p,phases in profiles.items():
                e=start
                for s,(g,r),o in zip(slots,phases,row):
                    net=F(g)-F(s["mandatory_w"])-F(o["extra_w"])
                    if net<-F(case["discharge_w"]):break
                    y=min(net,F(case["charge_w"]))*F(case["eta_charge"]) if net>=0 else net/F(case["eta_discharge"])
                    e=min(cap,F(r)*e+F(s["duration_s"])*y)
                    if e<0:break
                else:
                    assert e in grid
                    moves[start,p,signature]=e
    cls={}
    for p in profiles:
        for label in case["signal_support"][p]:cls.setdefault(label,[]).append(p)
    out={}
    for mode,groups in (("none",[list(profiles)]),("ambiguous",list(cls.values())),("full",[[p] for p in profiles])):
        for floor in sorted({r for r,_ in choices},reverse=True):
            labels=[tuple(o["id"] for o in row) for r,row in choices if r>=floor]
            viable=grid
            while True:
                after={e for e in viable if all(any(all(moves.get((e,p,label)) in viable for p in group)
                               for label in labels) for group in groups)}
                if after==viable:break
                viable=after
            if cap in viable:
                out[mode]=floor;break
        else:
            out[mode]=None
    return out


def reference_portfolios(case):
    revised={}
    for enabled in product((False,True),repeat=len(case["clarifications"])):
        chosen=[x for x,t in zip(case["clarifications"],enabled) if t]
        if sum(x["cost"] for x in chosen)>case["budget"]:continue
        changed=copy.deepcopy(case)
        for x in chosen:changed["signal_support"][x["profile"]].remove(x["label"])
        if not all(changed["signal_support"].values()):continue
        refined=histories(changed,F(1))["ambiguous"]
        revised[tuple(sorted(x["id"] for x in chosen))]=refined
    return revised


class SignalBudgetTests(unittest.TestCase):
    def test_direct_exhaustive_portfolio_games(self):
        x=json.loads((ROOT/"EXAMPLE.json").read_text())
        x["slots"]=x["slots"][:2]
        x["clarifications"][1]["cost"]=2
        n=total=0
        for a,b,c,d,cap,budget in product(range(3),range(3),range(3),range(3),range(3),range(4)):
            instance=copy.deepcopy(x);instance["capacity_j"]=cap;instance["budget"]=budget
            for i,seq in enumerate(((a,b),(c,d),(d,a))):
                instance["profiles"][i]["phases"]=[[g,1] for g in seq]
            y=solve(instance); z=reference_portfolios(instance)
            for field in ["reward_lower","reward_upper"]:
                observed={tuple(a["id"] for a in p["selected"]):p[field] for p in y["portfolios"]}
                self.assertEqual(observed,z)
                self.assertEqual(y[field],max((v for v in z.values() if v is not None),default=None))
            n+=1;total+=len(z)
        self.assertEqual((n,total),(972,2430))
        print(f"Independent exact state games: {n}; directly enumerated portfolio cases: {total}")

    def test_strict_joint_gain_and_budget_cutoff(self):
        x=json.loads((ROOT/"EXAMPLE.json").read_text())
        r=solve(x)
        self.assertEqual([p["reward_lower"] for p in r["portfolios"]],[6,6,6,10])
        self.assertEqual(r["winning_portfolio"]["cost"],2)
        self.assertEqual([a["id"] for a in r["winning_portfolio"]["selected"]],["alpha","beta"])
        x["budget"]=1
        r=solve(x)
        self.assertEqual(r["reward_lower"],6)
        self.assertEqual(r["winning_portfolio"]["cost"],0)

    def test_joint_removal_may_not_eliminate_profile(self):
        x=json.loads((ROOT/"EXAMPLE.json").read_text())
        x["signal_support"]["early_a"]=["view_a","view_extra"]
        y=solve(x)
        self.assertEqual(len(y["portfolios"]),3)
        self.assertFalse(any(len(r["selected"])==2 for r in y["portfolios"]))

    def test_preserve_early_deadline_even_with_best_information(self):
        x=json.loads((ROOT/"EXAMPLE.json").read_text())
        x["deadline_quotas"]["slot0"]["survey"]=2
        self.assertEqual(solve(x)["status"],"quota_impossible")

    def test_reject_unjustified_or_duplicate_input_shape(self):
        x=json.loads((ROOT/"EXAMPLE.json").read_text())
        del x["clarifications"][0]["evidence"]
        with self.assertRaises(ValueError):solve(x)
        x=json.loads((ROOT/"EXAMPLE.json").read_text())
        x["clarifications"].append(x["clarifications"][0])
        with self.assertRaises(ValueError):solve(x)

    def test_nasa_timing_only_no_gain(self):
        x=json.loads((ROOT/"NASA-TIMING.json").read_text())
        self.assertEqual(sum(s["duration_s"] for s in x["slots"][:2]),3300)
        self.assertEqual(sum(s["duration_s"] for s in x["slots"][2:]),2100)
        ans=solve(x)
        self.assertEqual(ans,json.loads((ROOT/"NASA-RESULT.json").read_text()))
        self.assertEqual([p["reward_upper"] for p in ans["portfolios"]],[18]*4)
        self.assertEqual(ans["winning_portfolio"]["cost"],0)

    def test_exact_extracted_cli(self):
        exe=[sys.executable,"-B","-I",str(ROOT/"signalbudget.py")]
        a=subprocess.run(exe+[str(ROOT/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(a.stdout,(ROOT/"EXAMPLE-RESULT.json").read_bytes())
        b=subprocess.run(exe+[str(ROOT/"missing.json")],capture_output=True)
        self.assertEqual(b.returncode,2);self.assertFalse(b.stdout)

if __name__=="__main__":unittest.main()
