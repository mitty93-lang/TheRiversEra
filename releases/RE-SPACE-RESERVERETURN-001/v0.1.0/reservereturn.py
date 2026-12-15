"""Find phase-specific recharge readiness after an observed loss in storage energy."""
import json,runpy,sys
from pathlib import Path
E=runpy.run_path(str(Path(__file__).with_name('eclipsebuffer.py')))
num=E['num']

def solve(c):
    if not isinstance(c,dict) or set(c)!={'orbital','post_event_usable_j','recovery_cycles','emergency_w'}:raise ValueError('invalid configuration keys')
    o=c['orbital']
    nominal=E['solve'](o)['trial']
    if not nominal['feasible']:raise ValueError('nominal trial load must be sustainable')
    n=c['recovery_cycles']
    if type(n)!=int or not 1<=n<=32:raise ValueError('recovery_cycles must be 1–32')
    start=num(c['post_event_usable_j'])
    trace=[tuple(map(num,v)) for v in o['segments']]
    load,cap,reserve,charge,discharge,ec,ed=map(num,[o[k] for k in ['trial_w','capacity_j','reserve_j','charge_w','discharge_w','eta_charge','eta_discharge']])
    cap-=reserve
    emergency=num(c['emergency_w'])
    if emergency>load:raise ValueError('emergency load must not exceed nominal')
    if start>cap:raise ValueError('post-event energy exceeds usable capacity')
    bounds=[num(z['start_j']) for z in nominal['intervals']]
    result=[]
    for phase in range(len(trace)):
        e=start;elapsed=0
        row=dict(start_phase=phase,minimum_immediately_sustainable_j=str(bounds[phase]),first_ready_seconds=None,first_failure_seconds=None)
        for j in range(n*len(trace)+1):
            k=(phase+j)%len(trace)
            if e>=bounds[k]:
                row['first_ready_seconds']=str(elapsed);break
            if j==n*len(trace):break
            duration,g=trace[k];net=g-emergency
            if -net>discharge:
                row['first_failure_seconds']=str(elapsed);break
            if net<0 and e+duration*net/ed<0:
                row['first_failure_seconds']=str(elapsed+e*ed/(-net));break
            e=min(cap,e+duration*(min(charge,net)*ec if net>=0 else net/ed));elapsed+=duration
        result.append(row)
    return result
if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('provide JSON path')
        with open(sys.argv[1],'rb') as f:data=f.read(65537)
        if len(data)>65536:raise ValueError('input exceeds 64 KiB')
        print(json.dumps(solve(json.loads(data)),indent=2))
    except (ValueError,TypeError,KeyError,OSError,ZeroDivisionError,RecursionError) as e:print(e,file=sys.stderr);sys.exit(2)
