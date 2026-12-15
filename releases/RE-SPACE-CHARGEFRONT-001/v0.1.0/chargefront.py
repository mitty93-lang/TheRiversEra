"""Exact periodic charge-power threshold for a variable civil demand profile."""
import argparse,json,runpy
from fractions import Fraction as F
from pathlib import Path
src=runpy.run_path(str(Path(__file__).with_name('_eclipsebuffer.py')))
model=src['dispatch'];num=src['num']
def threshold(trace,cap,dis,ec,ed,step):
    def run(i):return model(trace,F(0),cap,i*step,dis,ec,ed)
    max_power=max((net for t,net in trace),default=F(0))
    last=max(0,-(-max_power//step))
    r=run(last)
    if not r['feasible']:return dict(feasible=False,reason=r['reason'],required_j=r.get('required_j'))
    lo,hi=-1,last
    while hi-lo>1:
        mid=(lo+hi)//2
        if run(mid)['feasible']:hi=mid
        else:lo=mid
    return dict(feasible=True,charge_threshold_w=hi*step,
                witness=run(hi),one_step_below=run(hi-1) if hi else None)
def solve(cfg):
    keys={'steps','capacities_j','reserve_j','discharge_w','eta_charge','eta_discharge','charge_step_w'}
    if not isinstance(cfg,dict) or set(cfg)!=keys:raise ValueError('expected documented trace and storage fields')
    rows,caps=cfg['steps'],cfg['capacities_j']
    if not isinstance(rows,list) or not 1<=len(rows)<=48 or not isinstance(caps,list) or not 1<=len(caps)<=20:
        raise ValueError('expected 1–48 steps and 1–20 capacity options')
    trace=[]
    for r in rows:
        if not isinstance(r,list) or len(r)!=3:raise ValueError('expected [seconds,generation_w,demand_w]')
        t,g,d=map(num,r)
        if not 0<t<=36000:raise ValueError('duration outside study range')
        trace.append((t,g-d))
    reserve,dis,ec,ed,step=map(num,[cfg[k] for k in ('reserve_j','discharge_w','eta_charge','eta_discharge','charge_step_w')])
    if not(0<ec<=1 and 0<ed<=1 and F(1,1000)<=step<=10000):raise ValueError('invalid efficiency or charge power grid')
    points=[]
    for cap in map(num,caps):
        if cap<reserve:raise ValueError('capacity below protected reserve')
        points.append(dict(capacity_j=cap,usable_j=cap-reserve,**threshold(trace,cap-reserve,dis,ec,ed,step)))
    return json.loads(json.dumps(dict(segments=len(rows),frontier=points),default=str))
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
    try:
        with a.input.open('rb') as f:raw=f.read(16385)
        if len(raw)>16384:raise ValueError('file exceeds 16 KiB')
        r=solve(json.loads(raw))
    except (ValueError,OSError,RecursionError) as e:p.exit(2,f'chargefront: {e}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
