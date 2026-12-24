"""Propagate rational interval bounds through a small inert arithmetic recipe."""
import argparse,hashlib,json,re,sys
from fractions import Fraction as F
from pathlib import Path

ID=re.compile(r'[A-Za-z][A-Za-z0-9_]{0,39}')
def parse(s):
 if not isinstance(s,str)or not re.fullmatch(r'-?[0-9]{1,10}(?:\.[0-9]{1,8})?',s):raise ValueError('expected bounded decimal input')
 return F(s)
def unique(items):
 d={}
 for k,v in items:
  if k in d:raise ValueError('duplicate JSON key')
  d[k]=v
 return d
def evaluate(d):
 if not isinstance(d,dict)or set(d)!={'inputs','steps'}or not isinstance(d['inputs'],dict)or not 1<=len(d['inputs'])<=32 or not isinstance(d['steps'],list)or not 1<=len(d['steps'])<=32:
  raise ValueError('expected 1–32 inputs and 1–32 steps')
 vals={}
 for k,v in d['inputs'].items():
  if not ID.fullmatch(k)or not isinstance(v,list)or len(v)!=2:raise ValueError('invalid interval key/endpoints')
  lo,hi=map(parse,v)
  if lo>hi:raise ValueError('reversed interval')
  vals[k]=lo,hi
 out=[]
 for step in d['steps']:
  if not isinstance(step,dict)or set(step)!={'name','op','left','right'}or not all(isinstance(x,str)for x in step.values()):raise ValueError('invalid step')
  n,op,l,r=[step[k]for k in ('name','op','left','right')]
  if not ID.fullmatch(n)or n in vals or l not in vals or r not in vals:raise ValueError('duplicate step name or forward reference')
  a,b=vals[l];c,e=vals[r]
  if op=='add':lo,hi=a+c,b+e
  elif op=='subtract':lo,hi=a-e,b-c
  elif op in ('multiply','divide'):
   if op=='divide':
    if c<=0<=e:raise ValueError('division by interval containing zero')
    c,e=1/e,1/c
   options=[x*y for x in (a,b)for y in (c,e)]
   lo,hi=min(options),max(options)
  else:raise ValueError('unknown operation')
  if any(q.numerator.bit_length()>256 or q.denominator.bit_length()>256 for q in (lo,hi)):raise ValueError('intermediate rational exceeds 256-bit bound')
  vals[n]=(lo,hi);out.append(dict(name=n,lower=str(lo),upper=str(hi)))
 return dict(schema='athos.bound-check.v1',steps=out)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('input',type=Path);a=p.parse_args()
 try:
  with a.input.open('rb')as f:raw=f.read(32769)
  if len(raw)>32768:raise ValueError('input exceeds 32 KiB')
  r=evaluate(json.loads(raw.decode(),object_pairs_hook=unique));r['input_sha256']=hashlib.sha256(raw).hexdigest()
 except (OSError,ValueError,RecursionError)as e:
  print(f'Cannot propagate intervals: {e}',file=sys.stderr);return 2
 print(json.dumps(r,indent=2,sort_keys=True));return 0
if __name__=='__main__':sys.exit(main())
