"""Compare recorded mixture proportions. Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse
from fractions import Fraction as F
import json
import re

def report(rows,basis):
    if not rows or basis not in ("mass","amount") or len({name for name,_,_ in rows})!=len(rows):
        raise ValueError("need unique components and a declared mass or amount basis")
    if any(v<0 or m<=0 for _,v,m in rows) or not sum(v for _,v,m in rows):
        raise ValueError("require positive molar masses and nonnegative amounts with a positive total")
    a=[(n,v/m,v) if basis=="mass" else (n,v,v*m) for n,v,m in rows]
    amount=sum(x[1] for x in a); mass=sum(x[2] for x in a)
    return {"basis":basis,"mean_molar_mass_exact_g_mol":str(mass/amount),
            "components":[{"label":n,"amount_fraction_exact":str(v/amount),"mass_fraction_exact":str(m/mass)} for n,v,m in a]}

def value(s):
    if not re.fullmatch(r"[0-9]{1,8}(?:[.][0-9]{1,8})?",s): raise ValueError("expected an unsigned bounded decimal")
    return F(s)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--basis",choices=["mass","amount"],required=True);p.add_argument("component",nargs="+",help="label:observed_value:molar_mass_g_mol")
    a=p.parse_args()
    try:
        if len(a.component)>100:raise ValueError("at most 100 components")
        v=[]
        for x in a.component:
            n,y,m=x.split(":")
            if not n or not n.isprintable() or len(n)>80: raise ValueError("invalid label")
            v.append((n,value(y),value(m)))
        print(json.dumps(report(v,a.basis),indent=2))
    except (ValueError,ArithmeticError) as e:p.error(str(e))
if __name__=="__main__":main()
