from fractions import Fraction
def select(cost,reports,refinements,fees):
    def robust(group):
        columns=[]
        for j,col in enumerate(zip(*cost)):
            a=[col[i] for i in group]
            if all(x is not None for x in a):columns.append((max(a),j))
        return min(columns,default=None)
    if not reports or len(reports)!=len(refinements) or len(reports)!=len(fees):
        raise ValueError("aligned reports and fees required")
    plan=[]
    for R,F,f in zip(reports,refinements,fees):
        if not R or not F or any(not c for c in F) or set(R)!={i for c in F for i in c} or f<0:
            raise ValueError("invalid refinement or price")
        a=robust(R);b=[robust(g) for g in F]
        opts=[]
        if a is not None:opts.append((a[0],False,(a[1],)))
        if all(x is not None for x in b):opts.append((max(x[0] for x in b)+Fraction(f),True,tuple(x[1] for x in b)))
        if not opts:return None
        plan.append(min(opts))
    return max(x[0] for x in plan),tuple(plan)
