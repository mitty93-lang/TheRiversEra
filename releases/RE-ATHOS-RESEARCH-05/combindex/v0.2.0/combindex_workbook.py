"""Bounded exact combinatorial subset workbook for finite educational examples."""
import argparse,hashlib,json,sys
from pathlib import Path
import combindex,quota_index,interval_index,prefix_index,conditioned_index
OPS={'unconstrained':combindex.solve,'exact-quota':quota_index.solve,'interval-quota':interval_index.solve,'prefix-interval':prefix_index.solve,'conditioned':conditioned_index.solve}
def unique(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError('duplicate JSON field')
        d[k]=v
    return d
def solve(d):
    if type(d)is not dict or set(d)!={'queries'} or type(d['queries'])is not list or not 1<=len(d['queries'])<=12:raise ValueError('expected 1 to 12 queries')
    seen=set();out=[]
    for q in d['queries']:
        if type(q)is not dict or set(q)!={'id','operation','input'} or type(q['id'])is not str or not 1<=len(q['id'])<=64 or q['id'] in seen or type(q['operation'])is not str or q['operation'] not in OPS:raise ValueError('invalid query')
        seen.add(q['id']);out.append(dict(id=q['id'],operation=q['operation'],result=OPS[q['operation']](q['input'])))
    return dict(schema='athos.combindex.workbook.v1',scope='finite exact educational subset counting and ranking',results=out)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('workbook',type=Path);p.add_argument('--verify',type=Path);a=p.parse_args()
    try:
        with a.workbook.open('rb') as f:raw=f.read(65537)
        if len(raw)>65536:raise ValueError('workbook too large')
        result=solve(json.loads(raw,object_pairs_hook=unique));result['input_sha256']=hashlib.sha256(raw).hexdigest()
        out=(json.dumps(result,sort_keys=True,indent=2)+'\n').encode()
        if a.verify:
            with a.verify.open('rb') as f:prior=f.read(1_000_001)
            if prior!=out:raise ValueError('exact report differs')
            out=(json.dumps(dict(verified=True,report_sha256=hashlib.sha256(out).hexdigest()),sort_keys=True)+'\n').encode()
        sys.stdout.buffer.write(out)
    except (OSError,ValueError,KeyError,TypeError,ArithmeticError,RecursionError) as e:p.exit(2,str(e)+'\n')
if __name__=='__main__':main()
