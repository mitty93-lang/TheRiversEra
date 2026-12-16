import copy,itertools,json,subprocess,sys,unittest
from fractions import Fraction as F
from pathlib import Path
from ambiguquota import solve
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


def tiny():
    s=json.loads((ROOT/"EXAMPLE.json").read_text());s["slots"]=s["slots"][:2]
    s["slots"][1]["choices"].append({"id":"intensive","extra_w":2,"reward":9,"credits":{"survey":2}})
    return s


class AmbiguQuotaTests(unittest.TestCase):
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
        self.assertEqual([y[m]["reward_lower"] for m in ("none","ambiguous","full")],[2,6,14])
        self.assertEqual([y[m]["reward_upper"] for m in ("none","ambiguous","full")],[2,6,14])
        for d in y["ambiguous"]["lower_policy"]["dispatch"].values():
            self.assertEqual(d["menu"]["choices"]["slot0"],"survey")
        self.assertEqual(set(y["ambiguous"]["lower_policy"]["dispatch"]["view_a"]["terminal_energy_j"]),{"early_a","early_b"})

    def test_single_incidence_refinement_exhaustive(self):
        for a,b,c in itertools.product(range(3),repeat=3):
            case=tiny();case["capacity_j"]=1
            seqs=((a,b),(b,c),(c,a))
            for p,seq in zip(case["profiles"],seqs):
                p["phases"]=[[g,1] for g in seq]
            out=solve(case)
            self.assertEqual(len(out["single_incidence_refinements"]),6)
            for row in out["single_incidence_refinements"]:
                changed=copy.deepcopy(case)
                changed["signal_support"][row["exclude_profile"]].remove(row["exclude_label"])
                gold=histories(changed,F(1))["ambiguous"]
                self.assertEqual(row["reward_lower"],gold)
                self.assertEqual(row["reward_upper"],gold)
        x=json.loads((ROOT/"EXAMPLE.json").read_text())
        gained=[(r["exclude_profile"],r["exclude_label"]) for r in solve(x)["single_incidence_refinements"]
                if r["gain_certified_at_least"]==4]
        self.assertEqual(gained,[("early_a","view_a"),("early_b","view_a")])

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
        case["signal_support"].pop("late")
        with self.assertRaises(ValueError):solve(case)

    def test_nasa_timing_control(self):
        case=json.loads((ROOT/"NASA-TIMING.json").read_text())
        self.assertEqual(sum(case["slots"][i]["duration_s"] for i in (0,1)),3300)
        self.assertEqual(sum(case["slots"][i]["duration_s"] for i in (2,3)),2100)
        result=solve(case)
        self.assertEqual(result,json.loads((ROOT/"NASA-RESULT.json").read_text()))
        self.assertEqual(len(result["modes"]["ambiguous"]["lower_policy"]["dispatch"]),3)

    def test_cli_and_missing_input(self):
        exe=[sys.executable,"-B","-I",str(ROOT/"ambiguquota.py")]
        good=subprocess.run(exe+[str(ROOT/"EXAMPLE.json")],capture_output=True,check=True)
        self.assertEqual(good.stdout,(ROOT/"EXAMPLE-RESULT.json").read_bytes())
        bad=subprocess.run(exe+[str(ROOT/"missing.json")],capture_output=True)
        self.assertEqual(bad.returncode,2);self.assertFalse(bad.stdout)

if __name__=="__main__":unittest.main()
