"""Exact periodic storage with boundary carryover retention and curtailment."""
import argparse,json,re
from fractions import Fraction as F
from pathlib import Path

def number(x):
    if type(x) is int and abs(x)<=10**8: return F(x)
    if isinstance(x,str) and re.fullmatch(r'-?[0-9]{1,8}(?:/[1-9][0-9]{0,5}|\.[0-9]{1,6})?',x): return F(x)
    raise ValueError('use bounded integers or rational strings')

def solve(cfg):
    if not isinstance(cfg,dict) or set(cfg)!={'steps','capacity_wh'}: raise ValueError('expected steps and capacity_wh')
    rows=cfg['steps'];cap=None if cfg['capacity_wh'] is None else number(cfg['capacity_wh'])
    if (cap is not None and cap<0) or not isinstance(rows,list) or not 1<=len(rows)<=96:
        raise ValueError('invalid capacity or step count')
    pairs=[]
    for x in rows:
        if not isinstance(x,list) or len(x)!=2: raise ValueError('expected [retention,net_wh]')
        a,d=map(number,x)
        if not 0<a<=1: raise ValueError('retention must be in (0,1]')
        pairs.append((a,d))
    needed=[];full=[]
    for i in range(len(pairs)):
        prod=F(1);balance=F(0);r=F(0)
        for a,d in (pairs+pairs)[i:i+len(pairs)]:
            prod*=a;balance=a*balance+d;r=max(r,-balance/prod)
        needed.append(r);full.append((prod,balance))
    for i,(p,q) in enumerate(full):
        if (1-p)*needed[i]>q:
            return dict(feasible=False,reason='periodic retention deficit',boundary=i,
                        one_period_retention=str(p),one_period_offset_wh=str(q),
                        required_prefix_wh=str(needed[i]))
    states=needed+needed[:1]
    spill=[a*states[i]+d-states[i+1] for i,(a,d) in enumerate(pairs)]
    losses=[(1-a)*states[i] for i,(a,d) in enumerate(pairs)]
    assert min(spill)>=0 and sum(spill)+sum(losses)==sum(d for a,d in pairs)
    minimum=max(needed)
    return dict(feasible=cap is None or cap>=minimum,minimum_capacity_wh=str(minimum),
                capacity_deficit_wh=str(max(F(0),minimum-cap)) if cap is not None else None,
                storage_wh=list(map(str,states)),curtailment_wh=list(map(str,spill)),leakage_wh=list(map(str,losses)))

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f: raw=f.read(16385)
        if len(raw)>16384: raise ValueError('input exceeds 16 KiB')
        r=solve(json.loads(raw))
    except (ValueError,OSError,RecursionError) as e: p.exit(2,f'retentionloop: {e}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
