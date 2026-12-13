"""Offline weighted gradebook and single-assignment target calculator."""
import argparse,json,re,sys
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction as Q
from pathlib import Path
MAX_BYTES=524288
ID=re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,39}")
def fields(obj,req,opt=""):
    if not isinstance(obj,dict) or not set(req.split())<=set(obj)<=set((req+" "+opt).split()):
        raise ValueError("expected fields: "+req)
def identifier(x,name):
    if not isinstance(x,str) or not ID.fullmatch(x):raise ValueError(f"invalid {name} id")
    return x
def quantity(x,name,minimum=0,maximum=1_000_000):
    if type(x) is int:x=Decimal(x)
    if not isinstance(x,Decimal) or not x.is_finite() or not minimum<=x<=maximum or x.as_tuple().exponent < -6:
        raise ValueError(f"{name}: use a decimal in {minimum}–{maximum}, at most six decimal places")
    return Q(x)

def rounded(q,digits=4,up=False):
    if q is None:return None
    absolute=abs(q)
    n,d=(absolute*10**digits).as_integer_ratio()
    rounded=(n+d-1)//d if up else (2*n+d)//(2*d)
    x,y=divmod(rounded,10**digits)
    sign="-" if q<0 and rounded else ""
    return sign+(f"{x}.{y:0{digits}d}" if digits else str(x))

def display(q,digits=4):
    return None if q is None else {"decimal":rounded(q,digits),"exact":str(q)}

@dataclass(frozen=True)
class Item:
    id:str
    status:str
    max_points:Q
    points:Q

def load(obj):
    fields(obj,"groups","target")
    groups=obj["groups"]
    if not isinstance(groups,list) or not 1<=len(groups)<=40:raise ValueError("supply 1–40 grade groups")
    seen=set();item_seen=set();result=[]
    for row in groups:
        fields(row,"id weight assignments")
        label=identifier(row["id"],"group")
        if label in seen:raise ValueError("duplicate group id: "+label)
        seen.add(label)
        w=quantity(row["weight"],"weight",0,100)
        items=row["assignments"]
        if not isinstance(items,list):raise ValueError("assignments must be a list")
        parsed=[]
        for item in items:
            fields(item,"id status max_points","points")
            key=identifier(item["id"],"assignment")
            if key in item_seen:raise ValueError("duplicate assignment id: "+key)
            item_seen.add(key)
            if len(item_seen)>2000:raise ValueError("maximum 2,000 assignments")
            maximum=quantity(item["max_points"],"max_points",Decimal("0.000001"))
            status=item["status"]
            if status not in ("graded","missing","ungraded","excused"):raise ValueError("unknown assignment status")
            if (status=="graded") != ("points" in item):raise ValueError("only graded assignments must include points")
            pts=quantity(item["points"],"points",0,maximum) if status=="graded" else Q(0)
            parsed.append(Item(key,status,maximum,pts))
        result.append((label,w,parsed))
    if sum(g[1] for g in result)!=100:raise ValueError("group weights must sum to exactly 100 percent")
    goal=obj.get("target")
    if "target" in obj:
        fields(goal,"assignment percentage","score_places")
        chosen=identifier(goal["assignment"],"target assignment")
        threshold=quantity(goal["percentage"],"percentage",0,100)
        places=goal.get("score_places",2)
        if type(places) is not int or not 0<=places<=6:raise ValueError("score_places must be an integer from 0 to 6")
        goal=(chosen,threshold,places)
    return result,goal

