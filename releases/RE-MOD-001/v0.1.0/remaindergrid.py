"""RemainderGrid educational arithmetic. Adam Joseph Rivers, Synthicsoft Labs LLC."""
import argparse
import json
import re
from math import gcd

def solve(pairs):
    r,m=0,1
    steps=[]
    for a,n in pairs:
        if n<1:
            raise ValueError("moduli must be positive")
        a%=n
        g=gcd(m,n)
        delta=a-r
        item={"prior_modulus":m,"new_modulus":n,"gcd":g,"difference":delta}
        if delta%g:
            return {"status":"inconsistent","witness":item,"steps":steps}
        reduced=n//g
        shift=0 if reduced==1 else (delta//g*pow(m//g,-1,reduced))%reduced
        r=(r+m*shift)%(m*reduced)
        m*=reduced
        steps.append({**item,"remainder":r,"modulus":m})
    if not steps:
        raise ValueError("need at least one congruence")
    return {"status":"consistent","remainder":r,"modulus":m,"steps":steps}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("congruence",nargs="+",help="remainder:modulus")
    a=p.parse_args().congruence
    if len(a)>90 or any(not re.fullmatch(r"[+-]?[0-9]{1,24}:[0-9]{1,24}",s) for s in a):
        p.error("supply up to 90 remainder:modulus pairs, 24 digits per value")
    try:
        result=solve([tuple(map(int,s.split(":"))) for s in a])
    except ValueError as e:
        p.error(str(e))
    print(json.dumps(result,indent=2))
    return 0 if result["status"]=="consistent" else 3

if __name__=="__main__":
    raise SystemExit(main())
