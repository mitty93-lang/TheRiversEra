from dataclasses import dataclass
from fractions import Fraction as Q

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
