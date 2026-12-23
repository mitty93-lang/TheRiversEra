"""Run the complete HeatBuffer mathematical thermal-accounting workbook."""
import argparse,hashlib,json,sys
from pathlib import Path
from heatbuffer import Material,run_day,no_duplicate_keys
import heat_retention,heat_sequence,heat_cycle,heat_startup,heat_reserve,heat_sizing,heat_capacity
def base(d):
    if type(d)is not dict or set(d)!={'material','schedule_csv','initial_wh'} or type(d['schedule_csv'])is not str or len(d['schedule_csv'])>128000:raise ValueError('invalid one-day ideal worksheet')
    return run_day(Material.parse(d['material']),d['schedule_csv'],d['initial_wh'])
OPS={'ideal-day':base,'retention-rate':heat_retention.solve,'multi-day':heat_sequence.sequence,'periodic-state':heat_cycle.periodic,'startup':heat_startup.startup,'finite-reserve':heat_reserve.reserve,'sampled-capacity':heat_sizing.size,'continuous-capacity':heat_capacity.solve}
def solve(d):
    if type(d)is not dict or set(d)!={'queries'} or type(d['queries'])is not list or not 1<=len(d['queries'])<=8:raise ValueError('expected one to eight queries')
    seen=set();out=[]
    for q in d['queries']:
        if type(q)is not dict or set(q)!={'id','operation','input'} or type(q['id'])is not str or not 1<=len(q['id'])<=64 or q['id'] in seen or type(q['operation'])is not str or q['operation'] not in OPS:raise ValueError('invalid worksheet query')
        seen.add(q['id']);out.append(dict(id=q['id'],operation=q['operation'],result=OPS[q['operation']](q['input'])))
    return dict(schema='heatbuffer.workbook.v1',scope='idealized educational thermal-energy accounting, not an installation or equipment qualification',results=out)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('workbook',type=Path);p.add_argument('--verify',type=Path);a=p.parse_args()
    try:
        with a.workbook.open('rb') as f:raw=f.read(128001)
        if len(raw)>128000:raise ValueError('workbook exceeds limit')
        d=solve(json.loads(raw,object_pairs_hook=no_duplicate_keys));d['input_sha256']=hashlib.sha256(raw).hexdigest()
        out=(json.dumps(d,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
        if len(out)>10_000_000:raise ValueError('report exceeds limit')
        if a.verify:
            with a.verify.open('rb') as f:prior=f.read(10_000_001)
            if prior!=out:raise ValueError('exact workbook result differs')
            out=(json.dumps(dict(verified=True,report_sha256=hashlib.sha256(out).hexdigest()),sort_keys=True)+'\n').encode()
        sys.stdout.buffer.write(out)
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+'\n')
if __name__=='__main__':main()
