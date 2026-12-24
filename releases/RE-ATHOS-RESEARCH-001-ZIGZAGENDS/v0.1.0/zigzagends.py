"""Exact small classroom alternating permutations conditioned on endpoints."""
from pathlib import Path
from functools import lru_cache
from upstream.zigzagwitness import solve
import argparse,base64,hashlib,json,re,sys
ROOT=Path(__file__).resolve().parent
SCHEMA='athos.zigzagends.lesson.v1'
CREDIT='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC'
def sha(b):return hashlib.sha256(b).hexdigest()
def canon(x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
def unique(items):
 d={}
 for k,v in items:
  if k in d:raise ValueError('duplicate field')
  d[k]=v
 return d
def fields(x,expected):
 if type(x) is not dict or set(x)!=set(expected.split()):raise ValueError('unexpected or missing fields')
def counter(n,last):
 @lru_cache(None)
 def count(mask,prev,up):
  if not mask:return int(prev==last)
  total=0
  for j in range(1,n+1):
   bit=1<<(j-1)
   if mask&bit and ((j>prev) if up else (j<prev)):total+=count(mask^bit,j,not up)
  return total
 return count
def matrix(n,up):
 full=(1<<n)-1
 return [[counter(n,j)(full^(1<<(i-1)),i,up) for j in range(1,n+1)] for i in range(1,n+1)]
def select(n,up,first,last,index):
 full=(1<<n)-1;mask=full^(1<<(first-1));count=counter(n,last)
 total=count(mask,first,up)
 if not 0<=index<total:raise ValueError('conditional index outside endpoint class')
 out=[first]
 while mask:
  for j in range(1,n+1):
   bit=1<<(j-1)
   if not mask&bit or not ((j>out[-1]) if up else (j<out[-1])):continue
   m=count(mask^bit,j,not up)
   if index>=m:index-=m
   else:out.append(j);mask^=bit;up=not up;break
  else:raise ValueError('conditional counting inconsistency')
 return out
def analyze(raw):
 if len(raw)>32768:raise ValueError('input exceeds 32 KiB')
 x=json.loads(raw.decode('utf-8'),object_pairs_hook=unique)
 fields(x,'schema cases')
 if x['schema']!=SCHEMA or type(x['cases']) is not list or not 1<=len(x['cases'])<=8:raise ValueError('invalid lesson')
 result=[];ids=set()
 for c in x['cases']:
  fields(c,'id size direction requests');id=c['id'];n=c['size'];d=c['direction'];req=c['requests']
  if type(id) is not str or not re.fullmatch('case-[a-z][a-z0-9-]{0,29}',id) or id in ids:raise ValueError('invalid or duplicate case id')
  ids.add(id)
  if type(n) is not int or not 1<=n<=9 or d not in ('up','down') or type(req) is not list or len(req)>16:raise ValueError('size 1–9, direction up/down and up to 16 requests required')
  mat=matrix(n,d=='up');native=solve({'size':n,'direction':d,'index':0})
  rows=[sum(a) for a in mat];cols=[sum(a[j] for a in mat) for j in range(n)]
  if rows!=native['by_first_value'] or sum(rows)!=native['total']:raise ValueError('native count cross-check failed')
  out=[];seen=set()
  for q in req:
   fields(q,'first last index');a,b,k=q['first'],q['last'],q['index']
   if any(type(z) is not int for z in (a,b,k)) or not 1<=a<=n or not 1<=b<=n or k<0 or k>1000000 or (a,b,k) in seen:raise ValueError('invalid or duplicate request')
   seen.add((a,b,k));total=mat[a-1][b-1]
   out.append({'first':a,'last':b,'index':k,'count':total,'status':'selected' if k<total else 'unavailable','permutation':select(n,d=='up',a,b,k) if k<total else None})
  result.append({'id':id,'size':n,'direction':d,'total':native['total'],'counts_first_by_last':mat,'first_counts':rows,'last_counts':cols,'native_first_permutation':native['permutation'],'requests':out})
 return {'schema':'athos.zigzagends.report.v1','credit':CREDIT,'source_base64':base64.b64encode(raw).decode(),'source_sha256':sha(raw),'engine_sha256':sha(Path(__file__).read_bytes()),'zigzagwitness_sha256':sha((ROOT/'upstream/zigzagwitness.py').read_bytes()),'cases':result}
def read(p,limit):
 p=Path(p)
 if p.is_symlink() or not p.is_file():raise ValueError('regular local file required')
 with p.open('rb') as f:b=f.read(limit+1)
 if len(b)>limit:raise ValueError('input exceeds bound')
 return b
def main():
 p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='action',required=True)
 a=s.add_parser('study');a.add_argument('lesson');a.add_argument('report')
 a=s.add_parser('verify');a.add_argument('report');a.add_argument('pin');a=p.parse_args()
 try:
  if a.action=='study':
   b=canon(analyze(read(a.lesson,32768)))
   with Path(a.report).open('xb') as f:f.write(b)
   print(sha(b));return 0
  b=read(a.report,1048576)
  if sha(b)!=a.pin:raise ValueError('report pin mismatch')
  r=json.loads(b,object_pairs_hook=unique)
  if b!=canon(analyze(base64.b64decode(r['source_base64'],validate=True))):raise ValueError('report replay mismatch')
  print('Verified',a.pin);return 0
 except (ValueError,OSError,TypeError,KeyError,RecursionError) as e:
  print('ZigzagEnds:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
