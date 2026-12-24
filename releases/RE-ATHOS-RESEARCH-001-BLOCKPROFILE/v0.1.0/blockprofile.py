"""Exact fictional classroom labeled grouping profiles and witnesses."""
from pathlib import Path
from collections import Counter,defaultdict
from math import factorial
import argparse,base64,hashlib,json,re,sys
from upstream.blockwitness import analyze as native
ROOT=Path(__file__).resolve().parent
CREDIT='Adam Joseph Rivers, CEO & Founder, Synthicsoft Labs LLC'
SCHEMA='athos.blockprofile.lesson.v1'
def sha(x):return hashlib.sha256(x).hexdigest()
def canon(x):return (json.dumps(x,sort_keys=True,ensure_ascii=True,separators=(',',':'))+'\n').encode('ascii')
def unique(items):
 d={}
 for k,v in items:
  if k in d:raise ValueError('duplicate field')
  d[k]=v
 return d
def fields(x,keys):
 if type(x) is not dict or set(x)!=set(keys.split()):raise ValueError('unexpected fields')
def profiles(n,sizes,maxsize=None):
 if n==0:yield ();return
 for v in sorted(sizes,reverse=True):
  if v<=n and (maxsize is None or v<=maxsize):
   for p in profiles(n-v,sizes,v):yield (v,)+p
def formula(p):
 n=sum(p);den=1
 for v in p:den*=factorial(v)
 for c in Counter(p).values():den*=factorial(c)
 q,r=divmod(factorial(n),den)
 if r:raise ArithmeticError('nonintegral profile count')
 return q
def words(n,sizes):
 # Canonical block labels appear in increasing order of first occurrence.
 if not n:yield ();return
 if not sizes:return
 cap=max(sizes)
 def visit(word,counts):
  if len(word)==n:
   if all(c in sizes for c in counts):yield word
   return
  for j in range(len(counts)+1):
   if j==len(counts):yield from visit(word+(j,),counts+(1,))
   elif counts[j]<cap:
    a=list(counts);a[j]+=1;yield from visit(word+(j,),tuple(a))
 yield from visit((0,),(1,))
def groups(word):
 return [[i+1 for i,k in enumerate(word) if k==j] for j in range(max(word,default=-1)+1)]
def profile(word):return tuple(sorted(Counter(word).values(),reverse=True))
def analyze(raw):
 if len(raw)>32768:raise ValueError('lesson exceeds 32 KiB')
 o=json.loads(raw.decode('utf-8'),object_pairs_hook=unique)
 fields(o,'schema cases')
 if o['schema']!=SCHEMA or type(o['cases']) is not list or not 1<=len(o['cases'])<=8:raise ValueError('invalid lesson')
 result=[];seen=set()
 for c in o['cases']:
  fields(c,'id items allowed_sizes requests');i=c['id'];n=c['items'];s=c['allowed_sizes'];req=c['requests']
  if type(i) is not str or not re.fullmatch('case-[a-z][a-z0-9-]{0,29}',i) or i in seen:raise ValueError('invalid/duplicate case id')
  seen.add(i)
  if type(n) is not int or not 0<=n<=8 or type(s) is not list or len(s)>8 or any(type(k) is not int or not 1<=k<=8 for k in s) or len(set(s))!=len(s) or type(req) is not list or len(req)>16:raise ValueError('invalid items/allowed sizes/requests')
  by=defaultdict(list)
  for w in words(n,set(s)):by[profile(w)].append(w)
  expected={p:formula(p) for p in profiles(n,set(s))}
  if {p:len(w) for p,w in by.items()}!=expected:raise ArithmeticError('profile count disagreement')
  old=native({'items':n,'allowed_sizes':s})
  byblocks=[sum(v for p,v in expected.items()if len(p)==k)for k in range(n+1)]
  if byblocks!=old['by_blocks'] or sum(expected.values())!=old['total']:raise ArithmeticError('native count disagreement')
  chosen=[];rq=set()
  for q in req:
   fields(q,'profile index');p=q['profile'];k=q['index']
   if type(p) is not list or len(p)>8 or any(type(v) is not int or not 1<=v<=8 for v in p) or p!=sorted(p,reverse=True) or sum(p)!=n or type(k) is not int or not 0<=k<=1000000:raise ValueError('invalid profile or index')
   key=tuple(p)
   if (key,k) in rq:raise ValueError('duplicate witness request')
   rq.add((key,k));w=by.get(key,[]);v=w[k] if k<len(w) else None
   chosen.append({'profile':p,'index':k,'count':len(w),'status':'selected'if v is not None else 'unavailable','restricted_growth':list(v)if v is not None else None,'groups':groups(v)if v is not None else None})
  result.append({'id':i,'items':n,'allowed_sizes':sorted(s),'total':old['total'],'by_blocks':byblocks,'profiles':[{'sizes':list(p),'count':v}for p,v in sorted(expected.items(),reverse=True)],'requests':chosen})
 return {'schema':'athos.blockprofile.report.v1','credit':CREDIT,'source_base64':base64.b64encode(raw).decode(),'source_sha256':sha(raw),'engine_sha256':sha(Path(__file__).read_bytes()),'blockwitness_sha256':sha((ROOT/'upstream/blockwitness.py').read_bytes()),'cases':result}
def read(p,limit):
 p=Path(p)
 if p.is_symlink() or not p.is_file():raise ValueError('regular local file required')
 with p.open('rb')as f:b=f.read(limit+1)
 if len(b)>limit:raise ValueError('input exceeds bound')
 return b
def main():
 p=argparse.ArgumentParser(description=__doc__);s=p.add_subparsers(dest='action',required=True)
 a=s.add_parser('study');a.add_argument('lesson');a.add_argument('report')
 a=s.add_parser('verify');a.add_argument('report');a.add_argument('pin');a=p.parse_args()
 try:
  if a.action=='study':
   b=canon(analyze(read(a.lesson,32768)))
   with Path(a.report).open('xb')as f:f.write(b)
   print(sha(b));return 0
  b=read(a.report,1048576)
  if sha(b)!=a.pin:raise ValueError('report pin mismatch')
  r=json.loads(b,object_pairs_hook=unique)
  if b!=canon(analyze(base64.b64decode(r['source_base64'],validate=True))):raise ValueError('report replay mismatch')
  print('Verified',a.pin);return 0
 except (ValueError,OSError,TypeError,KeyError,ArithmeticError,RecursionError)as e:
  print('BlockProfile:',e,file=sys.stderr);return 2
if __name__=='__main__':sys.exit(main())
