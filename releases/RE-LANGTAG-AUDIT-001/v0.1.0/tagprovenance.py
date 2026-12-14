import argparse,hashlib,json,re,sys
from pathlib import Path
TAG=re.compile(r'[A-Za-z0-9]{1,8}(?:-[A-Za-z0-9]{1,8})*')
LANG=re.compile(r'[A-Za-z]{2,8}')
SCRIPT=re.compile(r'[A-Za-z]{4}')
REGION=re.compile(r'(?:[A-Za-z]{2}|[0-9]{3})')
VARIANT=re.compile(r'(?:[A-Za-z0-9]{5,8}|[0-9][A-Za-z0-9]{3})')
TYPES={'language','extlang','script','region','variant','grandfathered','redundant'}

class Registry:
    def __init__(self,raw):
        self.hash=hashlib.sha256(raw).hexdigest()
        self.records={};self.ranges={}
        blocks=re.split(r'^%%\s*$',raw.decode('utf-8-sig'),flags=re.M)
        self.date=None
        for block in blocks:
            fields={}
            for line in block.splitlines():
                if not line.strip() or line[0].isspace():continue
                key,sep,value=line.partition(':')
                if not sep:raise ValueError('invalid registry field')
                fields.setdefault(key,[]).append(value.strip())
            if not fields:continue
            def first(k):return fields.get(k,[None])[0]
            if first('File-Date'):
                if self.date is not None or not re.fullmatch(r'\d{4}-\d\d-\d\d',first('File-Date')):raise ValueError('invalid registry date')
                self.date=first('File-Date')
                continue
            kind=first('Type');value=first('Tag') or first('Subtag')
            if kind not in TYPES or not value:raise ValueError('invalid registry record')
            record=dict(value=value,preferred=first('Preferred-Value'),deprecated=first('Deprecated'),suppress=first('Suppress-Script'),prefix=fields.get('Prefix',[]))
            key=kind,value.lower()
            if key in self.records:raise ValueError('duplicate registry record')
            if '..' in value:
                a,b=value.lower().split('..')
                self.ranges.setdefault(kind,[]).append((a,b,record))
            else:self.records[key]=record
        if not self.date or not self.records:raise ValueError('language registry date or records absent')
    def get(self,kind,value):
        v=value.lower()
        if row:=self.records.get((kind,v)):return row
        for a,b,row in self.ranges.get(kind,[]):
            if len(v)==len(a)==len(b) and a<=v<=b:return dict(row,value=value,range=True)
    def check(self,tag):
        if not TAG.fullmatch(tag) or len(tag)>128:
            return dict(input=tag,status='invalid-tag-tokenization',suggestion=None,findings=[])
        low=tag.lower()
        for k in ('grandfathered','redundant'):
            entry=self.get(k,tag)
            if entry:
                return dict(input=tag,status='deprecated' if entry['deprecated'] else 'registered-whole-tag',
                            suggestion=entry['preferred'],findings=[dict(type=k,deprecated=entry['deprecated'],preferred=entry['preferred'])])
        p=tag.split('-')
        if low.startswith('x-'):
            return dict(input=tag,status='private-use',suggestion=None,findings=[])
        if not LANG.fullmatch(p[0]):return dict(input=tag,status='outside-core-profile',suggestion=None,findings=[])
        slots=[('language',p[0].lower())];i=1
        if i<len(p) and SCRIPT.fullmatch(p[i]):slots.append(('script',p[i].title()));i+=1
        if i<len(p) and REGION.fullmatch(p[i]):slots.append(('region',p[i].upper()));i+=1
        while i<len(p) and VARIANT.fullmatch(p[i]):
            slots.append(('variant',p[i].lower()));i+=1
        if i<len(p):
            return dict(input=tag,status='outside-core-profile',suggestion=None,findings=[])
        if len({v for k,v in slots if k=='variant'})!=sum(k=='variant' for k,v in slots):
            return dict(input=tag,status='duplicate-variant',suggestion=None,findings=[])
        found=[]; result=[]; suppress=None
        for kind,v in slots:
            entry=self.get(kind,v)
            out=v
            if entry is None:found.append(dict(type=kind,subtag=v,issue='not-in-supplied-registry'))
            else:
                if entry.get('range'):found.append(dict(type=kind,subtag=v,issue='review-reserved-range'))
                if kind=='language':suppress=entry['suppress']
                if entry['deprecated']:
                    found.append(dict(type=kind,subtag=v,issue='deprecated',preferred=entry['preferred']))
                    if entry['preferred']:out=entry['preferred']
                if kind=='variant' and entry['prefix']:
                    # Prefix is an editorial compatibility hint, not rejection.
                    history='-'.join(result).lower()
                    if not any(history==q.lower() or history.startswith(q.lower()+'-') for q in entry['prefix']):
                        found.append(dict(type=kind,subtag=v,issue='review-variant-prefix',registered_prefixes=entry['prefix']))
                if kind=='script' and v==suppress:found.append(dict(type=kind,subtag=v,issue='review-suppress-script'))
            result.append(out)
        recommended='-'.join(result)
        status=('unlisted-in-input-registry' if any(x['issue']=='not-in-supplied-registry' for x in found)
                else 'deprecated' if any(x['issue']=='deprecated' for x in found)
                else 'review' if found else 'registered-core')
        return dict(input=tag,status=status,suggestion=recommended if recommended!=tag and status!='unlisted-in-input-registry' else None,findings=found)

def main():
    p=argparse.ArgumentParser(description='Review local language tags using an archived IANA registry snapshot.')
    p.add_argument('registry',type=Path); p.add_argument('tag',nargs='*');p.add_argument('--file',type=Path)
    a=p.parse_args()
    try:
        if bool(a.tag)==bool(a.file):raise ValueError('provide tags or --file')
        tags=a.tag if a.tag else [l.strip() for l in a.file.read_text(encoding='utf8').splitlines() if l.strip()]
        if not tags:raise ValueError('provide at least one tag')
        r=Registry(a.registry.read_bytes())
        print(json.dumps(dict(registry_date=r.date,registry_sha256=r.hash,results=[r.check(t) for t in tags]),indent=2))
    except (OSError,ValueError) as e:print(e,file=sys.stderr);return 2
    return 0
if __name__=='__main__':raise SystemExit(main())
