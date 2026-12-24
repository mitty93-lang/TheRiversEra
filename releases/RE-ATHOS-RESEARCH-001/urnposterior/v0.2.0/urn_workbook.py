"""Exact finite classroom urn probability workbook; no wagering or physical application."""
import argparse,hashlib,json,sys
from pathlib import Path
from urnposterior import unique
import urnposterior,arrival_pair,conditional_arrival,observed_inventory,block_predictive,block_observed,sequential_blocks,future_pair,ordinal_arrival,ordinal_pair
OPS={'origin-posterior':urnposterior.solve,'arrival-pair':arrival_pair.solve,'conditional-arrival':conditional_arrival.solve,'observed-inventory':observed_inventory.solve,'block-predictive':block_predictive.solve,'block-observed':block_observed.solve,'sequential-blocks':sequential_blocks.solve,'future-pair':future_pair.solve,'ordinal-arrival':ordinal_arrival.solve,'ordinal-pair':ordinal_pair.solve}
def solve(d):
    if type(d)is not dict or set(d)!={'queries'} or type(d['queries'])is not list or not 1<=len(d['queries'])<=12:raise ValueError('expected 1 to 12 queries')
    seen=set();out=[]
    for q in d['queries']:
        if type(q)is not dict or set(q)!={'id','operation','input'} or type(q['id'])is not str or not 1<=len(q['id'])<=64 or q['id'] in seen or type(q['operation'])is not str or q['operation'] not in OPS:raise ValueError('invalid query')
        seen.add(q['id']);r=OPS[q['operation']](q['input']);out.append(dict(id=q['id'],operation=q['operation'],result=r))
    return dict(schema='athos.urn-workbook.v1',held_queries=sum(x['result'].get('status')=='hold' for x in out),scope='exact finite classroom probability',results=out)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('workbook',type=Path);p.add_argument('--verify',type=Path);a=p.parse_args()
    try:
        with a.workbook.open('rb') as f:raw=f.read(100001)
        if len(raw)>100000:raise ValueError('oversize input')
        d=solve(json.loads(raw,object_pairs_hook=unique));d['input_sha256']=hashlib.sha256(raw).hexdigest()
        out=(json.dumps(d,sort_keys=True,indent=2)+'\n').encode()
        if len(out)>10_000_000:raise ValueError('report exceeds bounds')
        if a.verify:
            with a.verify.open('rb') as f:prior=f.read(10_000_001)
            if prior!=out:raise ValueError('exact workbook output differs')
            out=(json.dumps(dict(verified=True,report_sha256=hashlib.sha256(out).hexdigest(),held_queries=d['held_queries']),sort_keys=True)+'\n').encode()
        sys.stdout.buffer.write(out);return int(bool(d['held_queries']) and not a.verify)
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+'\n')
if __name__=='__main__':raise SystemExit(main())
