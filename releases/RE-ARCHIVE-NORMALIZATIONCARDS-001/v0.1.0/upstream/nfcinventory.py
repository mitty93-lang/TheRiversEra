import argparse,hashlib,json,sys,unicodedata as u
from pathlib import Path
def audit(raw):
    o=json.loads(raw)
    if not isinstance(o,list) or not o or len(o)>100000:raise ValueError('expected nonempty JSON array of up to 100000 names')
    groups={}
    for i,v in enumerate(o,1):
        if not isinstance(v,str) or not v or len(v)>4096 or any(ord(x)<32 or 0xd800<=ord(x)<=0xdfff for x in v):
            raise ValueError(f'invalid label at position {i}')
        key=u.normalize('NFC',v)
        groups.setdefault(key,[]).append(dict(row=i,name=v,changed=key!=v))
    def flatten(x):
        return dict(nfc=x[0],entries=x[1])
    return dict(unicode_version=u.unidata_version,sha256=hashlib.sha256(raw).hexdigest(),count=len(o),
       normalized_changes=sum(e['changed'] for x in groups.values() for e in x),
       canonical_collisions=[flatten(x) for x in groups.items() if len({e['name'] for e in x[1]})>1],
       exact_duplicate_groups=[flatten(x) for x in groups.items() if len({e['name'] for e in x[1]})<len(x[1])])
def check(raw):
    n=0; mismatch=[]
    for i,l in enumerate(raw.decode('utf-8-sig').splitlines(),1):
        l=l.split('#')[0].strip()
        if not l or l.startswith('@'):continue
        c=l.rstrip(';').split(';')
        if len(c)!=5:raise ValueError(f'invalid conformance line {i}')
        try:s=[''.join(chr(int(x,16)) for x in v.split()) for v in c]
        except ValueError as e:raise ValueError(f'invalid code point at line {i}') from e
        n+=1
        if [u.normalize('NFC',x) for x in s]!=[s[1],s[1],s[1],s[3],s[3]]:
            mismatch.append(i)
    if not n:raise ValueError('conformance data contains no records')
    return dict(unicode_version=u.unidata_version,conformance_rows=n,mismatched_lines=mismatch)
def main():
    p=argparse.ArgumentParser();p.add_argument('file',type=Path);p.add_argument('--conformance',action='store_true');a=p.parse_args()
    try:
      v=(check if a.conformance else audit)(a.file.read_bytes()); print(json.dumps(v,indent=2))
      return int(bool(v.get('mismatched_lines')))
    except (OSError,ValueError) as e:print(e,file=sys.stderr);return 2
if __name__=='__main__':raise SystemExit(main())
