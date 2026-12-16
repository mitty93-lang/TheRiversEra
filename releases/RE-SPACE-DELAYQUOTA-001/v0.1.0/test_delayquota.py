import copy,itertools,json,subprocess,sys,unittest
from fractions import Fraction as F
from pathlib import Path
from delayquota import solve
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
    for p in profiles:cls.setdefault(case["observation_classes"][p],[]).append(p)
    out={}
    modes=(("never",[list(profiles)],0),("delayed",list(cls.values()),case["reveal_after_slots"]),
           ("early",list(cls.values()),0))
    for mode,groups,reveal in modes:
        for floor in sorted({r for r,_ in choices},reverse=True):
            labels=[tuple(o["id"] for o in row) for r,row in choices if r>=floor]
            admissible=[tuple(zip(groups,p)) for p in itertools.product(labels,repeat=len(groups))
                        if len({m[:reveal] for m in p})==1]
            viable=grid
            while True:
                after={e for e in viable if any(all(moves.get((e,p,label)) in viable
                           for group,label in policy for p in group) for policy in admissible)}
                if after==viable:break
                viable=after
            if cap in viable:
                out[mode]=floor;break
        else:
            out[mode]=None
    return out


def tiny():
    s=json.loads((ROOT/"EXAMPLE.json").read_text());s["slots"]=s["slots"][:2]
    s["slots"][1]["choices"].append({"id":"intensive","extra_w":2,"reward":9,"credits":{"survey":2}})
    return s


class DelayQuotaTests(unittest.TestCase):
    def test_exhaustive_independent_state_games(self):
        checked=0
        for k in itertools.product(range(3),repeat=7):
            *power,cap=k
            case=tiny();case["capacity_j"]=cap
            for p,i in zip(case["profiles"],range(0,6,2)):
                p["phases"]=[[power[i],1],[power[i+1],1]]
            out=solve(case)["modes"]; gold=histories(case,F(1))
            self.assertEqual({m:o["reward_lower"] for m,o in out.items()},gold)
            self.assertEqual({m:o["reward_upper"] for m,o in out.items()},gold)
            checked+=1
        self.assertEqual(checked,2187)
        print("Independent finite-state portfolio cases: 2187 (6561 mode comparisons)")

    def test_exact_strict_value_of_information(self):
        case=json.loads((ROOT/"EXAMPLE.json").read_text());y=solve(case)["modes"]
        self.assertEqual([y[m]["reward_lower"] for m in ("never","delayed","early")],[1,3,7])
        self.assertEqual([y[m]["reward_upper"] for m in ("never","delayed","early")],[1,3,7])
        for d in y["delayed"]["lower_policy"]["dispatch"].values():
            self.assertEqual(d["menu"]["choices"]["slot0"],"low")
        self.assertEqual(set(y["delayed"]["lower_policy"]["dispatch"]["partial_a"]["terminal_energy_j"]),{"early_a","early_b"})

    def test_boundary_clock_reductions(self):
        case=json.loads((ROOT/"EXAMPLE.json").read_text())
        for k,want in ((0,7),(1,3),(len(case["slots"]),1)):
            case["reveal_after_slots"]=k
            m=solve(case)["modes"]
            self.assertEqual(m["delayed"]["reward_lower"],want)
        bad=copy.deepcopy(case);bad["reveal_after_slots"]=len(case["slots"])+1
        with self.assertRaises(ValueError):solve(bad)

    def test_fractional_off_grid_bound(self):
        case=tiny();case["capacity_j"]=2
        for s in case["slots"]:s["duration_s"]="1/2"
        for p,power in zip(case["profiles"],((2,0),(1,2),(1,1))):
            p["phases"]=[[a,1] for a in power]
        out=solve(case)["modes"]; exact=histories(case,F(1,2))
        for m,b in out.items():
            gold=-1 if exact[m] is None else exact[m]
            lo=-1 if b["reward_lower"] is None else b["reward_lower"]
            hi=-1 if b["reward_upper"] is None else b["reward_upper"]
            self.assertLessEqual(lo,gold);self.assertLessEqual(gold,hi)

    def test_deadline_and_invalid_map(self):
        case=json.loads((ROOT/"EXAMPLE.json").read_text())
        case["deadline_quotas"]["slot0"]["survey"]=2
        y=solve(case)
        self.assertTrue(all(a["status"]=="quota_impossible" for a in y["modes"].values()))
        case["observation_classes"].pop("late")
        with self.assertRaises(ValueError):solve(case)

    def test_nasa_timing_control(self):
        case=json.loads((ROOT/"NASA-TIMING.json").read_text())
        self.assertEqual(sum(case["slots"][i]["duration_s"] for i in (0,1)),3300)
        self.assertEqual(sum(case["slots"][i]["duration_s"] for i in (2,3)),2100)
        result=solve(case)
        self.assertEqual(result,json.loads((ROOT/"NASA-RESULT.json").read_text()))
        self.assertEqual(len(result["modes"]["delayed"]["lower_policy"]["dispatch"]),2)

    def test_cli_and_missing_input(self):
        exe=[sys.executable,"-B","-I",str(ROOT/"delayquota.py")]
        good=subprocess.run(exe+[str(ROOT/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(good.stdout,(ROOT/"EXAMPLE-RESULT.json").read_bytes())
        bad=subprocess.run(exe+[str(ROOT/"missing.json")],capture_output=True)
        self.assertEqual(bad.returncode,2);self.assertFalse(bad.stdout)

if __name__=="__main__":unittest.main()
