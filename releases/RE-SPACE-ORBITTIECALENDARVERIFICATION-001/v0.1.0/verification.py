from fractions import Fraction
def select(costs,reports,fees):
    """Optimize whether to verify an ambiguous report, given fixed feasible cycle menu.
    costs[c][s] is the total bill of schedule s in calendar c; None means infeasible.
    """
    if not costs or not reports or len(reports)!=len(fees) or any(not r for r in reports):
        raise ValueError("nonempty calendars, reports, and aligned fees required")
    if sorted({i for r in reports for i in r})!=list(range(len(costs))) or not costs[0] or any(len(x)!=len(costs[0]) for x in costs):
        raise ValueError("calendar labels and cycle columns must align")
    if any(Fraction(f)<0 for f in fees):raise ValueError("nonnegative verification fee required")
    states=[]
    for R,fee in zip(reports,fees):
        alternatives=[]
        for j in range(len(costs[0])):
            col=[costs[i][j] for i in R]
            if all(x is not None for x in col):alternatives.append((max(col),False,j))
        rows=[[(v,j) for j,v in enumerate(costs[i]) if v is not None] for i in R]
        if all(rows):
            picks=[min(row) for row in rows]
            alternatives.append((max(x for x,_ in picks)+Fraction(fee),True,tuple(j for _,j in picks)))
        if not alternatives:return None
        states.append(min(alternatives))
    return max(v for v,_,_ in states),tuple(states)
