"""Run a bounded workbook of fictional HabitatWater numerical scenarios."""
import argparse,hashlib,json,sys
from decimal import Decimal as D,InvalidOperation
from pathlib import Path
from habitat_water import Config,simulate
import timing_envelope,delivery_boundary,split_delivery,delivery_schedule,delivery_omission
def unique(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError("duplicate JSON field")
        d[k]=v
    return d
def simulation(d):
    if type(d)is not dict or set(d)!={"config","outages","deliveries"} or type(d['config'])is not dict:raise ValueError("invalid simulation worksheet")
    c=d['config']
    if not set(c)<=set(Config.__dataclass_fields__)-{'outages','deliveries'}:raise ValueError('unsupported config')
    if type(d['outages'])is not list or type(d['deliveries'])is not list or len(d['outages'])>30 or len(d['deliveries'])>30:raise ValueError('bounded input lists')
    if any(type(x)is not list or len(x)!=2 or any(type(y)is not int for y in x) for x in d['outages']):raise ValueError('invalid outage')
    if any(type(x)is not list or len(x)!=2 or type(x[0])is not int for x in d['deliveries']):raise ValueError('invalid delivery')
    b=Config(**{k:v if k in ('days','crew') else D(str(v)) for k,v in c.items()},outages=tuple(map(tuple,d['outages'])),deliveries=tuple((day,D(str(v))) for day,v in d['deliveries']))
    b.validate()
    if b.days>365:raise ValueError('worksheet horizon limit')
    return simulate(b)
OPS={'simulation':simulation,'timing':timing_envelope.solve,'boundary':delivery_boundary.solve,'two-date':split_delivery.solve,'multi-date':delivery_schedule.solve,'single-omission':delivery_omission.solve}
def solve(d):
    if type(d)is not dict or set(d)!={'queries'} or type(d['queries'])is not list or not 1<=len(d['queries'])<=6:raise ValueError('expected 1 to 6 worksheets')
    seen=set();out=[]
    for q in d['queries']:
        if type(q)is not dict or set(q)!={'id','operation','input'} or type(q['id'])is not str or not 1<=len(q['id'])<=64 or q['id'] in seen or type(q['operation'])is not str or q['operation'] not in OPS:raise ValueError('invalid worksheet query')
        seen.add(q['id']);out.append(dict(id=q['id'],operation=q['operation'],result=OPS[q['operation']](q['input'])))
    return dict(schema='habitatwater.workbook.v1',scope='fictional numerical comparison for education, not physical reserve, flight or water safety determination',results=out)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('worksheet',type=Path);p.add_argument('--verify',type=Path);a=p.parse_args()
    try:
        with a.worksheet.open('rb') as f:raw=f.read(100001)
        if len(raw)>100000:raise ValueError('worksheet too large')
        result=solve(json.loads(raw,object_pairs_hook=unique));result['input_sha256']=hashlib.sha256(raw).hexdigest()
        out=(json.dumps(result,sort_keys=True,indent=2,default=lambda x:format(x,'f'))+'\n').encode()
        if len(out)>10_000_000:raise ValueError('report exceeds limit')
        if a.verify:
            with a.verify.open('rb') as f:prior=f.read(10_000_001)
            if prior!=out:raise ValueError('report differs')
            out=(json.dumps(dict(verified=True,report_sha256=hashlib.sha256(out).hexdigest()),sort_keys=True)+'\n').encode()
        sys.stdout.buffer.write(out)
    except (OSError,ValueError,KeyError,TypeError,InvalidOperation,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+'\n')
if __name__=='__main__':main()
