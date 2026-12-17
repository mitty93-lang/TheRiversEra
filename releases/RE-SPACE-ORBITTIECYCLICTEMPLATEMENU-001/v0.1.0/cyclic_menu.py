"""Exact template bands on a circular phase label set."""
import json,sys
import chronological_menu


def solve(prices,templates):
    linear=chronological_menu.solve(prices,templates)
    n=len(prices);out=[]
    for cut in range(n):
        rotation=prices[cut:]+prices[:cut]
        v=chronological_menu.solve(rotation,templates)
        bands=[[(i+cut)%n for i in g["armed_slots"]] for g in v["schedule"]]
        out.append((v["worst_cost"],cut,bands))
    value,cut,bands=min(out)
    return {"cyclic_worst_cost":value,"linear_worst_cost":linear["worst_cost"],"selected_cut":cut,
            "schedule":[{"eligible_starts":b,"armed_slots":b,"earliest_actual_start":min(b),"cost":sum(prices[i] for i in b)} for b in bands]}


if __name__=="__main__":
    try:
        with open(sys.argv[1]) as f:d=json.load(f)
        print(json.dumps({k:solve(**v) for k,v in d.items()},sort_keys=True))
    except (ValueError,IndexError,TypeError,OSError) as e:raise SystemExit(str(e))
