"""Fixed decision under an unknown three-tail preference: minimax raw risk and regret."""
from fractions import Fraction as F
from tail_weight_regions import compile_map,forms,at

def preference_decisions(menu,masses,bounds,groups=()):
    groups=tuple(groups);bounds=tuple(bounds);masses=tuple(masses)
    ranking,cells=compile_map(menu,masses,bounds,groups)
    masses=tuple(map(F,masses))
    bounds=tuple((F(a),F(b)) for a,b in bounds)
    groups=tuple((tuple(ix),F(a),F(b)) for ix,a,b in groups)
    planes={n:forms(tuple(map(F,v)),masses,bounds,groups) for n,v in sorted(menu.items())}
    vertices=tuple(sorted({pt for poly,_ in cells for pt in poly}))
    best_here={pt:ranking(pt)[1] for pt in vertices}
    per_plan={}
    for n,ls in planes.items():
        rows=[(max(at(l,pt) for l in ls),pt) for pt in vertices]
        risk=max((value,pt) for value,pt in rows)
        regret=max((value-best_here[pt],pt) for value,pt in rows)
        per_plan[n]={"risk":risk,"regret":regret}
    values={kind:min(row[kind][0] for row in per_plan.values()) for kind in ("risk","regret")}
    winners={kind:tuple(n for n,row in per_plan.items() if row[kind][0]==target)
             for kind,target in values.items()}
    return per_plan,winners

def fixture():
    return preference_decisions({"steady":(5,5,5),"spiky":(1,1,7)},
                                (1,F(1,2),F(1,5)),((0,1),(0,1),(0,F(3,10))))

if __name__=="__main__":
    import json
    rows,winners=fixture()
    print(json.dumps(dict(plans=rows,winners=winners),indent=2,default=str))
