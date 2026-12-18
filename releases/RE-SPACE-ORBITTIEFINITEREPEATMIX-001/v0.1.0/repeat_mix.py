"""Exact finite-repeat worst profile average for one fleet of circular schedules."""
from fractions import Fraction as F
from world_mix import vectors, optimize

def finite(prices,cuts,cap,repetitions):
    if type(repetitions) is not int or repetitions<1: raise ValueError("positive repetition count required")
    prices=tuple(tuple(x) for x in prices); cuts=tuple(cuts)
    scores=vectors(prices,cuts,cap)
    states={(0,0):()}
    for _ in range(repetitions):
        pending={}
        for (a,b),plan in states.items():
            for (x,y),schedule in scores.items():
                key=a+x,b+y
                trial=tuple(sorted(plan+(schedule,)))
                if key not in pending or trial<pending[key]:pending[key]=trial
        # Within a fixed number of repetitions, dominance survives any common suffix.
        states={}
        best_y=None
        for key in sorted(pending):
            if best_y is None or key[1]<best_y:
                states[key]=pending[key];best_y=key[1]
    worst,totals,plan=min((max(total),total,plan) for total,plan in states.items())
    return F(worst,repetitions),totals,plan,optimize(prices,cuts,cap)[1]