def weighted(groups,todo_zero=False,replacement=None):
    work=[]
    for label,w,assignments in groups:
        got=Q(0);possible=Q(0)
        for a in assignments:
            if replacement is not None and a.id==replacement[0]:
                got+=replacement[1];possible+=a.max_points
            elif a.status in ("graded","missing") or (a.status=="ungraded" and todo_zero):
                got+=a.points;possible+=a.max_points
        work.append((label,w,got,possible))
    weight=sum(w for _,w,_,max_points in work if max_points)
    terms=[]
    for label,w,got,possible in work:
        pct=got/possible*100 if possible else None
        effective=Q(w*100,weight) if possible and weight else Q(0)
        row={"group":label,"configured_weight_percent":display(w),"points_earned":display(got,6),
             "points_possible":display(possible,6),"group_percent":display(pct),
             "active_weight_percent":display(effective),"contribution_points":display(pct*effective/100 if pct is not None else Q(0))}
        terms.append(row)
    final=(sum(w*got/possible for _,w,got,possible in work if possible)*100/weight) if weight else None
    return final,terms

def solve(groups,goal):
    name,threshold,places=goal
    found=next((a for _,_,items in groups for a in items if a.id==name),None)
    if found is None or found.status!="ungraded":raise ValueError("target assignment must be a declared ungraded item")
    views={}
    for label,todo_zero in (("other_ungraded_ignored",False),("other_ungraded_as_zero",True)):
        lo=weighted(groups,todo_zero,(name,Q(0)))[0]
        hi=weighted(groups,todo_zero,(name,found.max_points))[0]
        out={"grade_at_zero":display(lo),"grade_at_full_score":display(hi)}
        if lo is None:
            out["status"]="no_positive_active_weight"
        elif threshold<=lo:
            out.update(status="already_at_target",minimum_score=display(Q(0),places),score_rounded_up=rounded(Q(0),places,True))
        elif threshold>hi or hi==lo:
            out["status"]="unreachable"
        else:
            exact=found.max_points*(threshold-lo)/(hi-lo)
            ceiling=rounded(exact,places,True)
            if Q(ceiling)>found.max_points:
                out.update(status="exact_target_with_finer_score",minimum_score=display(exact,places),score_rounded_up=None)
            else:
                out.update(status="reachable",minimum_score=display(exact,places),score_rounded_up=ceiling)
        views[label]=out
    return {"assignment":name,"target_percent":display(threshold),"max_points":display(found.max_points,6),
            "score_decimal_places":places,"scenarios":views}

def report(obj):
    groups,goal=load(obj)
    known,current=weighted(groups)
    floor,projection=weighted(groups,True)
    statuses=dict.fromkeys(("graded","missing","ungraded","excused"),0)
    for _,_,a in groups:
        for item in a:statuses[item.status]+=1
    answer={"schema":"gradelens.report.v1","status_counts":statuses,
            "current":{"overall_percent":display(known),"groups":current},
            "all_ungraded_as_zero":{"overall_percent":display(floor),"groups":projection}}
    if goal is not None:answer["target"]=solve(groups,goal)
    return answer

def unique(pairs):
    obj={}
    for k,v in pairs:
        if k in obj:raise ValueError(f"duplicate JSON field {k!r}")
        obj[k]=v
    return obj

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("gradebook",type=Path)
    p.add_argument("--summary",action="store_true")
    a=p.parse_args()
    try:
        with a.gradebook.open("rb") as f: raw=f.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:raise ValueError("input exceeds 512 KiB")
        ans=report(json.loads(raw.decode("utf-8-sig"),parse_float=Decimal,object_pairs_hook=unique))
        if not a.summary:print(json.dumps(ans,indent=2,sort_keys=True))
        else:
            for label,k in (("Current grade","current"),("All ungraded as zero","all_ungraded_as_zero")):
                pct=ans[k]["overall_percent"]
                print(f"{label}: {pct['decimal']+'%' if pct else 'not available'}")
            if "target" in ans:
                for label,data in ans["target"]["scenarios"].items():
                    score=data.get("score_rounded_up")
                    print(f"{label.replace('_',' ')}: {score+' points' if score is not None else data['status'].replace('_',' ')}")
    except (OSError,ArithmeticError,ValueError,RecursionError) as exc:
        p.exit(2,f"gradelens: {exc}\n")
    return 0

if __name__=="__main__":sys.exit(main())

